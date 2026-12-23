# Usage:
#   make setup BASEROM=/path/to/rom.z64     prepare whichever version the ROM is
#   make VERSION=us                         assemble, link and verify
#   make assets BASEROM=/path/to/rom.z64    extract every supported asset type
#   make progress                           refresh the README tracker

VERSION ?= us
BASEROM ?= baserom.$(VERSION).z64
VENV    ?= .venv
PYTHON  := $(VENV)/bin/python

.PHONY: all setup assets progress

all:
	$(PYTHON) tools/build.py $(VERSION)

$(VENV):
	python3 -m venv $(VENV)
	$(VENV)/bin/pip install -q -r requirements.txt

setup: $(VENV)
	$(PYTHON) tools/setup.py "$(BASEROM)"

assets: $(VENV)
	$(PYTHON) tools/extract_all.py "$(BASEROM)"

progress:
	$(PYTHON) tools/progress.py --update
