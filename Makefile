.DEFAULT_GOAL := help

help: ## Show this help message
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

test: ## Run the franustring test suite for every language dir
	@fail=0; \
	for dir in $$(find . -mindepth 2 -name Makefile -exec dirname {} \; | sed 's|^\./||' | sort); do \
		python3 test-all.py $$dir || fail=1; \
	done; \
	exit $$fail

clean: ## Delete built binaries and Emacs backup/auto-save files
	find . -type f \( -name '*~' -o -name '#*#' -o -name '.#*' -o -name '*.bak' \) -delete
	-$(MAKE) -C c clean
	-$(MAKE) -C go clean
	-$(MAKE) -C java clean

.PHONY: help test clean
