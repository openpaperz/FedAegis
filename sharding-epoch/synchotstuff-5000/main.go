package main

import (
	"encoding/csv"
	"flag"
	"fmt"
	"log"
	"math"
	"os"
	"runtime"
	"strconv"
	"time"
)

type runRecord struct {
	run       int
	result    simulationResult
	timestamp time.Time
}

func main() {
	defaultWorkers := runtime.GOMAXPROCS(0)
	nodes := flag.Int("nodes", 5000, "number of Sync HotStuff replicas")
	faults := flag.Int("faults", -1, "fault bound; default is floor((nodes-1)/2)")
	runs := flag.Int("runs", 3, "number of benchmark runs")
	workers := flag.Int("workers", defaultWorkers, "number of network fan-out workers")
	inbox := flag.Int("inbox", 64, "per-replica inbox capacity")
	payloadBytes := flag.Int("payload-bytes", 256*1024, "proposal payload size; the payload is hashed once and protocol messages carry its digest")
	cryptoFlag := flag.String("crypto", string(cryptoNone), "message verification mode: none, sha256, or ed25519")
	delta := flag.Duration("delta", 50*time.Millisecond, "assumed maximum one-way message delay")
	timeout := flag.Duration("timeout", 10*time.Minute, "timeout for one run")
	output := flag.String("out", "records.csv", "CSV output path; empty disables CSV output")
	flag.Parse()

	if *faults < 0 {
		*faults = (*nodes - 1) / 2
	}
	if *runs < 1 {
		log.Fatal("runs must be positive")
	}

	cfg := simulationConfig{
		nodes:          *nodes,
		faults:         *faults,
		networkWorkers: *workers,
		inboxSize:      *inbox,
		payloadBytes:   *payloadBytes,
		crypto:         cryptoMode(*cryptoFlag),
		delta:          *delta,
		timeout:        *timeout,
	}
	if err := cfg.validate(); err != nil {
		log.Fatal(err)
	}

	fmt.Println("Sync HotStuff single-machine steady-state benchmark")
	fmt.Printf("nodes=%d faults=%d quorum=f+1=%d workers=%d inbox=%d crypto=%s payload=%d bytes delta=%s GOMAXPROCS=%d\n",
		cfg.nodes,
		cfg.faults,
		cfg.quorum(),
		cfg.networkWorkers,
		cfg.inboxSize,
		cfg.crypto,
		cfg.payloadBytes,
		cfg.delta,
		runtime.GOMAXPROCS(0),
	)
	fmt.Println("timer: leader proposal broadcast -> last replica's 2*delta commit timer expires")
	fmt.Println("certificate timing check: every replica must form an f+1 vote certificate before its commit timer expires")

	records := make([]runRecord, 0, *runs)
	for i := 0; i < *runs; i++ {
		result, err := runSimulation(cfg)
		if err != nil {
			log.Fatalf("run %d: %v", i+1, err)
		}
		records = append(records, runRecord{run: i + 1, result: result, timestamp: time.Now()})
		syncStatus := "FAIL"
		if result.commitsWithCertificate == cfg.nodes {
			syncStatus = "PASS"
		}
		fmt.Printf(
			"run %d/%d: consensus=%s first-final=%s all-certified=%s first-certified=%s wall=%s certificate-before-commit=%s (%d/%d) delivered=%d broadcasts=%d setup=%s\n",
			i+1,
			*runs,
			result.duration,
			result.firstFinalization,
			result.certificateDuration,
			result.firstCertificate,
			result.wallDuration,
			syncStatus,
			result.commitsWithCertificate,
			cfg.nodes,
			result.deliveredMessages,
			result.broadcasts,
			result.setupDuration,
		)
	}

	minDuration, averageDuration, maxDuration := summarize(records, func(result simulationResult) time.Duration {
		return result.duration
	})
	minCertificate, averageCertificate, maxCertificate := summarize(records, func(result simulationResult) time.Duration {
		return result.certificateDuration
	})
	fmt.Printf("consensus summary: min=%s avg=%s max=%s\n", minDuration, averageDuration, maxDuration)
	fmt.Printf("certificate summary: min=%s avg=%s max=%s\n", minCertificate, averageCertificate, maxCertificate)

	allSynchronous := true
	for _, record := range records {
		if record.result.commitsWithCertificate != cfg.nodes {
			allSynchronous = false
			break
		}
	}
	if !allSynchronous {
		fmt.Println("WARNING: configured delta was too small for every replica to certify before committing; do not report consensus_seconds as a valid normal-path measurement.")
	}

	if *output != "" {
		if err := writeCSV(*output, cfg, records); err != nil {
			log.Fatal(err)
		}
		fmt.Printf("wrote %s\n", *output)
	}
}

func summarize(
	records []runRecord,
	value func(simulationResult) time.Duration,
) (time.Duration, time.Duration, time.Duration) {
	minDuration := time.Duration(math.MaxInt64)
	maxDuration := time.Duration(0)
	total := time.Duration(0)
	for _, record := range records {
		duration := value(record.result)
		if duration < minDuration {
			minDuration = duration
		}
		if duration > maxDuration {
			maxDuration = duration
		}
		total += duration
	}
	return minDuration, total / time.Duration(len(records)), maxDuration
}

func writeCSV(path string, cfg simulationConfig, records []runRecord) error {
	file, err := os.Create(path)
	if err != nil {
		return fmt.Errorf("create CSV: %w", err)
	}
	defer file.Close()

	writer := csv.NewWriter(file)
	defer writer.Flush()
	if err := writer.Write([]string{
		"timestamp",
		"run",
		"nodes",
		"faults",
		"quorum",
		"network_workers",
		"inbox_size",
		"crypto",
		"payload_bytes",
		"delta_seconds",
		"consensus_seconds",
		"first_finalization_seconds",
		"all_certified_seconds",
		"first_certificate_seconds",
		"wall_seconds",
		"commits_with_certificate",
		"certificate_before_commit",
		"delivered_messages",
		"broadcasts",
		"setup_seconds",
		"gomaxprocs",
	}); err != nil {
		return fmt.Errorf("write CSV header: %w", err)
	}

	for _, record := range records {
		result := record.result
		syncStatus := "fail"
		if result.commitsWithCertificate == cfg.nodes {
			syncStatus = "pass"
		}
		if err := writer.Write([]string{
			record.timestamp.Format(time.RFC3339Nano),
			strconv.Itoa(record.run),
			strconv.Itoa(cfg.nodes),
			strconv.Itoa(cfg.faults),
			strconv.Itoa(cfg.quorum()),
			strconv.Itoa(cfg.networkWorkers),
			strconv.Itoa(cfg.inboxSize),
			string(cfg.crypto),
			strconv.Itoa(cfg.payloadBytes),
			strconv.FormatFloat(cfg.delta.Seconds(), 'f', 9, 64),
			strconv.FormatFloat(result.duration.Seconds(), 'f', 9, 64),
			strconv.FormatFloat(result.firstFinalization.Seconds(), 'f', 9, 64),
			strconv.FormatFloat(result.certificateDuration.Seconds(), 'f', 9, 64),
			strconv.FormatFloat(result.firstCertificate.Seconds(), 'f', 9, 64),
			strconv.FormatFloat(result.wallDuration.Seconds(), 'f', 9, 64),
			strconv.Itoa(result.commitsWithCertificate),
			syncStatus,
			strconv.FormatUint(result.deliveredMessages, 10),
			strconv.FormatUint(result.broadcasts, 10),
			strconv.FormatFloat(result.setupDuration.Seconds(), 'f', 9, 64),
			strconv.Itoa(result.gomaxprocs),
		}); err != nil {
			return fmt.Errorf("write CSV row: %w", err)
		}
	}
	if err := writer.Error(); err != nil {
		return fmt.Errorf("flush CSV: %w", err)
	}
	return nil
}
