package main

import (
	"time"
)

const (
	PBFT_PrePrepare = iota
	PBFT_Prepare
	PBFT_Commit
)

type Message struct {
	Type        int
	Latency     time.Duration
	ProcessTime time.Duration
}

type Consensus struct {
	mCh           chan *Message
	processCh     chan *Message
	blockSignal   chan bool
	prepareSignal chan bool
	stopCh        chan bool
	N             int
	F             int

	messageCount int
}

func NewConsensus(N int, latency time.Duration) *Consensus {
	c := &Consensus{
		processCh:     make(chan *Message),
		blockSignal:   make(chan bool),
		prepareSignal: make(chan bool),
		stopCh:        make(chan bool),
		N:             N,
		F:             (N - 1) / 3,
	}
	messageCount := 1 + 2*(c.N-c.F)
	c.mCh = make(chan *Message, messageCount)
	c.messageCount = messageCount * N * 10 // for debug 10 models

	c.mCh <- &Message{
		Type:        PBFT_PrePrepare,
		Latency:     latency,
		ProcessTime: 382 * time.Millisecond, //0,
	}
	for i := 0; i < c.N-c.F; i++ {
		c.mCh <- &Message{
			Type:        PBFT_Prepare,
			Latency:     latency,
			ProcessTime: 0,
		}
	}
	for i := 0; i < c.N-c.F; i++ {
		c.mCh <- &Message{
			Type:        PBFT_Commit,
			Latency:     latency,
			ProcessTime: 0,
		}
	}
	return c
}

// local model -> leader -> 1 block{local model}
// member: local validate -> (broadcast prepare) <- 2/3 prepare -> (broadcast commit) <- 2/3 commit -> aggregate.
// local validate + aggregate = process time.
func (c *Consensus) Process() {
	defer func() {
		close(c.mCh)
		close(c.processCh)
		close(c.blockSignal)
		close(c.prepareSignal)
		close(c.stopCh)
	}()

	go func() {
		prepareCount := 0
		commitCount := 0
		// process messages
		for m := range c.processCh {
			//fmt.Println(m)
			if m.Type == PBFT_PrePrepare {
				c.blockSignal <- true
			} else if m.Type == PBFT_Prepare {
				prepareCount++
				if prepareCount >= c.N-c.F {
					c.prepareSignal <- true
				}
			} else if m.Type == PBFT_Commit {
				commitCount++
				if commitCount >= c.N-c.F {
					c.stopCh <- true
					break
				}
			}
		}
	}()

	prepareCount := 0
	commitCount := 0
	for m := range c.mCh {
		go func(m *Message) {
			time.Sleep(m.Latency + m.ProcessTime)
			c.processCh <- m
		}(m)
		if m.Type == PBFT_PrePrepare {
			<-c.blockSignal
		} else if m.Type == PBFT_Prepare {
			prepareCount++
			if prepareCount >= c.N-c.F {
				<-c.prepareSignal
			}
		} else if m.Type == PBFT_Commit {
			commitCount++
			if commitCount >= c.N-c.F {
				break
			}
		}
	}
	<-c.stopCh
}
