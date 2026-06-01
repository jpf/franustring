N ?= 0

franustring: franustring.c
	gcc -O2 -o franustring franustring.c

run: franustring
	@./franustring $(N)

clean:
	rm -f franustring

.PHONY: run clean
