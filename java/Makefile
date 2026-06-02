N ?= 0

Franustring.class: Franustring.java
	javac Franustring.java

run: Franustring.class
	@java Franustring $(N)

clean:
	rm -f Franustring.class

.PHONY: run clean
