.DEFAULT_GOAL := help

help: ## Show this help message
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

clean: ## Delete Emacs backup and auto-save files
	find . -type f \( -name '*~' -o -name '#*#' -o -name '.#*' -o -name '*.bak' \) -delete

.PHONY: help clean
