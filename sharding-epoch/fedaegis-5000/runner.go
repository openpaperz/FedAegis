package main

import (
	"context"
	"crypto/sha256"
	"encoding/binary"
	"encoding/csv"
	"encoding/hex"
	"errors"
	"fmt"
	"io"
	"math"
	"net"
	"os"
	"path/filepath"
	"runtime"
	"sort"
	"strconv"
	"sync"
	"time"
)

const (
	signedSummaryOverheadBytes = 96
	voteWireMagic              = 0x46414547 // "FAEG"
	voteWireBytes              = 4 + 4 + 4 + 4 + 1 + sha256.Size
)

type scenarioName string
type voteTransport string
type clockMode string

const (
	scenarioMinimum    scenarioName  = "minimum"
	scenarioMaximum    scenarioName  = "maximum"
	scenarioMonteCarlo scenarioName  = "monte-carlo"
	transportChannel   voteTransport = "channel"
	transportTCP       voteTransport = "tcp"
	clockReal          clockMode     = "real"
	clockVirtual       clockMode     = "virtual"
)

type config struct {
	Shards           int
	ShardSize        int
	SuccessfulRound  time.Duration
	RoundBase        time.Duration
	RoundSlope       time.Duration
	BFT              time.Duration
	BandwidthBytes   float64
	AdversaryRatio   float64
	ZScore           float64
	VoteTransport    voteTransport
	Clock            clockMode
	Scenario         scenarioName
	ResolutionRounds []int
	OutputDir        string
	Overwrite        bool
}

func defaultConfig() config {
	return config{
		Shards:          250,
		ShardSize:       20,
		SuccessfulRound: 100 * time.Millisecond,
		RoundBase:       30 * time.Second,
		RoundSlope:      160 * time.Millisecond,
		BFT:             28 * time.Second,
		BandwidthBytes:  100 * 1024,
		AdversaryRatio:  2499.0 / 5000.0,
		ZScore:          math.Sqrt(18.93),
		VoteTransport:   transportChannel,
		Clock:           clockReal,
		Scenario:        scenarioMinimum,
		OutputDir:       "runs",
	}
}

func (c config) validate() error {
	if c.Shards < 1 {
		return errors.New("shards must be positive")
	}
	if c.ShardSize < 1 {
		return errors.New("shard-size must be positive")
	}
	if c.SuccessfulRound < 0 || c.RoundBase < 0 || c.RoundSlope < 0 || c.BFT < 0 {
		return errors.New("durations must be non-negative")
	}
	if c.BandwidthBytes <= 0 {
		return errors.New("bandwidth must be positive")
	}
	if c.AdversaryRatio < 0 || c.AdversaryRatio >= 0.5 {
		return errors.New("adversary-ratio must be in [0, 0.5)")
	}
	if c.ZScore <= 0 {
		return errors.New("z-score must be positive")
	}
	if c.VoteTransport != transportChannel && c.VoteTransport != transportTCP {
		return fmt.Errorf("unknown vote-transport %q: use channel or tcp", c.VoteTransport)
	}
	if c.Clock != clockReal && c.Clock != clockVirtual {
		return fmt.Errorf("unknown clock %q: use real or virtual", c.Clock)
	}
	if c.Scenario != scenarioMinimum && c.Scenario != scenarioMaximum && c.Scenario != scenarioMonteCarlo {
		return fmt.Errorf("unknown scenario %q: use minimum, maximum, or monte-carlo", c.Scenario)
	}
	if c.Scenario != scenarioMonteCarlo && c.Clock != clockReal {
		return errors.New("minimum and maximum stress scenarios require -clock real")
	}
	if len(c.ResolutionRounds) != 0 && len(c.ResolutionRounds) != c.Shards {
		return fmt.Errorf("resolution plan has %d processes, expected %d", len(c.ResolutionRounds), c.Shards)
	}
	for processID, rounds := range c.ResolutionRounds {
		if rounds < 1 || rounds > c.Shards {
			return fmt.Errorf("process %d has invalid resolution round %d", processID, rounds)
		}
	}
	if c.OutputDir == "" {
		return errors.New("out-dir must not be empty")
	}
	if err := c.validateScenarioPath(); err != nil {
		return err
	}
	return nil
}

func (c config) expectedRounds(processID int) int {
	if len(c.ResolutionRounds) == c.Shards {
		return c.ResolutionRounds[processID]
	}
	if c.Scenario == scenarioMaximum && processID == 0 {
		return c.Shards
	}
	return 1
}

func (c config) safetyThreshold(round int) float64 {
	unionSize := float64(round * c.ShardSize)
	return c.AdversaryRatio + c.ZScore*math.Sqrt(c.AdversaryRatio*(1-c.AdversaryRatio)/unionSize)
}

func (c config) validateScenarioPath() error {
	if c.safetyThreshold(1) >= 1 {
		return fmt.Errorf("S_1=%.9f must be below 1 for the minimum scenario to terminate", c.safetyThreshold(1))
	}
	for processID := 0; processID < c.Shards; processID++ {
		requiredRounds := c.expectedRounds(processID)
		if requiredRounds <= 1 {
			continue
		}
		if err := c.validateResolutionPath(requiredRounds); err != nil {
			return fmt.Errorf("process %d: %w", processID, err)
		}
	}
	return nil
}

func (c config) validateResolutionPath(requiredRounds int) error {
	accepts := 0
	for round := 1; round < requiredRounds; round++ {
		total := round * c.ShardSize
		target := int(math.Floor(c.safetyThreshold(round) * float64(total)))
		minimumMajority := (total + 1) / 2
		if target < minimumMajority {
			target = minimumMajority
		}
		newAccepts := target - accepts
		if newAccepts < 0 || newAccepts > c.ShardSize {
			return fmt.Errorf("cannot construct threshold path at round %d: need %d acceptance votes from a %d-validator shard", round, newAccepts, c.ShardSize)
		}
		accepts = target
		identical := max(accepts, total-accepts)
		if float64(identical)/float64(total) > c.safetyThreshold(round) {
			return fmt.Errorf("path unexpectedly passes S_%d", round)
		}
	}
	accepts += c.ShardSize
	total := requiredRounds * c.ShardSize
	if float64(max(accepts, total-accepts))/float64(total) <= c.safetyThreshold(requiredRounds) {
		return fmt.Errorf("path cannot terminate in round %d with the configured R, z, H, and m", requiredRounds)
	}
	return nil
}

func (c config) roundTimeout(round int) time.Duration {
	return c.RoundBase + time.Duration(round)*c.RoundSlope
}

func (c config) summaryUploadBytes() int64 {
	var total int64
	for processID := 0; processID < c.Shards; processID++ {
		rounds := c.expectedRounds(processID)
		authors := c.ShardSize
		if rounds > 1 {
			authors = 2 * c.ShardSize
		}
		voters := c.ShardSize * rounds
		statusBytes := (2*voters + 7) / 8
		summaryBytes := statusBytes + signedSummaryOverheadBytes
		total += int64(authors * summaryBytes)
	}
	return total
}

func (c config) summaryAuthors() int {
	total := 0
	for processID := 0; processID < c.Shards; processID++ {
		if c.expectedRounds(processID) > 1 {
			total += 2 * c.ShardSize
		} else {
			total += c.ShardSize
		}
	}
	return total
}

func (c config) summaryUploadDuration() time.Duration {
	seconds := float64(c.summaryUploadBytes()) / c.BandwidthBytes
	return time.Duration(seconds * float64(time.Second))
}

func (c config) failedRoundsDuration() time.Duration {
	maxRounds := 1
	for processID := 0; processID < c.Shards; processID++ {
		maxRounds = max(maxRounds, c.expectedRounds(processID))
	}
	var total time.Duration
	for round := 1; round < maxRounds; round++ {
		total += c.roundTimeout(round)
	}
	return total
}

func (c config) configuredExpansionDuration() time.Duration {
	return c.failedRoundsDuration() + c.SuccessfulRound
}

func (c config) configuredTotalDuration() time.Duration {
	return c.configuredExpansionDuration() + c.summaryUploadDuration() + c.BFT
}

type processState struct {
	id                int
	resolved          bool
	votes             []voteRecord
	latestSummaryHash [sha256.Size]byte
}

type voteStatus uint8

const (
	voteAccept voteStatus = iota // 00
	voteReject                   // 01
	voteNone                     // 10
	voteDouble                   // 11
)

type voteRecord struct {
	validatorID int
	status      voteStatus
}

type verifiedSummary struct {
	votes             []voteRecord
	acceptVotes       int
	rejectVotes       int
	noVotes           int
	doubleVotes       int
	identicalStatus   string
	identicalVotes    int
	identicalFraction float64
	safetyThreshold   float64
	thresholdPassed   bool
	statusBytes       []byte
	hash              [sha256.Size]byte
}

type activationResult struct {
	round              int
	processID          int
	shardID            int
	outcome            string
	summaryRole        string
	configured         time.Duration
	observed           time.Duration
	startedAt          time.Time
	endedAt            time.Time
	completed          bool
	votes              []voteRecord
	acceptVotes        int
	rejectVotes        int
	noVotes            int
	doubleVotes        int
	identicalStatus    string
	identicalVotes     int
	identicalFraction  float64
	safetyThreshold    float64
	thresholdPassed    bool
	summaryStatusBytes int
	summaryWireBytes   int
	summaryHash        [sha256.Size]byte
	summaryValid       bool
	voteCollection     time.Duration
	collectionStarted  time.Time
	collectionEnded    time.Time
	err                error
}

type runResult struct {
	RunID                 string
	Status                string
	StartedAt             time.Time
	EndedAt               time.Time
	RoundEvents           int
	TotalActivations      int
	ExpandedProcesses     int
	CompletedDecisions    int
	FailedConfigured      time.Duration
	FinalConfigured       time.Duration
	ExpansionObserved     time.Duration
	SummaryUploadObserved time.Duration
	BFTObserved           time.Duration
	TotalObserved         time.Duration
	ValidatedSummaries    int
	DecisionBlockHash     [sha256.Size]byte
	VoteMessagesSent      int
	VoteWireBytesSent     int64
	VoteCollections       int
	VoteCollectionSum     time.Duration
	MaxVoteCollection     time.Duration
	FirstRoundVoteWall    time.Duration
}

type runner struct {
	cfg         config
	log         io.Writer
	rounds      *durableCSV
	activations *durableCSV
	summary     *durableCSV
}

func run(ctx context.Context, cfg config, logOutput io.Writer) (result runResult, retErr error) {
	if err := cfg.validate(); err != nil {
		return result, err
	}
	if logOutput == nil {
		logOutput = io.Discard
	}
	paths := outputPaths(cfg)
	if err := prepareOutputFiles(paths, cfg.Overwrite); err != nil {
		return result, err
	}
	if err := os.MkdirAll(cfg.OutputDir, 0o755); err != nil {
		return result, fmt.Errorf("create output directory: %w", err)
	}

	r := &runner{cfg: cfg, log: logOutput}
	var err error
	if r.rounds, err = newDurableCSV(paths.rounds, cfg.Overwrite, roundHeader); err != nil {
		return result, err
	}
	defer func() { retErr = errors.Join(retErr, r.rounds.Close()) }()
	if r.activations, err = newDurableCSV(paths.activations, cfg.Overwrite, activationHeader); err != nil {
		return result, err
	}
	defer func() { retErr = errors.Join(retErr, r.activations.Close()) }()
	if r.summary, err = newDurableCSV(paths.summary, cfg.Overwrite, summaryHeader); err != nil {
		return result, err
	}
	defer func() { retErr = errors.Join(retErr, r.summary.Close()) }()

	result.RunID = time.Now().UTC().Format("20060102T150405.000000000Z")
	result.Status = "running"
	result.StartedAt = time.Now()
	fmt.Fprintf(r.log, "run_id=%s scenario=%s configured_total=%s start=%s\n",
		result.RunID, cfg.Scenario, formatDuration(cfg.configuredTotalDuration()), formatTimestamp(result.StartedAt))

	runErr := r.execute(ctx, &result)
	result.EndedAt = time.Now()
	result.TotalObserved = result.EndedAt.Sub(result.StartedAt)
	if runErr != nil {
		result.Status = "interrupted"
	} else {
		result.Status = "completed"
	}
	if err := r.writeSummary(result); err != nil {
		return result, errors.Join(runErr, err)
	}
	fmt.Fprintf(r.log, "status=%s configured_total=%s observed_total=%s drift=%s end=%s\n",
		result.Status,
		formatDuration(cfg.configuredTotalDuration()),
		formatDuration(result.TotalObserved),
		formatSignedDuration(result.TotalObserved-cfg.configuredTotalDuration()),
		formatTimestamp(result.EndedAt),
	)
	return result, runErr
}

func (r *runner) execute(ctx context.Context, result *runResult) error {
	states := make([]processState, r.cfg.Shards)
	for i := range states {
		states[i] = processState{id: i}
		if r.cfg.expectedRounds(i) > 1 {
			result.ExpandedProcesses++
		}
	}

	expansionStart := time.Now()
	remaining := len(states)
	for round := 1; remaining > 0; round++ {
		if round > r.cfg.Shards {
			return errors.New("unresolved decisions exceeded available shard rounds")
		}
		active := make([]int, 0, remaining)
		for i := range states {
			if !states[i].resolved {
				active = append(active, i)
			}
		}

		roundStart := time.Now()
		results := make(chan activationResult, len(active))
		var wg sync.WaitGroup
		for _, processID := range active {
			state := states[processID]
			wg.Add(1)
			go func() {
				defer wg.Done()
				results <- r.runActivation(ctx, round, state)
			}()
		}
		go func() {
			wg.Wait()
			close(results)
		}()

		resolvedThisRound := 0
		interrupted := false
		roundEnd := roundStart
		voteCollectionEnd := roundStart
		configuredRound := time.Duration(0)
		activationBatch := make([]activationResult, 0, len(active))
		for activation := range results {
			result.TotalActivations++
			activationBatch = append(activationBatch, activation)
			if activation.err != nil {
				return fmt.Errorf("process %d round %d summary validation: %w", activation.processID, activation.round, activation.err)
			}
			if activation.endedAt.After(roundEnd) {
				roundEnd = activation.endedAt
			}
			if activation.collectionEnded.After(voteCollectionEnd) {
				voteCollectionEnd = activation.collectionEnded
			}
			if activation.configured > configuredRound {
				configuredRound = activation.configured
			}
			if activation.completed {
				states[activation.processID].votes = activation.votes
				states[activation.processID].latestSummaryHash = activation.summaryHash
				result.ValidatedSummaries++
				if activation.outcome == "resolved" {
					states[activation.processID].resolved = true
					resolvedThisRound++
					remaining--
				}
			}
			if activation.summaryValid {
				result.VoteMessagesSent += r.cfg.ShardSize
				result.VoteWireBytesSent += int64(r.cfg.ShardSize * voteWireBytes)
				result.VoteCollections++
				result.VoteCollectionSum += activation.voteCollection
				if activation.voteCollection > result.MaxVoteCollection {
					result.MaxVoteCollection = activation.voteCollection
				}
			}
			if !activation.completed {
				interrupted = true
			}
		}

		if err := r.writeActivations(result.RunID, activationBatch); err != nil {
			return err
		}
		result.RoundEvents++
		roundStatus := "completed"
		if interrupted {
			roundStatus = "interrupted"
		}
		voteCollectionWall := voteCollectionEnd.Sub(roundStart)
		if round == 1 {
			result.FirstRoundVoteWall = voteCollectionWall
		}
		if err := r.writeRound(result.RunID, round, roundStatus, roundStart, roundEnd, voteCollectionWall, configuredRound, len(active), resolvedThisRound, remaining); err != nil {
			return err
		}
		fmt.Fprintf(r.log, "round=%d/%d active=%d resolved=%d remaining=%d vote_collection=%s configured=%s observed=%s status=%s\n",
			round, r.cfg.Shards, len(active), resolvedThisRound, remaining,
			formatDuration(voteCollectionWall), formatDuration(configuredRound), formatDuration(roundEnd.Sub(roundStart)), roundStatus)
		if interrupted {
			result.CompletedDecisions = r.cfg.Shards - remaining
			result.ExpansionObserved = time.Since(expansionStart)
			return ctx.Err()
		}
	}
	result.CompletedDecisions = r.cfg.Shards
	result.FailedConfigured = r.cfg.failedRoundsDuration()
	result.FinalConfigured = r.cfg.SuccessfulRound
	result.ExpansionObserved = time.Since(expansionStart)
	var completed bool
	result.SummaryUploadObserved, completed = waitFor(ctx, r.cfg.summaryUploadDuration())
	if !completed {
		return ctx.Err()
	}
	fmt.Fprintf(r.log, "stage=vote_summary_upload_to_control_chain_leader bytes=%d configured=%s observed=%s\n",
		r.cfg.summaryUploadBytes(), formatDuration(r.cfg.summaryUploadDuration()), formatDuration(result.SummaryUploadObserved))

	decisionBlock, err := r.buildAndVerifyDecisionBlock(states)
	if err != nil {
		return err
	}
	result.DecisionBlockHash = sha256.Sum256(decisionBlock)

	result.BFTObserved, completed = waitFor(ctx, r.cfg.BFT)
	if !completed {
		return ctx.Err()
	}
	fmt.Fprintf(r.log, "stage=bft configured=%s observed=%s\n", formatDuration(r.cfg.BFT), formatDuration(result.BFTObserved))
	return nil
}

func (r *runner) runActivation(ctx context.Context, round int, state processState) activationResult {
	startedAt := time.Now()
	intendedVotes, err := r.scenarioVotes(state, round)
	if err != nil {
		return activationResult{
			round: round, processID: state.id, shardID: (state.id + round - 1) % r.cfg.Shards,
			outcome: "invalid", startedAt: startedAt, endedAt: time.Now(), err: err,
		}
	}
	receivedVotes, collectionStarted, collectionEnded, err := r.collectVotes(ctx, state.id, round, intendedVotes)
	if err != nil {
		return activationResult{
			round: round, processID: state.id, shardID: (state.id + round - 1) % r.cfg.Shards,
			outcome: "invalid", startedAt: startedAt, endedAt: time.Now(),
			collectionStarted: collectionStarted, collectionEnded: collectionEnded,
			voteCollection: collectionEnded.Sub(collectionStarted), err: err,
		}
	}
	summary, err := r.verifySummary(state, round, receivedVotes)
	if err != nil {
		return activationResult{
			round: round, processID: state.id, shardID: (state.id + round - 1) % r.cfg.Shards,
			outcome: "invalid", startedAt: startedAt, endedAt: time.Now(), err: err,
		}
	}
	configured := r.cfg.roundTimeout(round)
	outcome := "timeout"
	if summary.thresholdPassed {
		configured = r.cfg.SuccessfulRound
		outcome = "resolved"
	}
	completed := true
	endedAt := time.Now()
	if r.cfg.Clock == clockReal {
		completed = waitUntil(ctx, startedAt.Add(configured))
		endedAt = time.Now()
	} else if ctx.Err() != nil {
		completed = false
	}
	if !completed {
		outcome = "interrupted"
	}
	return activationResult{
		round:              round,
		processID:          state.id,
		shardID:            (state.id + round - 1) % r.cfg.Shards,
		outcome:            outcome,
		summaryRole:        summaryRole(round, summary.thresholdPassed),
		configured:         configured,
		observed:           endedAt.Sub(startedAt),
		startedAt:          startedAt,
		endedAt:            endedAt,
		completed:          completed,
		votes:              summary.votes,
		acceptVotes:        summary.acceptVotes,
		rejectVotes:        summary.rejectVotes,
		noVotes:            summary.noVotes,
		doubleVotes:        summary.doubleVotes,
		identicalStatus:    summary.identicalStatus,
		identicalVotes:     summary.identicalVotes,
		identicalFraction:  summary.identicalFraction,
		safetyThreshold:    summary.safetyThreshold,
		thresholdPassed:    summary.thresholdPassed,
		summaryStatusBytes: len(summary.statusBytes),
		summaryWireBytes:   len(summary.statusBytes) + signedSummaryOverheadBytes,
		summaryHash:        summary.hash,
		summaryValid:       true,
		voteCollection:     collectionEnded.Sub(collectionStarted),
		collectionStarted:  collectionStarted,
		collectionEnded:    collectionEnded,
	}
}

func summaryRole(round int, thresholdPassed bool) string {
	if round == 1 && thresholdPassed {
		return "single"
	}
	if round == 1 {
		return "first"
	}
	if thresholdPassed {
		return "final"
	}
	return "none"
}

func (r *runner) buildAndVerifySummary(state processState, round int) (verifiedSummary, error) {
	newVotes, err := r.scenarioVotes(state, round)
	if err != nil {
		return verifiedSummary{}, err
	}
	return r.verifySummary(state, round, newVotes)
}

func (r *runner) verifySummary(state processState, round int, newVotes []voteRecord) (verifiedSummary, error) {
	if got, want := len(state.votes), (round-1)*r.cfg.ShardSize; got != want {
		return verifiedSummary{}, fmt.Errorf("prior vote count is %d, expected %d", got, want)
	}
	if got, want := len(newVotes), r.cfg.ShardSize; got != want {
		return verifiedSummary{}, fmt.Errorf("new vote count is %d, expected %d", got, want)
	}
	votes := make([]voteRecord, 0, len(state.votes)+len(newVotes))
	votes = append(votes, state.votes...)
	votes = append(votes, newVotes...)
	statusBytes, err := packVoteStatuses(votes)
	if err != nil {
		return verifiedSummary{}, err
	}
	hash := summaryDigest(state.id, round, statusBytes)
	decoded, err := unpackVoteStatuses(statusBytes, len(votes))
	if err != nil {
		return verifiedSummary{}, err
	}
	seen := make(map[int]struct{}, len(votes))
	summary := verifiedSummary{votes: votes, statusBytes: statusBytes, hash: hash}
	for i, vote := range votes {
		if vote.validatorID < 0 || vote.validatorID >= r.cfg.Shards*r.cfg.ShardSize {
			return verifiedSummary{}, fmt.Errorf("validator ID %d is out of range", vote.validatorID)
		}
		if _, exists := seen[vote.validatorID]; exists {
			return verifiedSummary{}, fmt.Errorf("duplicate validator ID %d", vote.validatorID)
		}
		seen[vote.validatorID] = struct{}{}
		if decoded[i] != vote.status {
			return verifiedSummary{}, fmt.Errorf("2-bit status round-trip mismatch at vote %d", i)
		}
		switch vote.status {
		case voteAccept:
			summary.acceptVotes++
		case voteReject:
			summary.rejectVotes++
		case voteNone:
			summary.noVotes++
		case voteDouble:
			summary.doubleVotes++
		default:
			return verifiedSummary{}, fmt.Errorf("unknown vote status %d", vote.status)
		}
	}
	summary.identicalStatus = "accept"
	summary.identicalVotes = summary.acceptVotes
	if summary.rejectVotes > summary.identicalVotes {
		summary.identicalStatus = "reject"
		summary.identicalVotes = summary.rejectVotes
	}
	summary.identicalFraction = float64(summary.identicalVotes) / float64(len(votes))
	summary.safetyThreshold = r.cfg.safetyThreshold(round)
	summary.thresholdPassed = summary.identicalFraction > summary.safetyThreshold
	return summary, nil
}

func (r *runner) scenarioVotes(state processState, round int) ([]voteRecord, error) {
	shardID := (state.id + round - 1) % r.cfg.Shards
	accepts := r.cfg.ShardSize
	requiredRounds := r.cfg.expectedRounds(state.id)
	if requiredRounds > 1 {
		if round < requiredRounds {
			total := round * r.cfg.ShardSize
			targetAccepts := int(math.Floor(r.cfg.safetyThreshold(round) * float64(total)))
			minimumMajority := (total + 1) / 2
			if targetAccepts < minimumMajority {
				targetAccepts = minimumMajority
			}
			currentAccepts := 0
			for _, vote := range state.votes {
				if vote.status == voteAccept {
					currentAccepts++
				}
			}
			accepts = targetAccepts - currentAccepts
		}
	}
	if accepts < 0 || accepts > r.cfg.ShardSize {
		return nil, fmt.Errorf("scenario requires %d acceptance votes in shard %d", accepts, shardID)
	}
	votes := make([]voteRecord, r.cfg.ShardSize)
	for offset := range votes {
		status := voteReject
		if offset < accepts {
			status = voteAccept
		}
		votes[offset] = voteRecord{
			validatorID: shardID*r.cfg.ShardSize + offset,
			status:      status,
		}
	}
	return votes, nil
}

func (r *runner) collectVotes(ctx context.Context, processID, round int, intended []voteRecord) ([]voteRecord, time.Time, time.Time, error) {
	switch r.cfg.VoteTransport {
	case transportChannel:
		return collectVotesByChannel(ctx, processID, round, intended)
	case transportTCP:
		return r.collectVotesByTCP(ctx, processID, round, intended)
	default:
		now := time.Now()
		return nil, now, now, fmt.Errorf("unsupported vote transport %q", r.cfg.VoteTransport)
	}
}

func collectVotesByChannel(ctx context.Context, processID, round int, intended []voteRecord) ([]voteRecord, time.Time, time.Time, error) {
	messages := make(chan []byte, len(intended))
	sendErrors := make(chan error, len(intended))
	startedAt := time.Now()
	for _, vote := range intended {
		vote := vote
		go func() {
			message := encodeVoteMessage(processID, round, vote)
			select {
			case messages <- message:
				sendErrors <- nil
			case <-ctx.Done():
				sendErrors <- ctx.Err()
			}
		}()
	}

	received := make([]voteRecord, 0, len(intended))
	for len(received) < len(intended) {
		select {
		case message := <-messages:
			vote, err := decodeAndValidateVoteMessage(message, processID, round)
			if err != nil {
				return nil, startedAt, time.Now(), err
			}
			received = append(received, vote)
		case <-ctx.Done():
			return nil, startedAt, time.Now(), ctx.Err()
		}
	}
	for range intended {
		if err := <-sendErrors; err != nil {
			return nil, startedAt, time.Now(), err
		}
	}
	endedAt := time.Now()
	if err := validateCollectedVotes(received, intended); err != nil {
		return nil, startedAt, endedAt, err
	}
	return received, startedAt, endedAt, nil
}

type tcpCollectionResult struct {
	votes []voteRecord
	err   error
}

func (r *runner) collectVotesByTCP(ctx context.Context, processID, round int, intended []voteRecord) ([]voteRecord, time.Time, time.Time, error) {
	listenConfig := net.ListenConfig{}
	listener, err := listenConfig.Listen(ctx, "tcp4", "127.0.0.1:0")
	if err != nil {
		now := time.Now()
		return nil, now, now, fmt.Errorf("open TCP vote collector: %w", err)
	}
	defer listener.Close()
	if tcpListener, ok := listener.(*net.TCPListener); ok {
		_ = tcpListener.SetDeadline(time.Now().Add(r.cfg.roundTimeout(round)))
	}
	stopCloser := make(chan struct{})
	go func() {
		select {
		case <-ctx.Done():
			_ = listener.Close()
		case <-stopCloser:
		}
	}()
	defer close(stopCloser)

	collection := make(chan tcpCollectionResult, 1)
	startedAt := time.Now()
	go func() {
		received := make([]voteRecord, 0, len(intended))
		for len(received) < len(intended) {
			connection, err := listener.Accept()
			if err != nil {
				if ctx.Err() != nil {
					err = ctx.Err()
				}
				collection <- tcpCollectionResult{err: fmt.Errorf("accept TCP vote: %w", err)}
				return
			}
			_ = connection.SetReadDeadline(time.Now().Add(r.cfg.roundTimeout(round)))
			message := make([]byte, voteWireBytes)
			_, readErr := io.ReadFull(connection, message)
			closeErr := connection.Close()
			if readErr != nil {
				collection <- tcpCollectionResult{err: fmt.Errorf("read TCP vote: %w", readErr)}
				return
			}
			if closeErr != nil {
				collection <- tcpCollectionResult{err: fmt.Errorf("close TCP vote connection: %w", closeErr)}
				return
			}
			vote, err := decodeAndValidateVoteMessage(message, processID, round)
			if err != nil {
				collection <- tcpCollectionResult{err: err}
				return
			}
			received = append(received, vote)
		}
		collection <- tcpCollectionResult{votes: received}
	}()

	sendErrors := make(chan error, len(intended))
	for _, vote := range intended {
		vote := vote
		go func() {
			dialer := net.Dialer{}
			connection, err := dialer.DialContext(ctx, "tcp4", listener.Addr().String())
			if err != nil {
				sendErrors <- fmt.Errorf("connect TCP vote sender %d: %w", vote.validatorID, err)
				return
			}
			_ = connection.SetWriteDeadline(time.Now().Add(r.cfg.roundTimeout(round)))
			message := encodeVoteMessage(processID, round, vote)
			err = writeFull(connection, message)
			closeErr := connection.Close()
			sendErrors <- errors.Join(err, closeErr)
		}()
	}
	var sendErr error
	for range intended {
		sendErr = errors.Join(sendErr, <-sendErrors)
	}
	if sendErr != nil {
		_ = listener.Close()
	}
	collected := <-collection
	endedAt := time.Now()
	if err := errors.Join(sendErr, collected.err); err != nil {
		return nil, startedAt, endedAt, err
	}
	if err := validateCollectedVotes(collected.votes, intended); err != nil {
		return nil, startedAt, endedAt, err
	}
	return collected.votes, startedAt, endedAt, nil
}

func encodeVoteMessage(processID, round int, vote voteRecord) []byte {
	message := make([]byte, voteWireBytes)
	binary.BigEndian.PutUint32(message[0:4], voteWireMagic)
	binary.BigEndian.PutUint32(message[4:8], uint32(processID))
	binary.BigEndian.PutUint32(message[8:12], uint32(round))
	binary.BigEndian.PutUint32(message[12:16], uint32(vote.validatorID))
	message[16] = byte(vote.status)
	digest := modelDigest(processID)
	copy(message[17:], digest[:])
	return message
}

func decodeAndValidateVoteMessage(message []byte, processID, round int) (voteRecord, error) {
	if len(message) != voteWireBytes {
		return voteRecord{}, fmt.Errorf("vote message has %d bytes, expected %d", len(message), voteWireBytes)
	}
	if binary.BigEndian.Uint32(message[0:4]) != voteWireMagic {
		return voteRecord{}, errors.New("vote message magic mismatch")
	}
	if got := int(binary.BigEndian.Uint32(message[4:8])); got != processID {
		return voteRecord{}, fmt.Errorf("vote process ID is %d, expected %d", got, processID)
	}
	if got := int(binary.BigEndian.Uint32(message[8:12])); got != round {
		return voteRecord{}, fmt.Errorf("vote round is %d, expected %d", got, round)
	}
	vote := voteRecord{
		validatorID: int(binary.BigEndian.Uint32(message[12:16])),
		status:      voteStatus(message[16]),
	}
	if vote.status > voteDouble {
		return voteRecord{}, fmt.Errorf("validator %d sent invalid status %d", vote.validatorID, vote.status)
	}
	expectedDigest := modelDigest(processID)
	if string(message[17:]) != string(expectedDigest[:]) {
		return voteRecord{}, fmt.Errorf("validator %d sent a mismatched model digest", vote.validatorID)
	}
	return vote, nil
}

func validateCollectedVotes(received, intended []voteRecord) error {
	if len(received) != len(intended) {
		return fmt.Errorf("collected %d votes, expected %d", len(received), len(intended))
	}
	expected := make(map[int]voteStatus, len(intended))
	for _, vote := range intended {
		expected[vote.validatorID] = vote.status
	}
	seen := make(map[int]struct{}, len(received))
	for _, vote := range received {
		status, exists := expected[vote.validatorID]
		if !exists {
			return fmt.Errorf("unexpected validator ID %d", vote.validatorID)
		}
		if _, duplicate := seen[vote.validatorID]; duplicate {
			return fmt.Errorf("duplicate vote from validator ID %d", vote.validatorID)
		}
		if vote.status != status {
			return fmt.Errorf("validator %d status is %d, expected %d", vote.validatorID, vote.status, status)
		}
		seen[vote.validatorID] = struct{}{}
	}
	sort.Slice(received, func(i, j int) bool {
		return received[i].validatorID < received[j].validatorID
	})
	return nil
}

func modelDigest(processID int) [sha256.Size]byte {
	var encoded [8]byte
	binary.BigEndian.PutUint64(encoded[:], uint64(processID))
	return sha256.Sum256(encoded[:])
}

func writeFull(writer io.Writer, message []byte) error {
	for len(message) > 0 {
		written, err := writer.Write(message)
		if err != nil {
			return err
		}
		if written == 0 {
			return io.ErrShortWrite
		}
		message = message[written:]
	}
	return nil
}

func packVoteStatuses(votes []voteRecord) ([]byte, error) {
	packed := make([]byte, (2*len(votes)+7)/8)
	for i, vote := range votes {
		if vote.status > voteDouble {
			return nil, fmt.Errorf("vote %d has invalid status %d", i, vote.status)
		}
		shift := uint(6 - 2*(i%4))
		packed[i/4] |= byte(vote.status) << shift
	}
	return packed, nil
}

func unpackVoteStatuses(packed []byte, count int) ([]voteStatus, error) {
	if len(packed) != (2*count+7)/8 {
		return nil, fmt.Errorf("packed vote status size is %d, expected %d", len(packed), (2*count+7)/8)
	}
	statuses := make([]voteStatus, count)
	for i := range statuses {
		shift := uint(6 - 2*(i%4))
		statuses[i] = voteStatus((packed[i/4] >> shift) & 0x03)
	}
	return statuses, nil
}

func summaryDigest(processID, round int, statusBytes []byte) [sha256.Size]byte {
	var metadata [16]byte
	binary.BigEndian.PutUint64(metadata[:8], uint64(processID))
	binary.BigEndian.PutUint64(metadata[8:], uint64(round))
	hash := sha256.New()
	_, _ = hash.Write(metadata[:])
	_, _ = hash.Write(statusBytes)
	var digest [sha256.Size]byte
	copy(digest[:], hash.Sum(nil))
	return digest
}

func (r *runner) buildAndVerifyDecisionBlock(states []processState) ([]byte, error) {
	block := make([]byte, 0, r.cfg.summaryUploadBytes())
	for _, state := range states {
		if !state.resolved {
			return nil, fmt.Errorf("process %d is unresolved at decision-block construction", state.id)
		}
		statusBytes, err := packVoteStatuses(state.votes)
		if err != nil {
			return nil, fmt.Errorf("process %d: %w", state.id, err)
		}
		rounds := len(state.votes) / r.cfg.ShardSize
		digest := summaryDigest(state.id, rounds, statusBytes)
		if digest != state.latestSummaryHash {
			return nil, fmt.Errorf("process %d summary hash mismatch", state.id)
		}
		summary := make([]byte, len(statusBytes)+signedSummaryOverheadBytes)
		copy(summary, statusBytes)
		copy(summary[len(statusBytes):], digest[:])
		authors := r.cfg.ShardSize
		if len(state.votes) > r.cfg.ShardSize {
			authors = 2 * r.cfg.ShardSize
		}
		for i := 0; i < authors; i++ {
			block = append(block, summary...)
		}
	}
	if got, want := int64(len(block)), r.cfg.summaryUploadBytes(); got != want {
		return nil, fmt.Errorf("decision block is %d bytes, expected %d", got, want)
	}
	return block, nil
}

func waitUntil(ctx context.Context, deadline time.Time) bool {
	remaining := time.Until(deadline)
	if remaining <= 0 {
		return true
	}
	timer := time.NewTimer(remaining)
	defer timer.Stop()
	select {
	case <-timer.C:
		return true
	case <-ctx.Done():
		return false
	}
}

func waitFor(ctx context.Context, duration time.Duration) (time.Duration, bool) {
	startedAt := time.Now()
	timer := time.NewTimer(duration)
	defer timer.Stop()
	select {
	case <-timer.C:
		return time.Since(startedAt), true
	case <-ctx.Done():
		return time.Since(startedAt), false
	}
}

type outputFilePaths struct {
	rounds      string
	activations string
	summary     string
}

func outputPaths(cfg config) outputFilePaths {
	prefix := string(cfg.Scenario)
	return outputFilePaths{
		rounds:      filepath.Join(cfg.OutputDir, prefix+"-rounds.csv"),
		activations: filepath.Join(cfg.OutputDir, prefix+"-activations.csv"),
		summary:     filepath.Join(cfg.OutputDir, prefix+"-summary.csv"),
	}
}

func prepareOutputFiles(paths outputFilePaths, overwrite bool) error {
	if overwrite {
		return nil
	}
	for _, path := range []string{paths.rounds, paths.activations, paths.summary} {
		if _, err := os.Stat(path); err == nil {
			return fmt.Errorf("output %s already exists; use -overwrite to replace this scenario", path)
		} else if !errors.Is(err, os.ErrNotExist) {
			return fmt.Errorf("inspect output %s: %w", path, err)
		}
	}
	return nil
}

type durableCSV struct {
	file   *os.File
	writer *csv.Writer
}

func newDurableCSV(path string, overwrite bool, header []string) (*durableCSV, error) {
	flags := os.O_WRONLY | os.O_CREATE
	if overwrite {
		flags |= os.O_TRUNC
	} else {
		flags |= os.O_EXCL
	}
	file, err := os.OpenFile(path, flags, 0o644)
	if err != nil {
		return nil, fmt.Errorf("create %s: %w", path, err)
	}
	d := &durableCSV{file: file, writer: csv.NewWriter(file)}
	if err := d.Write(header); err != nil {
		file.Close()
		return nil, fmt.Errorf("write header %s: %w", path, err)
	}
	return d, nil
}

func (d *durableCSV) Write(record []string) error {
	return d.WriteBatch([][]string{record})
}

func (d *durableCSV) WriteBatch(records [][]string) error {
	for _, record := range records {
		if err := d.writer.Write(record); err != nil {
			return err
		}
	}
	d.writer.Flush()
	if err := d.writer.Error(); err != nil {
		return err
	}
	return d.file.Sync()
}

func (d *durableCSV) Close() error {
	if d == nil || d.file == nil {
		return nil
	}
	d.writer.Flush()
	return errors.Join(d.writer.Error(), d.file.Close())
}

var activationHeader = []string{
	"run_id", "scenario", "round", "process_id", "activated_shard_id", "validator_count",
	"vote_transport", "vote_messages", "vote_wire_bytes", "vote_collection_seconds",
	"outcome", "summary_role", "union_validators", "accept_votes", "reject_votes", "no_votes", "double_votes",
	"identical_status", "identical_votes", "identical_fraction", "safety_threshold", "threshold_passed",
	"summary_status_bytes", "summary_wire_bytes", "summary_sha256", "summary_valid",
	"configured_seconds", "observed_seconds", "drift_seconds",
	"started_at", "ended_at",
}

var roundHeader = []string{
	"run_id", "scenario", "round", "status", "active_processes", "resolved_this_round",
	"remaining_processes", "vote_transport", "vote_collection_wall_seconds",
	"configured_seconds", "observed_seconds", "drift_seconds",
	"started_at", "ended_at",
}

var summaryHeader = []string{
	"run_id", "scenario", "status", "started_at", "ended_at", "goos", "goarch", "logical_cpus",
	"shards", "shard_size", "total_validators", "model_validation_seconds",
	"adversary_ratio", "z_score", "z_squared", "first_safety_threshold", "last_safety_threshold",
	"vote_status_encoding", "summary_integrity", "cryptographic_signatures_executed", "vote_transport", "vote_wire_message_bytes",
	"vote_messages_sent", "vote_wire_bytes_sent", "vote_collections", "average_activation_vote_collection_seconds",
	"maximum_activation_vote_collection_seconds", "first_round_vote_collection_wall_seconds",
	"successful_round_configured_seconds", "round_base_seconds", "round_slope_seconds",
	"failed_rounds_configured_seconds", "final_round_configured_seconds",
	"expansion_configured_seconds", "expansion_observed_seconds", "expansion_drift_seconds",
	"summary_authors", "summary_upload_bytes", "bandwidth_bytes_per_second",
	"summary_upload_configured_seconds", "summary_upload_observed_seconds", "summary_upload_drift_seconds",
	"bft_configured_seconds", "bft_observed_seconds", "bft_drift_seconds",
	"round_events", "total_activations", "validated_summaries", "expanded_processes", "completed_decisions", "decision_block_sha256",
	"total_configured_seconds", "total_observed_seconds", "total_drift_seconds",
}

func (r *runner) writeActivations(runID string, activations []activationResult) error {
	records := make([][]string, 0, len(activations))
	for _, a := range activations {
		records = append(records, []string{
			runID, string(r.cfg.Scenario), strconv.Itoa(a.round), strconv.Itoa(a.processID), strconv.Itoa(a.shardID), strconv.Itoa(r.cfg.ShardSize),
			string(r.cfg.VoteTransport), strconv.Itoa(r.cfg.ShardSize), strconv.Itoa(r.cfg.ShardSize * voteWireBytes), seconds(a.voteCollection),
			a.outcome, a.summaryRole, strconv.Itoa(len(a.votes)), strconv.Itoa(a.acceptVotes), strconv.Itoa(a.rejectVotes), strconv.Itoa(a.noVotes), strconv.Itoa(a.doubleVotes),
			a.identicalStatus, strconv.Itoa(a.identicalVotes), float9(a.identicalFraction), float9(a.safetyThreshold), strconv.FormatBool(a.thresholdPassed),
			strconv.Itoa(a.summaryStatusBytes), strconv.Itoa(a.summaryWireBytes), hex.EncodeToString(a.summaryHash[:]), strconv.FormatBool(a.summaryValid),
			seconds(a.configured), seconds(a.observed), seconds(a.observed - a.configured),
			formatTimestamp(a.startedAt), formatTimestamp(a.endedAt),
		})
	}
	return r.activations.WriteBatch(records)
}

func (r *runner) writeRound(runID string, round int, status string, startedAt, endedAt time.Time, voteCollectionWall, configured time.Duration, active, resolved, remaining int) error {
	observed := endedAt.Sub(startedAt)
	return r.rounds.Write([]string{
		runID, string(r.cfg.Scenario), strconv.Itoa(round), status, strconv.Itoa(active), strconv.Itoa(resolved), strconv.Itoa(remaining),
		string(r.cfg.VoteTransport), seconds(voteCollectionWall),
		seconds(configured), seconds(observed), seconds(observed - configured), formatTimestamp(startedAt), formatTimestamp(endedAt),
	})
}

func (r *runner) writeSummary(result runResult) error {
	configuredExpansion := r.cfg.configuredExpansionDuration()
	configuredSummaryUpload := r.cfg.summaryUploadDuration()
	configuredTotal := r.cfg.configuredTotalDuration()
	averageVoteCollection := time.Duration(0)
	if result.VoteCollections > 0 {
		averageVoteCollection = result.VoteCollectionSum / time.Duration(result.VoteCollections)
	}
	return r.summary.Write([]string{
		result.RunID, string(r.cfg.Scenario), result.Status, formatTimestamp(result.StartedAt), formatTimestamp(result.EndedAt),
		runtime.GOOS, runtime.GOARCH, strconv.Itoa(runtime.NumCPU()),
		strconv.Itoa(r.cfg.Shards), strconv.Itoa(r.cfg.ShardSize), strconv.Itoa(r.cfg.Shards * r.cfg.ShardSize), "0.000000000",
		float9(r.cfg.AdversaryRatio), float9(r.cfg.ZScore), float9(r.cfg.ZScore * r.cfg.ZScore), float9(r.cfg.safetyThreshold(1)), float9(r.cfg.safetyThreshold(r.cfg.Shards)),
		"2-bit:accept=00;reject=01;no-vote=10;double-vote=11", "SHA-256", "false (covered by external T_success/T_BFT inputs)",
		string(r.cfg.VoteTransport), strconv.Itoa(voteWireBytes), strconv.Itoa(result.VoteMessagesSent), strconv.FormatInt(result.VoteWireBytesSent, 10), strconv.Itoa(result.VoteCollections),
		seconds(averageVoteCollection), seconds(result.MaxVoteCollection), seconds(result.FirstRoundVoteWall),
		seconds(r.cfg.SuccessfulRound), seconds(r.cfg.RoundBase), seconds(r.cfg.RoundSlope),
		seconds(result.FailedConfigured), seconds(result.FinalConfigured),
		seconds(configuredExpansion), seconds(result.ExpansionObserved), seconds(result.ExpansionObserved - configuredExpansion),
		strconv.Itoa(r.cfg.summaryAuthors()), strconv.FormatInt(r.cfg.summaryUploadBytes(), 10), strconv.FormatFloat(r.cfg.BandwidthBytes, 'f', 3, 64),
		seconds(configuredSummaryUpload), seconds(result.SummaryUploadObserved), seconds(result.SummaryUploadObserved - configuredSummaryUpload),
		seconds(r.cfg.BFT), seconds(result.BFTObserved), seconds(result.BFTObserved - r.cfg.BFT),
		strconv.Itoa(result.RoundEvents), strconv.Itoa(result.TotalActivations), strconv.Itoa(result.ValidatedSummaries), strconv.Itoa(result.ExpandedProcesses), strconv.Itoa(result.CompletedDecisions), hex.EncodeToString(result.DecisionBlockHash[:]),
		seconds(configuredTotal), seconds(result.TotalObserved), seconds(result.TotalObserved - configuredTotal),
	})
}

func seconds(duration time.Duration) string {
	return strconv.FormatFloat(duration.Seconds(), 'f', 9, 64)
}

func float9(value float64) string {
	return strconv.FormatFloat(value, 'f', 9, 64)
}

func formatDuration(duration time.Duration) string {
	return fmt.Sprintf("%.9fs", duration.Seconds())
}

func formatSignedDuration(duration time.Duration) string {
	return fmt.Sprintf("%+.9fs", duration.Seconds())
}

func formatTimestamp(value time.Time) string {
	return value.UTC().Format(time.RFC3339Nano)
}
