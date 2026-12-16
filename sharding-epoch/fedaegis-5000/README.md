# FedAegis wall-clock orchestration runner

This program executes a functional FedAegis vote-summary and shard-expansion state machine. The minimum and maximum scenarios use wall-clock waits. The Monte Carlo scenario executes the same message, threshold, summary, and decision-block checks but uses a virtual clock for the configured timeout, summary-upload, and BFT terms. Model validation is excluded and recorded as zero.

The default parameters are:

```text
H = 250 shards
m = 20 validators per shard
T_success = 0.1 s
Delta_r = 30 + 0.16*r s
T_BFT = 28 s
beta = 100 KiB/s
R = 2499/5000 = 0.4998
z^2 = 18.93 (z = 4.350861984...)
vote transport = channel
```

For equal-sized shards, every activated round computes the paper's adaptive safety threshold:

```text
S_l = R + z*sqrt(R*(1-R)/(l*m))
```

The runner launches one sender goroutine per validator, generates validator-identified wire votes, and collects them independently for each active shard. It encodes the four paper vote statuses in two bits (`00` accept, `01` reject, `10` no-vote, `11` double-vote), decodes and validates that encoding, rejects duplicate/out-of-range validator IDs, hashes the status summary with SHA-256, counts identical votes, and resolves a decision only when `identical_fraction > S_l`.

## Vote transports

`channel` is the default functional-simulation mode. Serialized 49-byte vote messages travel through per-shard Go channels. It has no socket or ephemeral-port dependency, but its collection latency is local scheduler/channel latency rather than network latency.

`tcp` sends the same message through a new IPv4 loopback TCP connection per validator. This measures OS loopback and connection contention on one machine.

The 0.1-second `T_success` and 28-second `T_BFT` are timing inputs and are enacted as deadlines. The program does not repeat the underlying shard or 5000-node BFT benchmarks during these intervals. Cryptographic signatures are therefore not executed again; CSV output records that boundary explicitly. Likewise, aggregate vote-summary upload to the control-chain leader is enacted as a wait of `B_VS/beta`. This is a functional, wall-clock replay of the FedAegis orchestration and timing composition, not a claim that a timer implements network consensus.

In round 1, the runner starts all `H` model-decision activations concurrently. Completed decisions remain resolved. The minimum scenario gives every initial shard 20 identical votes, so all decisions pass `S_1`.

For the maximum timing stress scenario, process 0's cumulative acceptance count is set to `floor(S_l*l*m)` in rounds 1 through 249. The threshold comparison therefore keeps it unresolved. The final shard contributes 20 acceptance votes:

```text
round 249: 2642/4980 = 0.530522088 <= S_249 = 0.530626953
round 250: 2662/5000 = 0.532400000 >  S_250 = 0.530565238
```

Thus only process 0 activates subsequent shards and it resolves in round 250. Only then does the runner wait for the vote summaries to reach the control-chain leader, construct and structurally verify the single decision block, and wait for `T_BFT`. Decision-block proposal, dissemination, and finalization are covered by `T_BFT`; there is no separate decision-block transfer term.

## Run

Run tests first:

```bash
go test ./fedaegis-5000
```

From this directory, run each scenario:

```bash
cd fedaegis-5000
go run . -scenario minimum
go run . -scenario maximum

# Optional loopback transport comparison.
go run . -scenario minimum -vote-transport tcp
```

## Monte Carlo epochs

The Monte Carlo mode generates independently seeded epoch trajectories from an explicit resolution-round distribution. It samples the round `L` in which one potentially delayed model decision resolves; the other 249 model decisions resolve in round 1. If `L=1`, all 250 decisions resolve in the first round. If `L>1`, the delayed decision is assigned uniformly to one of the 250 processes, completed decisions remain final, and only that decision activates in later rounds.

The bundled pilot CDF is a geometric distribution with per-round success probability 0.55, truncated at round 250. This is a stated modeling assumption, not a distribution measured from a deployment and not a reverse-fit to a desired mean. Replace `-round-cdf` with an empirically measured CSV when such data is available. The CSV must contain `round,probability`, use rounds 1 through `H`, and sum to one.

Run 1000 reproducible epochs from the `fedaegis-5000` directory:

```bash
go run . \
  -scenario monte-carlo \
  -clock virtual \
  -epochs 1000 \
  -seed 20260803 \
  -round-cdf cdf/geometric-p055.csv \
  -vote-transport channel \
  -out-dir runs/monte-carlo-p055-seed20260803
```

Each epoch receives a seed derived from the base seed, so the sampled resolution rounds and selected delayed-process IDs are reproducible. Local functional wall time is still measured but can vary with scheduling. The configured epoch time is

```text
T(L) = sum(r=1..L-1, 30 + 0.16*r) + 0.1 + B_VS(L)/(100*1024) + 28.
```

Outputs are written under `runs/`:

```text
minimum-rounds.csv
minimum-activations.csv
minimum-summary.csv
maximum-rounds.csv
maximum-activations.csv
maximum-summary.csv
```

Monte Carlo writes four files under the selected `-out-dir`:

```text
monte-carlo-epochs.csv           one row per sampled epoch
monte-carlo-summary.csv          sample statistics, CDF expectation, and stress bounds
monte-carlo-round-histogram.csv  observed resolution-round counts
monte-carlo-cdf-used.csv         normalized cumulative CDF used by the run
```
