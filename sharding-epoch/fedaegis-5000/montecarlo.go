package main

import (
	"context"
	"crypto/sha256"
	"encoding/csv"
	"encoding/hex"
	"errors"
	"fmt"
	"io"
	"math"
	"math/rand"
	"os"
	"path/filepath"
	"sort"
	"strconv"
	"time"
)

type roundProbability struct {
	Round       int
	Probability float64
	Cumulative  float64
}

type monteCarloOptions struct {
	Epochs    int
	BaseSeed  int64
	CDFPath   string
	OutputDir string
	Overwrite bool
}

type monteCarloEpochResult struct {
	Epoch                 int
	Seed                  int64
	StragglerProcess      int
	ResolutionRound       int
	RoundEvents           int
	TotalActivations      int
	ExpandedProcesses     int
	VoteMessages          int
	VoteWireBytes         int64
	SummaryAuthors        int
	SummaryUploadBytes    int64
	FailedRounds          time.Duration
	SuccessfulRound       time.Duration
	SummaryUpload         time.Duration
	BFT                   time.Duration
	ConfiguredTotal       time.Duration
	FunctionalWall        time.Duration
	VoteCollectionSum     time.Duration
	MaximumVoteCollection time.Duration
	DecisionBlockHash     [sha256.Size]byte
}

type monteCarloPaths struct {
	epochs    string
	summary   string
	histogram string
	cdf       string
}

func runMonteCarlo(ctx context.Context, base config, options monteCarloOptions, logOutput io.Writer) error {
	if options.Epochs < 1 {
		return errors.New("epochs must be positive")
	}
	if base.Clock != clockVirtual {
		return errors.New("monte-carlo currently requires -clock virtual; use minimum/maximum for real-clock stress runs")
	}
	cdf, err := loadRoundCDF(options.CDFPath, base.Shards)
	if err != nil {
		return err
	}
	paths := monteCarloOutputPaths(options.OutputDir)
	if err := prepareMonteCarloOutputs(paths, options.Overwrite); err != nil {
		return err
	}
	if err := os.MkdirAll(options.OutputDir, 0o755); err != nil {
		return fmt.Errorf("create Monte Carlo output directory: %w", err)
	}
	if logOutput == nil {
		logOutput = io.Discard
	}

	results := make([]monteCarloEpochResult, 0, options.Epochs)
	for epoch := 1; epoch <= options.Epochs; epoch++ {
		if err := ctx.Err(); err != nil {
			return err
		}
		epochSeed := deriveEpochSeed(options.BaseSeed, epoch)
		rng := rand.New(rand.NewSource(epochSeed))
		resolutionRound := sampleResolutionRound(rng, cdf)
		stragglerProcess := -1
		plan := make([]int, base.Shards)
		for i := range plan {
			plan[i] = 1
		}
		if resolutionRound > 1 {
			stragglerProcess = rng.Intn(base.Shards)
			plan[stragglerProcess] = resolutionRound
		}

		cfg := base
		cfg.Scenario = scenarioMonteCarlo
		cfg.ResolutionRounds = plan
		if err := cfg.validate(); err != nil {
			return fmt.Errorf("epoch %d plan: %w", epoch, err)
		}
		result, err := executeMonteCarloEpoch(ctx, cfg, epoch, epochSeed, stragglerProcess, resolutionRound)
		if err != nil {
			return fmt.Errorf("epoch %d: %w", epoch, err)
		}
		results = append(results, result)
		if epoch == 1 || epoch%100 == 0 || epoch == options.Epochs {
			fmt.Fprintf(logOutput, "monte_carlo epoch=%d/%d seed=%d resolution_round=%d configured_total=%s functional_wall=%s\n",
				epoch, options.Epochs, epochSeed, resolutionRound,
				formatDuration(result.ConfiguredTotal), formatDuration(result.FunctionalWall))
		}
	}

	if err := writeMonteCarloEpochs(paths.epochs, options.Overwrite, results); err != nil {
		return err
	}
	if err := writeMonteCarloCDF(paths.cdf, options.Overwrite, cdf); err != nil {
		return err
	}
	if err := writeMonteCarloHistogram(paths.histogram, options.Overwrite, base.Shards, results); err != nil {
		return err
	}
	if err := writeMonteCarloSummary(paths.summary, options.Overwrite, base, options, cdf, results); err != nil {
		return err
	}

	mean := meanDuration(results)
	fmt.Fprintf(logOutput, "monte_carlo completed epochs=%d mean=%s sample_min=%s sample_max=%s outputs=%s\n",
		len(results), formatDuration(mean), formatDuration(minimumDuration(results)),
		formatDuration(maximumDuration(results)), options.OutputDir)
	return nil
}

func executeMonteCarloEpoch(
	ctx context.Context,
	cfg config,
	epoch int,
	seed int64,
	stragglerProcess int,
	resolutionRound int,
) (monteCarloEpochResult, error) {
	startedAt := time.Now()
	r := runner{cfg: cfg, log: io.Discard}
	states := make([]processState, cfg.Shards)
	for i := range states {
		states[i] = processState{id: i}
	}

	result := monteCarloEpochResult{
		Epoch:              epoch,
		Seed:               seed,
		StragglerProcess:   stragglerProcess,
		ResolutionRound:    resolutionRound,
		ExpandedProcesses:  boolInt(resolutionRound > 1),
		SummaryAuthors:     cfg.summaryAuthors(),
		SummaryUploadBytes: cfg.summaryUploadBytes(),
		FailedRounds:       cfg.failedRoundsDuration(),
		SuccessfulRound:    cfg.SuccessfulRound,
		SummaryUpload:      cfg.summaryUploadDuration(),
		BFT:                cfg.BFT,
		ConfiguredTotal:    cfg.configuredTotalDuration(),
	}

	remaining := cfg.Shards
	for round := 1; remaining > 0; round++ {
		if round > cfg.Shards {
			return result, errors.New("unresolved decisions exceeded available shard rounds")
		}
		active := make([]int, 0, remaining)
		for processID := range states {
			if !states[processID].resolved {
				active = append(active, processID)
			}
		}

		activations := make(chan activationResult, len(active))
		for _, processID := range active {
			state := states[processID]
			go func() {
				activations <- r.runActivation(ctx, round, state)
			}()
		}
		for range active {
			activation := <-activations
			if activation.err != nil {
				return result, fmt.Errorf("process %d round %d: %w", activation.processID, round, activation.err)
			}
			if !activation.completed || !activation.summaryValid {
				return result, fmt.Errorf("process %d round %d did not complete a valid summary", activation.processID, round)
			}
			expectedPass := round == cfg.expectedRounds(activation.processID)
			if activation.thresholdPassed != expectedPass {
				return result, fmt.Errorf("process %d round %d threshold_passed=%t, expected %t",
					activation.processID, round, activation.thresholdPassed, expectedPass)
			}
			states[activation.processID].votes = activation.votes
			states[activation.processID].latestSummaryHash = activation.summaryHash
			if activation.thresholdPassed {
				states[activation.processID].resolved = true
				remaining--
			}
			result.TotalActivations++
			result.VoteMessages += cfg.ShardSize
			result.VoteWireBytes += int64(cfg.ShardSize * voteWireBytes)
			result.VoteCollectionSum += activation.voteCollection
			result.MaximumVoteCollection = max(result.MaximumVoteCollection, activation.voteCollection)
		}
		result.RoundEvents++
	}

	block, err := r.buildAndVerifyDecisionBlock(states)
	if err != nil {
		return result, err
	}
	result.DecisionBlockHash = sha256.Sum256(block)
	result.FunctionalWall = time.Since(startedAt)
	return result, nil
}

func loadRoundCDF(path string, maxRound int) ([]roundProbability, error) {
	file, err := os.Open(filepath.Clean(path))
	if err != nil {
		return nil, fmt.Errorf("open round CDF: %w", err)
	}
	defer file.Close()
	records, err := csv.NewReader(file).ReadAll()
	if err != nil {
		return nil, fmt.Errorf("read round CDF: %w", err)
	}
	if len(records) < 2 || len(records[0]) != 2 || records[0][0] != "round" || records[0][1] != "probability" {
		return nil, errors.New("round CDF must have header: round,probability")
	}
	cdf := make([]roundProbability, 0, len(records)-1)
	seen := make(map[int]struct{}, len(records)-1)
	total := 0.0
	for row, record := range records[1:] {
		if len(record) != 2 {
			return nil, fmt.Errorf("round CDF row %d has %d columns, expected 2", row+2, len(record))
		}
		round, err := strconv.Atoi(record[0])
		if err != nil || round < 1 || round > maxRound {
			return nil, fmt.Errorf("round CDF row %d has invalid round %q", row+2, record[0])
		}
		if _, duplicate := seen[round]; duplicate {
			return nil, fmt.Errorf("round CDF repeats round %d", round)
		}
		probability, err := strconv.ParseFloat(record[1], 64)
		if err != nil || probability <= 0 || math.IsNaN(probability) || math.IsInf(probability, 0) {
			return nil, fmt.Errorf("round CDF row %d has invalid probability %q", row+2, record[1])
		}
		seen[round] = struct{}{}
		total += probability
		cdf = append(cdf, roundProbability{Round: round, Probability: probability, Cumulative: total})
	}
	if math.Abs(total-1) > 1e-9 {
		return nil, fmt.Errorf("round CDF probabilities sum to %.12f, expected 1", total)
	}
	sort.Slice(cdf, func(i, j int) bool { return cdf[i].Round < cdf[j].Round })
	total = 0
	for i := range cdf {
		total += cdf[i].Probability
		cdf[i].Cumulative = min(total, 1)
	}
	cdf[len(cdf)-1].Cumulative = 1
	return cdf, nil
}

func sampleResolutionRound(rng *rand.Rand, cdf []roundProbability) int {
	draw := rng.Float64()
	for _, item := range cdf {
		if draw < item.Cumulative {
			return item.Round
		}
	}
	return cdf[len(cdf)-1].Round
}

func deriveEpochSeed(baseSeed int64, epoch int) int64 {
	x := uint64(baseSeed) + uint64(epoch)*0x9e3779b97f4a7c15
	x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9
	x = (x ^ (x >> 27)) * 0x94d049bb133111eb
	return int64(x ^ (x >> 31))
}

func monteCarloOutputPaths(outputDir string) monteCarloPaths {
	return monteCarloPaths{
		epochs:    filepath.Join(outputDir, "monte-carlo-epochs.csv"),
		summary:   filepath.Join(outputDir, "monte-carlo-summary.csv"),
		histogram: filepath.Join(outputDir, "monte-carlo-round-histogram.csv"),
		cdf:       filepath.Join(outputDir, "monte-carlo-cdf-used.csv"),
	}
}

func prepareMonteCarloOutputs(paths monteCarloPaths, overwrite bool) error {
	if overwrite {
		return nil
	}
	for _, path := range []string{paths.epochs, paths.summary, paths.histogram, paths.cdf} {
		if _, err := os.Stat(path); err == nil {
			return fmt.Errorf("output %s already exists; use -overwrite to replace Monte Carlo results", path)
		} else if !errors.Is(err, os.ErrNotExist) {
			return fmt.Errorf("inspect output %s: %w", path, err)
		}
	}
	return nil
}

func writeMonteCarloEpochs(path string, overwrite bool, results []monteCarloEpochResult) error {
	header := []string{
		"epoch", "seed", "clock_mode", "straggler_process", "resolution_round", "round_events",
		"total_activations", "expanded_processes", "vote_messages", "vote_wire_bytes",
		"summary_authors", "summary_upload_bytes", "failed_round_seconds", "successful_round_seconds",
		"summary_upload_seconds", "bft_seconds", "configured_total_seconds", "functional_wall_seconds",
		"vote_collection_sum_seconds", "maximum_vote_collection_seconds", "decision_block_sha256",
	}
	output, err := newDurableCSV(path, overwrite, header)
	if err != nil {
		return err
	}
	defer output.Close()
	records := make([][]string, 0, len(results))
	for _, result := range results {
		records = append(records, []string{
			strconv.Itoa(result.Epoch), strconv.FormatInt(result.Seed, 10), string(clockVirtual),
			strconv.Itoa(result.StragglerProcess), strconv.Itoa(result.ResolutionRound), strconv.Itoa(result.RoundEvents),
			strconv.Itoa(result.TotalActivations), strconv.Itoa(result.ExpandedProcesses), strconv.Itoa(result.VoteMessages), strconv.FormatInt(result.VoteWireBytes, 10),
			strconv.Itoa(result.SummaryAuthors), strconv.FormatInt(result.SummaryUploadBytes, 10),
			seconds(result.FailedRounds), seconds(result.SuccessfulRound), seconds(result.SummaryUpload), seconds(result.BFT),
			seconds(result.ConfiguredTotal), seconds(result.FunctionalWall), seconds(result.VoteCollectionSum), seconds(result.MaximumVoteCollection),
			hex.EncodeToString(result.DecisionBlockHash[:]),
		})
	}
	return output.WriteBatch(records)
}

func writeMonteCarloCDF(path string, overwrite bool, cdf []roundProbability) error {
	output, err := newDurableCSV(path, overwrite, []string{"round", "probability", "cumulative_probability"})
	if err != nil {
		return err
	}
	defer output.Close()
	records := make([][]string, 0, len(cdf))
	for _, item := range cdf {
		records = append(records, []string{
			strconv.Itoa(item.Round), strconv.FormatFloat(item.Probability, 'g', 17, 64), strconv.FormatFloat(item.Cumulative, 'g', 17, 64),
		})
	}
	return output.WriteBatch(records)
}

func writeMonteCarloHistogram(path string, overwrite bool, shards int, results []monteCarloEpochResult) error {
	counts := make([]int, shards+1)
	for _, result := range results {
		counts[result.ResolutionRound]++
	}
	output, err := newDurableCSV(path, overwrite, []string{"resolution_round", "epochs", "fraction"})
	if err != nil {
		return err
	}
	defer output.Close()
	records := make([][]string, 0, shards)
	for round := 1; round <= shards; round++ {
		if counts[round] == 0 {
			continue
		}
		records = append(records, []string{
			strconv.Itoa(round), strconv.Itoa(counts[round]), strconv.FormatFloat(float64(counts[round])/float64(len(results)), 'f', 9, 64),
		})
	}
	return output.WriteBatch(records)
}

func writeMonteCarloSummary(
	path string,
	overwrite bool,
	base config,
	options monteCarloOptions,
	cdf []roundProbability,
	results []monteCarloEpochResult,
) error {
	mean := meanDuration(results)
	stddev := standardDeviationSeconds(results, mean)
	standardError := stddev / math.Sqrt(float64(len(results)))
	minimumCfg := base
	minimumCfg.Scenario = scenarioMinimum
	minimumCfg.ResolutionRounds = nil
	maximumCfg := base
	maximumCfg.Scenario = scenarioMaximum
	maximumCfg.ResolutionRounds = nil

	header := []string{
		"epochs", "base_seed", "cdf_path", "clock_mode", "vote_transport",
		"cdf_expected_seconds", "sample_mean_seconds", "cdf_expected_resolution_round", "sample_mean_resolution_round",
		"standard_deviation_seconds", "standard_error_seconds", "ci95_low_seconds", "ci95_high_seconds",
		"median_seconds", "p95_seconds", "p99_seconds", "sample_min_seconds", "sample_max_seconds",
		"theoretical_min_seconds", "theoretical_max_seconds", "average_functional_wall_seconds",
	}
	output, err := newDurableCSV(path, overwrite, header)
	if err != nil {
		return err
	}
	defer output.Close()
	return output.Write([]string{
		strconv.Itoa(len(results)), strconv.FormatInt(options.BaseSeed, 10), options.CDFPath, string(clockVirtual), string(base.VoteTransport),
		strconv.FormatFloat(cdfExpectedSeconds(base, cdf), 'f', 9, 64), seconds(mean),
		strconv.FormatFloat(cdfExpectedResolutionRound(cdf), 'f', 9, 64), strconv.FormatFloat(sampleMeanResolutionRound(results), 'f', 9, 64),
		strconv.FormatFloat(stddev, 'f', 9, 64), strconv.FormatFloat(standardError, 'f', 9, 64),
		strconv.FormatFloat(mean.Seconds()-1.96*standardError, 'f', 9, 64), strconv.FormatFloat(mean.Seconds()+1.96*standardError, 'f', 9, 64),
		seconds(quantileDuration(results, 0.50)), seconds(quantileDuration(results, 0.95)), seconds(quantileDuration(results, 0.99)),
		seconds(minimumDuration(results)), seconds(maximumDuration(results)),
		seconds(minimumCfg.configuredTotalDuration()), seconds(maximumCfg.configuredTotalDuration()), seconds(averageFunctionalWall(results)),
	})
}

func cdfExpectedSeconds(base config, cdf []roundProbability) float64 {
	expected := 0.0
	for _, item := range cdf {
		cfg := base
		cfg.Scenario = scenarioMonteCarlo
		cfg.ResolutionRounds = make([]int, cfg.Shards)
		for i := range cfg.ResolutionRounds {
			cfg.ResolutionRounds[i] = 1
		}
		if item.Round > 1 {
			cfg.ResolutionRounds[0] = item.Round
		}
		expected += item.Probability * cfg.configuredTotalDuration().Seconds()
	}
	return expected
}

func cdfExpectedResolutionRound(cdf []roundProbability) float64 {
	expected := 0.0
	for _, item := range cdf {
		expected += item.Probability * float64(item.Round)
	}
	return expected
}

func sampleMeanResolutionRound(results []monteCarloEpochResult) float64 {
	total := 0
	for _, result := range results {
		total += result.ResolutionRound
	}
	return float64(total) / float64(len(results))
}

func meanDuration(results []monteCarloEpochResult) time.Duration {
	var total time.Duration
	for _, result := range results {
		total += result.ConfiguredTotal
	}
	return total / time.Duration(len(results))
}

func minimumDuration(results []monteCarloEpochResult) time.Duration {
	minimum := results[0].ConfiguredTotal
	for _, result := range results[1:] {
		minimum = min(minimum, result.ConfiguredTotal)
	}
	return minimum
}

func maximumDuration(results []monteCarloEpochResult) time.Duration {
	maximum := results[0].ConfiguredTotal
	for _, result := range results[1:] {
		maximum = max(maximum, result.ConfiguredTotal)
	}
	return maximum
}

func quantileDuration(results []monteCarloEpochResult, quantile float64) time.Duration {
	values := make([]time.Duration, len(results))
	for i, result := range results {
		values[i] = result.ConfiguredTotal
	}
	sort.Slice(values, func(i, j int) bool { return values[i] < values[j] })
	index := int(math.Ceil(quantile*float64(len(values)))) - 1
	index = max(0, min(index, len(values)-1))
	return values[index]
}

func standardDeviationSeconds(results []monteCarloEpochResult, mean time.Duration) float64 {
	if len(results) < 2 {
		return 0
	}
	var squared float64
	for _, result := range results {
		difference := result.ConfiguredTotal.Seconds() - mean.Seconds()
		squared += difference * difference
	}
	return math.Sqrt(squared / float64(len(results)-1))
}

func averageFunctionalWall(results []monteCarloEpochResult) time.Duration {
	var total time.Duration
	for _, result := range results {
		total += result.FunctionalWall
	}
	return total / time.Duration(len(results))
}

func boolInt(value bool) int {
	if value {
		return 1
	}
	return 0
}
