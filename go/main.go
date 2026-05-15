// Command franustring prints the franustring of length n (os.Args[1])
// to stdout. Port of franustring.py, validated by harness.py.
package main

import (
	"fmt"
	"iter"
	"os"
	"strconv"
)

// stream yields the one true (infinite) franustring, byte by byte. It
// knows nothing about any length: a digit '0'+p%10 at each position p,
// except where the milestone marker "(p+1)" is spliced in.
func stream() iter.Seq[byte] {
	return func(yield func(byte) bool) {
		for p := 1; ; {
			if (p+1)%10 == 0 {
				m := fmt.Sprintf("(%d)", p+1)
				for i := 0; i < len(m); i++ {
					if !yield(m[i]) {
						return
					}
				}
				p += len(m)
			} else {
				if !yield('0' + byte(p%10)) {
					return
				}
				p++
			}
		}
	}
}

// franustring is just the first n bytes of that stream.
func franustring(n int) string {
	b := make([]byte, 0, n)
	for c := range stream() {
		if len(b) == n {
			break
		}
		b = append(b, c)
	}
	return string(b)
}

func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "usage: franustring <n>")
		os.Exit(1)
	}
	n, err := strconv.Atoi(os.Args[1])
	if err != nil || n < 0 {
		fmt.Fprintln(os.Stderr, "n must be a non-negative integer")
		os.Exit(1)
	}
	fmt.Println(franustring(n))
}
