N ?= 0

franustring: main.go go.mod
	go build -o franustring .

run: franustring
	@./franustring $(N)

clean:
	rm -f franustring

.PHONY: run clean
