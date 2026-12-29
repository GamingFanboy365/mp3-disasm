# Needs gcc, libmgba-dev, numpy; `make -C .. ROM=...` has to come first.
PYTHON ?= python3
B := ../build/test
PARTS := 0 750 1500 2250

all: rules gba

rules: $(addprefix rules-,$(PARTS))

$(B)/rules: test_rules.c ../rules.c ../rules.h
	@mkdir -p $(B)
	gcc -O1 -g -Wall -Wextra -fsanitize=address,undefined -o $@ test_rules.c ../rules.c

rules-%: $(B)/rules
	@$(B)/rules 750 $*

gba:
	$(PYTHON) test_gba.py

.PHONY: all rules gba
