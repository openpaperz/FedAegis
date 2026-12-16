# 5000-node Sync HotStuff single-machine benchmark (control chain)

For one block at height 1:

1. the view-0 leader broadcasts a signed proposal extending genesis;
2. each replica that first receives a valid, non-equivocating proposal forwards
   the leader-signed proposal, broadcasts its own signed vote, and starts a
   `2*delta` commit timer;
3. `f+1` distinct signed votes form a certificate;
4. a replica commits when its timer expires if it has not detected leader
   equivocation or left the view.

The default fault bound is `f=floor((N-1)/2)` and the certificate threshold is `f+1`. Thus, with 5000 replicas, `f=2499` and the certificate threshold is 2500.

## Scope

The executable measures one honest-leader steady-state block. It implements proposal forwarding, unique-voter certificate construction, the non-blocking `2*delta` commit rule, equivocation detection, and optional Ed25519 signatures. It does not inject Byzantine behavior and does not execute the view-change path. The `faults` flag configures the proven fault bound and certificate threshold; it does not create faulty replicas.

## Certificate timing check

Sync HotStuff commits after `2*delta` because the synchrony assumption ensures that certificates and any equivocation evidence propagate before the timer expires. A single-machine execution can violate a small configured `delta` because millions of channel deliveries are serialized onto a few CPU cores.

The benchmark therefore reports both:

- `consensus`: when the last replica's `2*delta` timer expires;
- `all-certified`: when the last replica obtains an `f+1` certificate.

`certificate-before-commit=PASS` only when every replica has a certificate before committing. If it fails, `consensus` is the protocol's configured timer value, but it is not a valid normal-path measurement for that configured bound.

This check captures the certificate-timing condition used by the normal-path argument. It is not a full verification that every individual channel delivery completed within one `delta`; this benchmark does not emulate physical links.

## Run

From this directory:

```bash
go run . -nodes 5000 -runs 3 -crypto none -delta 14s -out records-5000-none.csv
go run . -nodes 5000 -runs 3 -crypto sha256 -delta 14s -out records-5000-sha256.csv
go run . -nodes 5000 -runs 1 -crypto ed25519 -delta 90s -timeout 10m -out records-5000-ed25519.csv
```

The checked-in results use the bounds above because they pass the certificate timing check on the recorded machine. If a run fails on another machine, increase `delta` until it covers at least half the reported certificate formation time, plus scheduling margin. 

Useful flags:

- `-workers`: concurrent broadcast fan-out workers;
- `-inbox`: per-replica channel capacity;
- `-payload-bytes`: proposal size, hashed once before consensus;
- `-crypto`: `none`, `sha256`, or `ed25519`;
- `-delta`: assumed one-way synchronous message delay bound;
- `-timeout`: maximum wall-clock time per run.
