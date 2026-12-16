package main

import (
	"context"
	"crypto/ed25519"
	"crypto/rand"
	"crypto/sha256"
	"encoding/binary"
	"errors"
	"fmt"
	"runtime"
	"sync"
	"sync/atomic"
	"time"
)

type messageKind uint8

const (
	messageProposal messageKind = iota + 1
	messageForwardedProposal
	messageVote
)

type message struct {
	kind            messageKind
	sender          int32
	view            uint64
	height          uint64
	digest          [sha256.Size]byte
	parentDigest    [sha256.Size]byte
	leaderSignature [ed25519.SignatureSize]byte
	signature       [ed25519.SignatureSize]byte
}

type broadcast struct {
	message message
}

type cryptoMode string

const (
	cryptoNone    cryptoMode = "none"
	cryptoSHA256  cryptoMode = "sha256"
	cryptoEd25519 cryptoMode = "ed25519"
)

type simulationConfig struct {
	nodes          int
	faults         int
	networkWorkers int
	inboxSize      int
	payloadBytes   int
	crypto         cryptoMode
	delta          time.Duration
	timeout        time.Duration
}

type simulationResult struct {
	duration               time.Duration
	firstFinalization      time.Duration
	certificateDuration    time.Duration
	firstCertificate       time.Duration
	wallDuration           time.Duration
	commitsWithCertificate int
	deliveredMessages      uint64
	broadcasts             uint64
	setupDuration          time.Duration
	goroutines             int
	gomaxprocs             int
}

type identitySet struct {
	publicKeys  []ed25519.PublicKey
	privateKeys []ed25519.PrivateKey
}

type finalizationEvent struct {
	at               time.Time
	certificateReady bool
}

func (cfg simulationConfig) quorum() int {
	return cfg.faults + 1
}

func (cfg simulationConfig) validate() error {
	if cfg.nodes < 2 {
		return errors.New("Sync HotStuff requires at least two replicas")
	}
	if cfg.faults < 0 || cfg.nodes < 2*cfg.faults+1 {
		return fmt.Errorf(
			"invalid Sync HotStuff fault bound: nodes=%d faults=%d requires nodes >= 2*faults+1",
			cfg.nodes,
			cfg.faults,
		)
	}
	if cfg.networkWorkers < 1 {
		return errors.New("network workers must be positive")
	}
	if cfg.inboxSize < 1 {
		return errors.New("inbox size must be positive")
	}
	if cfg.payloadBytes < 1 {
		return errors.New("payload size must be positive")
	}
	if cfg.delta < 0 {
		return errors.New("synchrony bound delta must be non-negative")
	}
	if cfg.timeout <= 0 {
		return errors.New("timeout must be positive")
	}
	switch cfg.crypto {
	case cryptoNone, cryptoSHA256, cryptoEd25519:
		return nil
	default:
		return fmt.Errorf("unsupported crypto mode %q", cfg.crypto)
	}
}

func runSimulation(cfg simulationConfig) (simulationResult, error) {
	if err := cfg.validate(); err != nil {
		return simulationResult{}, err
	}

	setupStart := time.Now()
	identities, err := newIdentitySet(cfg.nodes, cfg.crypto)
	if err != nil {
		return simulationResult{}, err
	}

	payload := make([]byte, cfg.payloadBytes)
	if _, err := rand.Read(payload); err != nil {
		return simulationResult{}, fmt.Errorf("create proposal payload: %w", err)
	}
	digest := sha256.Sum256(payload)

	inboxes := make([]chan message, cfg.nodes)
	for i := range inboxes {
		inboxes[i] = make(chan message, cfg.inboxSize)
	}
	broadcasts := make(chan broadcast, 2*cfg.nodes+1)
	finalized := make(chan finalizationEvent, cfg.nodes)
	certified := make(chan time.Time, cfg.nodes)
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()

	var delivered atomic.Uint64
	var broadcastCount atomic.Uint64
	var workerWG sync.WaitGroup
	workerWG.Add(cfg.networkWorkers)
	for i := 0; i < cfg.networkWorkers; i++ {
		go runNetworkWorker(ctx, &workerWG, broadcasts, inboxes, &delivered)
	}

	quorum := cfg.quorum()
	const leader = 0
	var nodeWG sync.WaitGroup
	nodeWG.Add(cfg.nodes)
	for i := 0; i < cfg.nodes; i++ {
		go runReplica(
			ctx,
			&nodeWG,
			i,
			cfg.nodes,
			leader,
			quorum,
			cfg.delta,
			cfg.crypto,
			identities,
			inboxes[i],
			broadcasts,
			finalized,
			certified,
			&broadcastCount,
		)
	}
	setupDuration := time.Since(setupStart)

	start := time.Now()
	proposal := makeProposal(leader, digest, cfg.crypto, identities.privateKey(leader))
	if !enqueueBroadcast(ctx, broadcasts, proposal, &broadcastCount) {
		return simulationResult{}, errors.New("simulation stopped before proposal broadcast")
	}

	timer := time.NewTimer(cfg.timeout)
	defer timer.Stop()
	firstFinalization := time.Duration(0)
	lastFinalization := time.Duration(0)
	firstCertificate := time.Duration(0)
	lastCertificate := time.Duration(0)
	finalizationCount := 0
	certificateCount := 0
	commitsWithCertificate := 0

	for finalizationCount < cfg.nodes || certificateCount < cfg.nodes {
		select {
		case event := <-finalized:
			elapsed := event.at.Sub(start)
			if firstFinalization == 0 || elapsed < firstFinalization {
				firstFinalization = elapsed
			}
			if elapsed > lastFinalization {
				lastFinalization = elapsed
			}
			if event.certificateReady {
				commitsWithCertificate++
			}
			finalizationCount++
		case at := <-certified:
			elapsed := at.Sub(start)
			if firstCertificate == 0 || elapsed < firstCertificate {
				firstCertificate = elapsed
			}
			if elapsed > lastCertificate {
				lastCertificate = elapsed
			}
			certificateCount++
		case <-timer.C:
			cancel()
			nodeWG.Wait()
			workerWG.Wait()
			return simulationResult{}, fmt.Errorf(
				"consensus timed out after %s (%d/%d finalized, %d/%d certified)",
				cfg.timeout,
				finalizationCount,
				cfg.nodes,
				certificateCount,
				cfg.nodes,
			)
		}
	}
	wallDuration := time.Since(start)

	cancel()
	nodeWG.Wait()
	workerWG.Wait()

	return simulationResult{
		duration:               lastFinalization,
		firstFinalization:      firstFinalization,
		certificateDuration:    lastCertificate,
		firstCertificate:       firstCertificate,
		wallDuration:           wallDuration,
		commitsWithCertificate: commitsWithCertificate,
		deliveredMessages:      delivered.Load(),
		broadcasts:             broadcastCount.Load(),
		setupDuration:          setupDuration,
		goroutines:             runtime.NumGoroutine(),
		gomaxprocs:             runtime.GOMAXPROCS(0),
	}, nil
}

func runNetworkWorker(
	ctx context.Context,
	wg *sync.WaitGroup,
	broadcasts <-chan broadcast,
	inboxes []chan message,
	delivered *atomic.Uint64,
) {
	defer wg.Done()
	for {
		select {
		case <-ctx.Done():
			return
		case item := <-broadcasts:
			for _, inbox := range inboxes {
				select {
				case <-ctx.Done():
					return
				case inbox <- item.message:
					delivered.Add(1)
				}
			}
		}
	}
}

func runReplica(
	ctx context.Context,
	wg *sync.WaitGroup,
	id int,
	nodes int,
	leader int,
	quorum int,
	delta time.Duration,
	mode cryptoMode,
	identities identitySet,
	inbox <-chan message,
	broadcasts chan<- broadcast,
	finalized chan<- finalizationEvent,
	certified chan<- time.Time,
	broadcastCount *atomic.Uint64,
) {
	defer wg.Done()

	seenVotes := make([]uint64, (nodes+63)/64)
	proposalSeen := false
	equivocationDetected := false
	acceptedDigest := [sha256.Size]byte{}
	acceptedParentDigest := [sha256.Size]byte{}
	voteCount := 0
	certificateReady := false
	finalizationReported := false
	var commitTimer *time.Timer
	var commitC <-chan time.Time

	defer func() {
		if commitTimer != nil {
			commitTimer.Stop()
		}
	}()

	acceptProposal := func(msg message) bool {
		if msg.view != 0 || msg.height != 1 || int(msg.sender) != leader {
			return false
		}
		if proposalSeen {
			if msg.digest == acceptedDigest && msg.parentDigest == acceptedParentDigest {
				return false
			}
			if !verifyProposal(msg, mode, identities.publicKey(leader)) {
				return false
			}
			equivocationDetected = true
			if commitTimer != nil {
				commitTimer.Stop()
				commitC = nil
			}
			return false
		}
		if !verifyProposal(msg, mode, identities.publicKey(leader)) {
			return false
		}

		proposalSeen = true
		acceptedDigest = msg.digest
		acceptedParentDigest = msg.parentDigest
		commitTimer = time.NewTimer(2 * delta)
		commitC = commitTimer.C

		forwarded := msg
		forwarded.kind = messageForwardedProposal
		if !enqueueBroadcast(ctx, broadcasts, forwarded, broadcastCount) {
			return false
		}

		vote := makeVote(id, msg, mode, identities.privateKey(id))
		if !enqueueBroadcast(ctx, broadcasts, vote, broadcastCount) {
			return false
		}
		return true
	}

	for {
		select {
		case <-ctx.Done():
			return
		case at := <-commitC:
			commitC = nil
			if equivocationDetected || finalizationReported {
				continue
			}
			finalizationReported = true
			select {
			case finalized <- finalizationEvent{at: at, certificateReady: certificateReady}:
			case <-ctx.Done():
				return
			}
		case msg := <-inbox:
			switch msg.kind {
			case messageProposal, messageForwardedProposal:
				acceptProposal(msg)
			case messageVote:
				if !proposalSeen || msg.view != 0 || msg.height != 1 || msg.digest != acceptedDigest {
					continue
				}
				sender := int(msg.sender)
				if sender < 0 || sender >= nodes || hasBit(seenVotes, sender) {
					continue
				}
				if !verifyVote(msg, mode, identities.publicKey(sender)) {
					continue
				}
				setBit(seenVotes, sender)
				voteCount++
				if voteCount >= quorum && !certificateReady {
					certificateReady = true
					select {
					case certified <- time.Now():
					case <-ctx.Done():
						return
					}
				}
			}
		}
	}
}

func hasBit(bits []uint64, id int) bool {
	return bits[id/64]&(uint64(1)<<uint(id%64)) != 0
}

func setBit(bits []uint64, id int) {
	bits[id/64] |= uint64(1) << uint(id%64)
}

func enqueueBroadcast(
	ctx context.Context,
	broadcasts chan<- broadcast,
	msg message,
	count *atomic.Uint64,
) bool {
	select {
	case broadcasts <- broadcast{message: msg}:
		count.Add(1)
		return true
	case <-ctx.Done():
		return false
	}
}

func newIdentitySet(nodes int, mode cryptoMode) (identitySet, error) {
	if mode != cryptoEd25519 {
		return identitySet{}, nil
	}

	set := identitySet{
		publicKeys:  make([]ed25519.PublicKey, nodes),
		privateKeys: make([]ed25519.PrivateKey, nodes),
	}
	for i := 0; i < nodes; i++ {
		publicKey, privateKey, err := ed25519.GenerateKey(rand.Reader)
		if err != nil {
			return identitySet{}, fmt.Errorf("generate identity %d: %w", i, err)
		}
		set.publicKeys[i] = publicKey
		set.privateKeys[i] = privateKey
	}
	return set, nil
}

func (set identitySet) publicKey(id int) ed25519.PublicKey {
	if id < 0 || id >= len(set.publicKeys) {
		return nil
	}
	return set.publicKeys[id]
}

func (set identitySet) privateKey(id int) ed25519.PrivateKey {
	if id < 0 || id >= len(set.privateKeys) {
		return nil
	}
	return set.privateKeys[id]
}

func makeProposal(
	leader int,
	digest [sha256.Size]byte,
	mode cryptoMode,
	privateKey ed25519.PrivateKey,
) message {
	msg := message{
		kind:   messageProposal,
		sender: int32(leader),
		view:   0,
		height: 1,
		digest: digest,
	}
	if mode == cryptoEd25519 {
		data := proposalSigningBytes(msg)
		sig := ed25519.Sign(privateKey, data[:])
		copy(msg.leaderSignature[:], sig)
	}
	return msg
}

func makeVote(
	sender int,
	proposal message,
	mode cryptoMode,
	privateKey ed25519.PrivateKey,
) message {
	msg := message{
		kind:            messageVote,
		sender:          int32(sender),
		view:            proposal.view,
		height:          proposal.height,
		digest:          proposal.digest,
		parentDigest:    proposal.parentDigest,
		leaderSignature: proposal.leaderSignature,
	}
	if mode == cryptoEd25519 {
		data := voteSigningBytes(msg)
		sig := ed25519.Sign(privateKey, data[:])
		copy(msg.signature[:], sig)
	}
	return msg
}

func verifyProposal(msg message, mode cryptoMode, publicKey ed25519.PublicKey) bool {
	switch mode {
	case cryptoNone:
		return true
	case cryptoSHA256:
		data := proposalSigningBytes(msg)
		_ = sha256.Sum256(data[:])
		return true
	case cryptoEd25519:
		if len(publicKey) != ed25519.PublicKeySize {
			return false
		}
		data := proposalSigningBytes(msg)
		return ed25519.Verify(publicKey, data[:], msg.leaderSignature[:])
	default:
		return false
	}
}

func verifyVote(msg message, mode cryptoMode, publicKey ed25519.PublicKey) bool {
	switch mode {
	case cryptoNone:
		return true
	case cryptoSHA256:
		data := voteSigningBytes(msg)
		_ = sha256.Sum256(data[:])
		return true
	case cryptoEd25519:
		if len(publicKey) != ed25519.PublicKeySize {
			return false
		}
		data := voteSigningBytes(msg)
		return ed25519.Verify(publicKey, data[:], msg.signature[:])
	default:
		return false
	}
}

func proposalSigningBytes(msg message) [1 + 4 + 8 + 8 + 2*sha256.Size]byte {
	var data [1 + 4 + 8 + 8 + 2*sha256.Size]byte
	data[0] = byte(messageProposal)
	binary.LittleEndian.PutUint32(data[1:5], uint32(msg.sender))
	binary.LittleEndian.PutUint64(data[5:13], msg.view)
	binary.LittleEndian.PutUint64(data[13:21], msg.height)
	copy(data[21:21+sha256.Size], msg.digest[:])
	copy(data[21+sha256.Size:], msg.parentDigest[:])
	return data
}

func voteSigningBytes(msg message) [1 + 4 + 8 + 8 + 2*sha256.Size]byte {
	var data [1 + 4 + 8 + 8 + 2*sha256.Size]byte
	data[0] = byte(messageVote)
	binary.LittleEndian.PutUint32(data[1:5], uint32(msg.sender))
	binary.LittleEndian.PutUint64(data[5:13], msg.view)
	binary.LittleEndian.PutUint64(data[13:21], msg.height)
	copy(data[21:21+sha256.Size], msg.digest[:])
	copy(data[21+sha256.Size:], msg.parentDigest[:])
	return data
}
