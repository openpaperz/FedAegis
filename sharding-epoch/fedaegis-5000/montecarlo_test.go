package main

import (
	"context"
	"encoding/csv"
	"fmt"
	"math"
	"math/rand"
	"os"
	"path/filepath"
	"strconv"
	"testing"
)

func TestGeometricCDF(t *testing.T) {
	cdf, err := loadRoundCDF(filepath.Join("cdf", "geometric-p055.csv"), 250)
	if err != nil {
		t.Fatal(err)
	}
	if len(cdf) != 250 {
		t.Fatalf("CDF rows: got %d, want 250", len(cdf))
	}
	assertFloat(t, "P(L=1)", cdf[0].Probability, 0.55)
	assertFloat(t, "P(L=2)", cdf[1].Probability, 0.2475)
	assertFloat(t, "CDF total", cdf[len(cdf)-1].Cumulative, 1)

	first := rand.New(rand.NewSource(deriveEpochSeed(20260803, 1)))
	second := rand.New(rand.NewSource(deriveEpochSeed(20260803, 1)))
	for i := 0; i < 100; i++ {
		if got, want := sampleResolutionRound(first, cdf), sampleResolutionRound(second, cdf); got != want {
			t.Fatalf("sample %d is not deterministic: got %d, want %d", i, got, want)
		}
	}
}

func TestArbitraryResolutionPlansFollowThreshold(t *testing.T) {
	for _, resolutionRound := range []int{1, 2, 5, 50, 250} {
		t.Run(strconvItoa(resolutionRound), func(t *testing.T) {
			cfg := defaultConfig()
			cfg.Scenario = scenarioMonteCarlo
			cfg.Clock = clockVirtual
			cfg.ResolutionRounds = make([]int, cfg.Shards)
			for i := range cfg.ResolutionRounds {
				cfg.ResolutionRounds[i] = 1
			}
			cfg.ResolutionRounds[0] = resolutionRound
			if err := cfg.validate(); err != nil {
				t.Fatal(err)
			}

			r := runner{cfg: cfg}
			state := processState{id: 0}
			for round := 1; round <= resolutionRound; round++ {
				summary, err := r.buildAndVerifySummary(state, round)
				if err != nil {
					t.Fatal(err)
				}
				wantPass := round == resolutionRound
				if summary.thresholdPassed != wantPass {
					t.Fatalf("round %d threshold_passed=%t, want %t", round, summary.thresholdPassed, wantPass)
				}
				state.votes = summary.votes
				state.latestSummaryHash = summary.hash
			}
		})
	}
}

func TestMonteCarloWritesOneRowPerEpochWithoutForcedStressCases(t *testing.T) {
	root := t.TempDir()
	cdfPath := filepath.Join(root, "cdf.csv")
	if err := os.WriteFile(cdfPath, []byte("round,probability\n1,1\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	cfg := defaultConfig()
	cfg.Shards = 4
	cfg.ShardSize = 2
	cfg.AdversaryRatio = 0.49
	cfg.ZScore = 0.3
	cfg.Scenario = scenarioMonteCarlo
	cfg.Clock = clockVirtual
	cfg.OutputDir = root
	if err := cfg.validate(); err != nil {
		t.Fatal(err)
	}
	options := monteCarloOptions{Epochs: 12, BaseSeed: 42, CDFPath: cdfPath, OutputDir: root}
	if err := runMonteCarlo(context.Background(), cfg, options, nil); err != nil {
		t.Fatal(err)
	}

	paths := monteCarloOutputPaths(root)
	epochs := readCSV(t, paths.epochs)
	if got, want := len(epochs), options.Epochs+1; got != want {
		t.Fatalf("epoch CSV rows: got %d, want %d", got, want)
	}
	resolutionColumn := csvColumn(t, epochs[0], "resolution_round")
	for row, record := range epochs[1:] {
		if record[resolutionColumn] != "1" {
			t.Fatalf("epoch row %d unexpectedly contains a stress trajectory: resolution_round=%s", row+2, record[resolutionColumn])
		}
	}
	summary := readCSV(t, paths.summary)
	if len(summary) != 2 {
		t.Fatalf("summary CSV rows: got %d, want 2", len(summary))
	}
	meanColumn := csvColumn(t, summary[0], "sample_mean_seconds")
	expectedColumn := csvColumn(t, summary[0], "cdf_expected_seconds")
	theoreticalMinColumn := csvColumn(t, summary[0], "theoretical_min_seconds")
	theoreticalMaxColumn := csvColumn(t, summary[0], "theoretical_max_seconds")
	mean, _ := strconvParseFloat(summary[1][meanColumn])
	expected, _ := strconvParseFloat(summary[1][expectedColumn])
	theoreticalMin, _ := strconvParseFloat(summary[1][theoreticalMinColumn])
	theoreticalMax, _ := strconvParseFloat(summary[1][theoreticalMaxColumn])
	if math.Abs(mean-theoreticalMin) > 1e-9 {
		t.Fatalf("all-minimum sample mean %.9f differs from theoretical minimum %.9f", mean, theoreticalMin)
	}
	if math.Abs(expected-theoreticalMin) > 1e-9 {
		t.Fatalf("all-minimum CDF expectation %.9f differs from theoretical minimum %.9f", expected, theoreticalMin)
	}
	if theoreticalMax <= theoreticalMin {
		t.Fatalf("theoretical stress bounds are invalid: min=%.9f max=%.9f", theoreticalMin, theoreticalMax)
	}
}

func readCSV(t *testing.T, path string) [][]string {
	t.Helper()
	file, err := os.Open(path)
	if err != nil {
		t.Fatal(err)
	}
	defer file.Close()
	records, err := csv.NewReader(file).ReadAll()
	if err != nil {
		t.Fatal(err)
	}
	return records
}

func csvColumn(t *testing.T, header []string, name string) int {
	t.Helper()
	for index, value := range header {
		if value == name {
			return index
		}
	}
	t.Fatalf("CSV column %q not found", name)
	return -1
}

func strconvItoa(value int) string {
	return fmt.Sprintf("round_%d", value)
}

func strconvParseFloat(value string) (float64, error) {
	return strconv.ParseFloat(value, 64)
}
