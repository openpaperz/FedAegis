package main

import (
	"context"
	"encoding/csv"
	"math"
	"os"
	"path/filepath"
	"testing"
	"time"
)

func TestDefaultConfiguredEndpoints(t *testing.T) {
	cfg := defaultConfig()
	if got, want := cfg.summaryUploadBytes(), int64(505000); got != want {
		t.Fatalf("minimum summary upload bytes: got %d, want %d", got, want)
	}
	assertDuration(t, "minimum summary upload", cfg.summaryUploadDuration(), 4*time.Second+931640625*time.Nanosecond)
	assertDuration(t, "minimum total", cfg.configuredTotalDuration(), 33*time.Second+31640625*time.Nanosecond)

	cfg.Scenario = scenarioMaximum
	if got, want := cfg.summaryUploadBytes(), int64(556820); got != want {
		t.Fatalf("maximum summary upload bytes: got %d, want %d", got, want)
	}
	assertDuration(t, "maximum failed rounds", cfg.failedRoundsDuration(), 12450*time.Second)
	assertDuration(t, "maximum summary upload", cfg.summaryUploadDuration(), 5*time.Second+437695312*time.Nanosecond)
	assertDuration(t, "maximum total", cfg.configuredTotalDuration(), 12483*time.Second+537695312*time.Nanosecond)
	if err := cfg.validate(); err != nil {
		t.Fatal(err)
	}
	assertFloat(t, "S_1", cfg.safetyThreshold(1), 0.986241119102)
	assertFloat(t, "S_249", cfg.safetyThreshold(249), 0.530626953309)
	assertFloat(t, "S_250", cfg.safetyThreshold(250), 0.530565237704)
}

func TestShortMaximumRunWritesDurableTraces(t *testing.T) {
	cfg := defaultConfig()
	cfg.Shards = 4
	cfg.ShardSize = 2
	cfg.Scenario = scenarioMaximum
	cfg.AdversaryRatio = 0.49
	cfg.ZScore = 0.3
	cfg.SuccessfulRound = 2 * time.Millisecond
	cfg.RoundBase = 3 * time.Millisecond
	cfg.RoundSlope = time.Millisecond
	cfg.BFT = 2 * time.Millisecond
	cfg.BandwidthBytes = 100 * 1024 * 1024
	cfg.OutputDir = t.TempDir()

	result, err := run(context.Background(), cfg, nil)
	if err != nil {
		t.Fatal(err)
	}
	if result.Status != "completed" || result.RoundEvents != 4 || result.TotalActivations != 7 || result.CompletedDecisions != 4 {
		t.Fatalf("unexpected result: %+v", result)
	}
	paths := outputPaths(cfg)
	if got := csvRows(t, paths.rounds); got != 5 {
		t.Fatalf("round CSV rows including header: got %d, want 5", got)
	}
	if got := csvRows(t, paths.activations); got != 8 {
		t.Fatalf("activation CSV rows including header: got %d, want 8", got)
	}
	if got := csvRows(t, paths.summary); got != 2 {
		t.Fatalf("summary CSV rows including header: got %d, want 2", got)
	}
}

func TestInterruptedRunStillWritesSummary(t *testing.T) {
	cfg := defaultConfig()
	cfg.Shards = 2
	cfg.ShardSize = 2
	cfg.Scenario = scenarioMaximum
	cfg.AdversaryRatio = 0.49
	cfg.ZScore = 0.1
	cfg.SuccessfulRound = time.Millisecond
	cfg.RoundBase = time.Second
	cfg.RoundSlope = 0
	cfg.BFT = 0
	cfg.BandwidthBytes = 1e12
	cfg.OutputDir = t.TempDir()

	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Millisecond)
	defer cancel()
	result, err := run(ctx, cfg, nil)
	if err == nil {
		t.Fatal("expected cancellation error")
	}
	if result.Status != "interrupted" {
		t.Fatalf("status: got %q, want interrupted", result.Status)
	}
	if got := csvRows(t, outputPaths(cfg).summary); got != 2 {
		t.Fatalf("summary CSV rows including header: got %d, want 2", got)
	}
}

func TestTwoBitVoteStatusRoundTrip(t *testing.T) {
	votes := []voteRecord{
		{validatorID: 0, status: voteAccept},
		{validatorID: 1, status: voteReject},
		{validatorID: 2, status: voteNone},
		{validatorID: 3, status: voteDouble},
		{validatorID: 4, status: voteReject},
	}
	packed, err := packVoteStatuses(votes)
	if err != nil {
		t.Fatal(err)
	}
	if len(packed) != 2 || packed[0] != 0x1b || packed[1] != 0x40 {
		t.Fatalf("unexpected packed statuses: %x", packed)
	}
	decoded, err := unpackVoteStatuses(packed, len(votes))
	if err != nil {
		t.Fatal(err)
	}
	for i := range votes {
		if decoded[i] != votes[i].status {
			t.Fatalf("status %d: got %d, want %d", i, decoded[i], votes[i].status)
		}
	}
}

func TestChannelAndTCPVoteTransports(t *testing.T) {
	cfg := defaultConfig()
	cfg.Shards = 4
	cfg.ShardSize = 20
	cfg.AdversaryRatio = 0.49
	cfg.ZScore = 0.3
	state := processState{id: 2}
	baseRunner := runner{cfg: cfg}
	intended, err := baseRunner.scenarioVotes(state, 1)
	if err != nil {
		t.Fatal(err)
	}

	for _, transport := range []voteTransport{transportChannel, transportTCP} {
		t.Run(string(transport), func(t *testing.T) {
			cfg.VoteTransport = transport
			r := runner{cfg: cfg}
			received, startedAt, endedAt, err := r.collectVotes(context.Background(), state.id, 1, intended)
			if err != nil {
				t.Fatal(err)
			}
			if len(received) != cfg.ShardSize {
				t.Fatalf("received %d votes, want %d", len(received), cfg.ShardSize)
			}
			if endedAt.Before(startedAt) {
				t.Fatalf("negative collection interval: %s to %s", startedAt, endedAt)
			}
			for i := range received {
				if received[i] != intended[i] {
					t.Fatalf("vote %d: got %+v, want %+v", i, received[i], intended[i])
				}
			}
		})
	}
}

func TestThresholdDrivesMinimumAndMaximumPaths(t *testing.T) {
	minimumCfg := defaultConfig()
	minimumRunner := runner{cfg: minimumCfg}
	minimum, err := minimumRunner.buildAndVerifySummary(processState{id: 0}, 1)
	if err != nil {
		t.Fatal(err)
	}
	if !minimum.thresholdPassed || minimum.acceptVotes != 20 || minimum.identicalFraction != 1 {
		t.Fatalf("minimum summary did not pass S_1: %+v", minimum)
	}

	maximumCfg := defaultConfig()
	maximumCfg.Scenario = scenarioMaximum
	maximumRunner := runner{cfg: maximumCfg}
	state := processState{id: 0}
	for round := 1; round <= maximumCfg.Shards; round++ {
		summary, err := maximumRunner.buildAndVerifySummary(state, round)
		if err != nil {
			t.Fatal(err)
		}
		if round < maximumCfg.Shards && summary.thresholdPassed {
			t.Fatalf("maximum path passed early in round %d: fraction=%.9f S_l=%.9f", round, summary.identicalFraction, summary.safetyThreshold)
		}
		if round == maximumCfg.Shards && !summary.thresholdPassed {
			t.Fatalf("maximum path did not pass final round: fraction=%.9f S_l=%.9f", summary.identicalFraction, summary.safetyThreshold)
		}
		state.votes = summary.votes
		state.latestSummaryHash = summary.hash
	}
	if got, want := len(state.votes), 5000; got != want {
		t.Fatalf("final union validators: got %d, want %d", got, want)
	}
	if got := summaryDigest(state.id, maximumCfg.Shards, mustPack(t, state.votes)); got != state.latestSummaryHash {
		t.Fatal("final summary digest mismatch")
	}
}

func csvRows(t *testing.T, path string) int {
	t.Helper()
	file, err := os.Open(filepath.Clean(path))
	if err != nil {
		t.Fatal(err)
	}
	defer file.Close()
	records, err := csv.NewReader(file).ReadAll()
	if err != nil {
		t.Fatal(err)
	}
	return len(records)
}

func assertDuration(t *testing.T, label string, got, want time.Duration) {
	t.Helper()
	if got != want {
		t.Fatalf("%s: got %s, want %s", label, got, want)
	}
}

func assertFloat(t *testing.T, label string, got, want float64) {
	t.Helper()
	if math.Abs(got-want) > 1e-9 {
		t.Fatalf("%s: got %.12f, want %.12f", label, got, want)
	}
}

func mustPack(t *testing.T, votes []voteRecord) []byte {
	t.Helper()
	packed, err := packVoteStatuses(votes)
	if err != nil {
		t.Fatal(err)
	}
	return packed
}
