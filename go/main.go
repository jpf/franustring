package main

import (
	"fmt"
	"os"
	"strconv"
)

// franustring builds the untruncated stream (whole digits and whole
// "(N)" markers) and slices to n. Position p is always len(s)+1, so no
// separate counter is needed.
func franustring(n int) string {
	s := ""
	for len(s) < n {
		p := len(s) + 1
		if (p+1)%10 == 0 {
			s += fmt.Sprintf("(%d)", p+1)
		} else {
			s += strconv.Itoa(p % 10)
		}
	}
	return s[:n]
}

func main() {
	n, err := strconv.Atoi(os.Args[1])
	if err != nil || n < 0 {
		fmt.Fprintln(os.Stderr, "usage: franustring <non-negative int>")
		os.Exit(1)
	}
	fmt.Println(franustring(n))
}
