package main

import (
	"fmt"
	"os"
	"time"
)

func main() {
	// Open the file for writing, creating it if it does not exist.
	file, err := os.OpenFile("output_spdl.txt", os.O_CREATE|os.O_WRONLY, 0644)
	if err != nil {
		fmt.Println("Error opening file:", err)
		return
	}
	// Ensure the file is closed when the function returns.
	defer file.Close()

	round := 5
	count := 10
	result := make([]float64, count)
	//nodeCount := 4
	for i := 0; i < count; i++ {
		nodeCount := (i + 1) * 15
		sum := time.Duration(0)
		msg := 0
		for j := 0; j < round; j++ {
			c := NewConsensus(nodeCount, 100*time.Millisecond)
			msg = c.messageCount
			start := time.Now()
			c.Process()
			elapsed := time.Since(start)
			sum += elapsed
		}
		res := sum / time.Duration(round)
		result[i] = res.Seconds()
		str := fmt.Sprintf("spdl time: %v [%d] %d\n", res, nodeCount, msg)
		fmt.Print(str)

		// Write the content to the file.
		_, err = file.WriteString(str)
		if err != nil {
			fmt.Println("Error writing to file:", err)
			return
		}
	}
	fmt.Println(result)
	str := fmt.Sprintln(result)
	// Write the content to the file.
	_, err = file.WriteString(str)
	if err != nil {
		fmt.Println("Error writing to file:", err)
		return
	}
}
