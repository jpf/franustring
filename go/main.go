// Command franustring prints the franustring of length n (os.Args[1])
// to stdout. Port of franustring.py, validated by harness.py.
package main

import (
	"fmt"
	"os"
	"strconv"
	"strings"
)

// franustring returns the franustring of length n. It builds the
// untruncated stream (whole digits and whole "(N)" markers) and slices
// to n: the first n bytes are identical whether or not a final marker
// would have been cut short, so no mid-marker bookkeeping is needed.
func franustring(n int) string {
	var b strings.Builder
	for p := 1; b.Len() < n; {
		if (p+1)%10 == 0 {
			m := fmt.Sprintf("(%d)", p+1)
			b.WriteString(m)
			p += len(m)
		} else {
			b.WriteByte('0' + byte(p%10))
			p++
		}
	}
	return b.String()[:n]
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
