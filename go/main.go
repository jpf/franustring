// Command franustring prints the franustring of length n (given as the
// first argument) to stdout. It is a port of franustring.py, validated
// by harness.py.
package main

import (
	"fmt"
	"os"
	"strconv"
	"strings"
)

// franustring returns the spec-correct franustring of length n.
//
// Walking 1-indexed positions p = 1..n: position p holds the digit
// p%10, except where a milestone marker "(N)" is inserted. For
// milestone N (every positive multiple of 10) the "(" sits at position
// N-1, the digits of N start at position N, and ")" follows. A marker
// that would extend past n is truncated so the result is exactly n
// characters.
func franustring(n int) string {
	var b strings.Builder
	p := 1
	for p <= n {
		if (p+1)%10 == 0 {
			marker := fmt.Sprintf("(%d)", p+1)
			for _, c := range marker {
				if p > n {
					break
				}
				b.WriteRune(c)
				p++
			}
		} else {
			b.WriteString(strconv.Itoa(p % 10))
			p++
		}
	}
	return b.String()
}

func main() {
	if len(os.Args) < 2 {
		fmt.Fprintln(os.Stderr, "usage: franustring <n>")
		os.Exit(1)
	}
	n, err := strconv.Atoi(os.Args[1])
	if err != nil {
		fmt.Fprintf(os.Stderr, "invalid n: %v\n", err)
		os.Exit(1)
	}
	if n < 0 {
		fmt.Fprintf(os.Stderr, "n must be non-negative, got %d\n", n)
		os.Exit(1)
	}
	fmt.Println(franustring(n))
}
