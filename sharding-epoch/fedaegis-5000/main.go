package main

import (
	"context"
	"flag"
	"fmt"
	"log"
	"os"
	"os/signal"
	"syscall"
)

func main() {
	cfg := defaultConfig()
	scenario := flag.String("scenario", string(cfg.Scenario), "scenario: minimum, maximum, or monte-carlo")
	clock := flag.String("clock", string(cfg.Clock), "clock mode: real or virtual; monte-carlo requires virtual")
	shards := flag.Int("shards", cfg.Shards, "number of parallel shard decisions")
	shardSize := flag.Int("shard-size", cfg.ShardSize, "validators per shard")
	successfulRound := flag.Duration("successful-round", cfg.SuccessfulRound, "successful shard-round duration")
	roundBase := flag.Duration("round-base", cfg.RoundBase, "constant part of failed-round timeout")
	roundSlope := flag.Duration("round-slope", cfg.RoundSlope, "per-round failed-timeout increment")
	bft := flag.Duration("bft", cfg.BFT, "fixed all-validator BFT duration")
	bandwidthKiB := flag.Float64("bandwidth-kib", cfg.BandwidthBytes/1024, "aggregate vote-summary upload bandwidth in KiB/s")
	adversaryRatio := flag.Float64("adversary-ratio", cfg.AdversaryRatio, "global adversary ratio R")
	zScore := flag.Float64("z-score", cfg.ZScore, "normal-distribution z used in S_l")
	voteTransportFlag := flag.String("vote-transport", string(cfg.VoteTransport), "vote transport: channel or tcp")
	outputDir := flag.String("out-dir", cfg.OutputDir, "directory for durable CSV results")
	overwrite := flag.Bool("overwrite", false, "replace existing files for this scenario")
	epochs := flag.Int("epochs", 1000, "number of independently seeded Monte Carlo epochs")
	seed := flag.Int64("seed", 20260803, "base seed used to derive one deterministic seed per epoch")
	roundCDF := flag.String("round-cdf", "cdf/geometric-p055.csv", "fixed resolution-round probability CSV for Monte Carlo")
	flag.Parse()

	cfg.Scenario = scenarioName(*scenario)
	cfg.Shards = *shards
	cfg.ShardSize = *shardSize
	cfg.SuccessfulRound = *successfulRound
	cfg.RoundBase = *roundBase
	cfg.RoundSlope = *roundSlope
	cfg.BFT = *bft
	cfg.BandwidthBytes = *bandwidthKiB * 1024
	cfg.AdversaryRatio = *adversaryRatio
	cfg.ZScore = *zScore
	cfg.VoteTransport = voteTransport(*voteTransportFlag)
	cfg.Clock = clockMode(*clock)
	cfg.OutputDir = *outputDir
	cfg.Overwrite = *overwrite
	if err := cfg.validate(); err != nil {
		log.Fatal(err)
	}

	fmt.Println("FedAegis orchestration runner (model validation excluded)")
	fmt.Printf("scenario=%s clock=%s H=%d m=%d validators=%d R=%.9f z=%.9f vote_transport=%s T_success=%s Delta_r=%s+r*%s T_BFT=%s beta=%.3f KiB/s\n",
		cfg.Scenario, cfg.Clock, cfg.Shards, cfg.ShardSize, cfg.Shards*cfg.ShardSize,
		cfg.AdversaryRatio, cfg.ZScore, cfg.VoteTransport,
		cfg.SuccessfulRound, cfg.RoundBase, cfg.RoundSlope, cfg.BFT, cfg.BandwidthBytes/1024)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	if cfg.Scenario == scenarioMonteCarlo {
		fmt.Printf("monte_carlo epochs=%d base_seed=%d round_cdf=%s\n", *epochs, *seed, *roundCDF)
		if err := runMonteCarlo(ctx, cfg, monteCarloOptions{
			Epochs: *epochs, BaseSeed: *seed, CDFPath: *roundCDF,
			OutputDir: cfg.OutputDir, Overwrite: cfg.Overwrite,
		}, os.Stdout); err != nil {
			log.Fatalf("Monte Carlo run did not complete: %v", err)
		}
		return
	}
	fmt.Printf("S_1=%.9f S_H=%.9f summary_payload=%d bytes summary_upload=%s configured_total=%s\n",
		cfg.safetyThreshold(1), cfg.safetyThreshold(cfg.Shards),
		cfg.summaryUploadBytes(), cfg.summaryUploadDuration(), cfg.configuredTotalDuration())
	if _, err := run(ctx, cfg, os.Stdout); err != nil {
		log.Fatalf("run did not complete: %v", err)
	}
}
