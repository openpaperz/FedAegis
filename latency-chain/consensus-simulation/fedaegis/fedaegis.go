package main

import (
	"math"
	"sync"
	"time"
)

const (
	FA_Block        = iota // 1, may contain local model validate latency
	FA_Vote                // Floor(Sl*nodeInRoundL) + 1
	FA_VoteSummary         // initShardNode = 15
	FA_ControlBlock        // 1. simulate global consensus as sync hotstuff.
	FA_ControlVote         // c.N - c.F (c.N = all nodes = 150)
)

type Message struct {
	Type        int
	Latency     time.Duration
	ProcessTime time.Duration
}

type Consensus struct {
	mCh       chan *Message
	processCh chan *Message

	blockSignal        chan bool
	voteSignal         chan bool
	voteSummarySignal  chan bool
	controlBlockSignal chan bool
	controlVoteSignal  chan bool

	N                 int // total node count
	F                 int //
	voteQuorum        int
	voteSummaryQuorum int
	controlVoteQuorum int

	messageCount int

	// sync wait
	wg sync.WaitGroup
}

func NewConsensus(nodeInRoundL int, latency time.Duration, totalN int) *Consensus {
	c := &Consensus{
		processCh:          make(chan *Message),
		blockSignal:        make(chan bool),
		voteSignal:         make(chan bool),
		voteSummarySignal:  make(chan bool),
		controlBlockSignal: make(chan bool),
		controlVoteSignal:  make(chan bool),

		N: totalN,
		F: (totalN - 1) / 2,
	}
	c.voteQuorum = int(math.Floor(Sl(nodeInRoundL)*float64(nodeInRoundL))) + 1

	c.voteSummaryQuorum = 15
	c.controlVoteQuorum = c.N - c.F
	messageCount := 1 + c.voteQuorum + c.voteSummaryQuorum + 1 + c.controlVoteQuorum
	c.mCh = make(chan *Message, messageCount)
	c.messageCount = messageCount * totalN // for debug 10 models

	c.mCh <- &Message{
		Type:        FA_Block,
		Latency:     latency,
		ProcessTime: 26 * time.Millisecond, //0, local validate latency for 100 trainers
	}
	for i := 0; i < c.voteQuorum; i++ {
		c.mCh <- &Message{
			Type:        FA_Vote,
			Latency:     latency,
			ProcessTime: 0,
		}
	}
	for i := 0; i < c.voteSummaryQuorum; i++ {
		c.mCh <- &Message{
			Type:        FA_VoteSummary,
			Latency:     latency,
			ProcessTime: 0,
		}
	}
	c.mCh <- &Message{
		Type:        FA_ControlBlock,
		Latency:     latency,
		ProcessTime: 0,
	}
	for i := 0; i < c.controlVoteQuorum; i++ {
		c.mCh <- &Message{
			Type:        FA_ControlVote,
			Latency:     latency,
			ProcessTime: 0,
		}
	}
	return c
}

// Sl returns S_l, i.e. the safety value in round l.
func Sl(nodePerShard int) float64 {
	R := 0.5
	z := 3.0 // b = 2
	return R + math.Sqrt(z*z*R*(1-R)/float64(nodePerShard))
}

func (c *Consensus) Process() {
	defer func() {
		close(c.mCh)
		close(c.processCh)
		close(c.blockSignal)
		close(c.voteSignal)
		close(c.voteSummarySignal)
		close(c.controlBlockSignal)
		close(c.controlVoteSignal)
	}()

	c.wg.Add(1)
	go func() {
		defer c.wg.Done()

		voteCount := 0
		voteSummaryCount := 0
		controlVoteCount := 0
		// process messages
	processLoop:
		for m := range c.processCh {
			switch m.Type {
			case FA_Block:
				c.blockSignal <- true
			case FA_Vote:
				voteCount++
				if voteCount >= c.voteQuorum {
					c.voteSignal <- true
				}
			case FA_VoteSummary:
				voteSummaryCount++
				if voteSummaryCount >= c.voteSummaryQuorum {
					c.voteSummarySignal <- true
				}
			case FA_ControlBlock:
				c.controlBlockSignal <- true
			case FA_ControlVote:
				controlVoteCount++
				if controlVoteCount >= c.controlVoteQuorum {
					break processLoop
				}
			}
		}

		//defer set go routine done
	}()

	voteCount := 0
	voteSummaryCount := 0
	controlVoteCount := 0
processLoop:
	for m := range c.mCh {
		go func(m *Message) {
			time.Sleep(m.Latency + m.ProcessTime)
			c.processCh <- m
		}(m)
		switch m.Type {
		case FA_Block:
			<-c.blockSignal
		case FA_Vote:
			voteCount++
			if voteCount >= c.voteQuorum { // should only run once
				<-c.voteSignal
			}
		case FA_VoteSummary:
			voteSummaryCount++
			if voteSummaryCount >= c.voteSummaryQuorum { // should only run once
				<-c.voteSummarySignal
			}
		case FA_ControlBlock:
			<-c.controlBlockSignal
		case FA_ControlVote:
			controlVoteCount++
			if controlVoteCount >= c.controlVoteQuorum {
				break processLoop
			}
		}
	}

	//<-c.controlVoteSignal
	// wait for all goroutine done
	c.wg.Wait()
}
