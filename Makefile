DOCKER ?= docker
JEKYLL_IMAGE ?= jekyll/jekyll:latest
PYTHON ?= python3
NODE ?= node

.PHONY: build serve check

build:
	$(DOCKER) run --rm -v "$(CURDIR):/srv/jekyll" -w /srv/jekyll $(JEKYLL_IMAGE) jekyll build

serve:
	$(DOCKER) run --rm -p 127.0.0.1:4000:4000 -v "$(CURDIR):/srv/jekyll" -w /srv/jekyll $(JEKYLL_IMAGE) jekyll serve --host 0.0.0.0

check: build
	$(PYTHON) tests/verify_site.py
	$(NODE) --test tests/hero_motion.test.cjs