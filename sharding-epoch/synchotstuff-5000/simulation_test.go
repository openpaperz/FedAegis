package main

import (
	"context"
	"crypto/sha256"
	"sync"
	"sync/atomic"
	"testing"
	"time"
)

func TestRunSimulation(t *testing.T) {
	cfg := simulationConfig{
		nodes:          10,
		faults:         4,
		networkWorkers: 4,
		inboxSize:      8,
		payloadBytes:   1024,
		crypto:         cryptoSHA256,
		delta:          100 * time.Millisecond,
		timeout:        5 * time.Second,
	}

	result, err := runSimulation(cfg)
	if err != nil {
		t.Fatal(err)
	}
	if result.duration < 2*cfg.delta {
		t.Fatalf("commit occurred before the 2*delta timer: %s", result.duration)
	}
	if result.broadcasts != uint64(1+2*cfg.nodes) {
		t.Fatalf("expected leader proposal plus one forward and vote per replica; got %d broadcasts", result.broadcasts)
	}
	if result.deliveredMessages == 0 {
		t.Fatal("expected delivered messages")
	}
	if result.commitsWithCertificate != cfg.nodes {
		t.Fatalf("expected every replica to certify before commit; got %d/%d", result.commitsWithCertificate, cfg.nodes)
	}
	if result.certificateDuration > result.duration {
		t.Fatalf("certificates formed after commit despite a passing timing check: certificate=%s commit=%s", result.certificateDuration, result.duration)
	}
}

func TestInvalidFaultBound(t *testing.T) {
	cfg := simulationConfig{
		nodes:          10,
		faults:         5,
		networkWorkers: 1,
		inboxSize:      1,
		payloadBytes:   1,
		crypto:         cryptoNone,
		delta:          time.Millisecond,
		timeout:        time.Second,
	}
	if err := cfg.validate(); err == nil {
		t.Fatal("expected invalid Sync HotStuff fault bound")
	}
}

func TestRunSimulationEd25519(t *testing.T) {
	cfg := simulationConfig{
		nodes:          5,
		faults:         2,
		networkWorkers: 2,
		inboxSize:      4,
		payloadBytes:   128,
		crypto:         cryptoEd25519,
		delta:          100 * time.Millisecond,
		timeout:        5 * time.Second,
	}

	result, err := runSimulation(cfg)
	if err != nil {
		t.Fatal(err)
	}
	if result.broadcasts != uint64(1+2*cfg.nodes) {
		t.Fatalf("unexpected broadcast count: %d", result.broadcasts)
	}
	if result.commitsWithCertificate != cfg.nodes {
		t.Fatalf("expected all Ed25519 replicas to certify before commit; got %d/%d", result.commitsWithCertificate, cfg.nodes)
	}
}

func TestDefault5000NodeQuorum(t *testing.T) {
	cfg := simulationConfig{nodes: 5000, faults: (5000 - 1) / 2}
	if cfg.faults != 2499 {
		t.Fatalf("unexpected fault bound: %d", cfg.faults)
	}
	if cfg.quorum() != 2500 {
		t.Fatalf("unexpected f+1 quorum: %d", cfg.quorum())
	}
}

func TestLeaderEquivocationCancelsCommit(t *testing.T) {
	const nodes = 3
	identities, err := newIdentitySet(nodes, cryptoEd25519)
	if err != nil {
		t.Fatal(err)
	}

	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	inbox := make(chan message, 4)
	broadcasts := make(chan broadcast, 8)
	finalized := make(chan finalizationEvent, 1)
	certified := make(chan time.Time, 1)
	var broadcastCount atomic.Uint64
	var wg sync.WaitGroup
	wg.Add(1)
	go runReplica(
		ctx,
		&wg,
		0,
		nodes,
		0,
		2,
		20*time.Millisecond,
		cryptoEd25519,
		identities,
		inbox,
		broadcasts,
		finalized,
		certified,
		&broadcastCount,
	)

	first := makeProposal(0, sha256.Sum256([]byte("block-a")), cryptoEd25519, identities.privateKey(0))
	second := makeProposal(0, sha256.Sum256([]byte("block-b")), cryptoEd25519, identities.privateKey(0))
	inbox <- first
	inbox <- second

	select {
	case <-finalized:
		t.Fatal("replica committed despite receiving two valid equivocating leader proposals")
	case <-time.After(100 * time.Millisecond):
	}

	cancel()
	wg.Wait()
}
