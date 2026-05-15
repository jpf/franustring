#include <stdio.h>
#include <stdlib.h>

/* Port of franustring.py. Build the untruncated stream (whole digits
 * and whole "(N)" markers); position p is always len+1. Print n chars. */
int main(int argc, char **argv) {
	int n = atoi(argv[1]), len = 0;
	char *s = malloc(n + 16);
	while (len < n) {
		int p = len + 1;
		if ((p + 1) % 10 == 0)
			len += sprintf(s + len, "(%d)", p + 1);
		else
			s[len++] = '0' + p % 10;
	}
	s[n] = 0;
	printf("%s\n", s);
}
