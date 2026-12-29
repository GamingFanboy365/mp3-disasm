# make ROM=/path/to/mario-party-3.z64     builds build/puzzle-party-advance.gba
# make test                               rules and cartridge tests
# MENU=no                                 a build without "Return to menu"
# TIMING=fail                             a build that acts like a slow flash cart

CROSS ?= arm-none-eabi-
PYTHON ?= python3
ROM ?=
MENU ?= yes
B := build$(if $(TIMING),-$(TIMING))$(if $(filter no,$(MENU)),-no-menu)
GEN := build/gen
OBJ := $(addprefix $(B)/,crt0.o cartbus.o save.o sound.o rules.o main.o assets.o)
ARCH := -mcpu=arm7tdmi -mthumb -mthumb-interwork
CFLAGS := $(ARCH) -O2 -std=gnu11 -Wall -Wextra -ffreestanding -fno-strict-aliasing \
          -ffunction-sections -I$(GEN) $(if $(filter fail,$(TIMING)),-DCART_TIMING_TEST_FAIL) \
          $(if $(filter no,$(MENU)),-DNO_RETURN_TO_MENU)

all: $(B)/puzzle-party-advance.gba

$(GEN)/assets.S: convert.py sound_from_rom.py
	@test -n "$(ROM)" || { echo "say where your Mario Party 3 ROM is: make ROM=..."; exit 1; }
	$(PYTHON) convert.py "$(ROM)" -o $(GEN)

$(B)/%.o: %.c hw.h rules.h $(GEN)/assets.S
	@mkdir -p $(B)
	$(CROSS)gcc $(CFLAGS) -c $< -o $@

$(B)/crt0.o: crt0.S
	@mkdir -p $(B)
	$(CROSS)gcc $(ARCH) -c $< -o $@

$(B)/assets.o: $(GEN)/assets.S
	@mkdir -p $(B)
	$(CROSS)gcc $(ARCH) -I$(GEN) -Wa,-I$(GEN) -c $< -o $@

$(B)/puzzle-party-advance.elf: $(OBJ) gba.ld
	$(CROSS)gcc $(ARCH) -nostartfiles -nostdlib -T gba.ld -Wl,-Map,$(B)/puzzle-party-advance.map \
	    $(OBJ) -lgcc -lc -lgcc -o $@

$(B)/puzzle-party-advance.gba: $(B)/puzzle-party-advance.elf make_cartridge.py
	$(CROSS)objcopy -O binary $< $(B)/puzzle-party-advance.bin
	$(PYTHON) make_cartridge.py $(B)/puzzle-party-advance.bin $@

test: all
	$(MAKE) TIMING=fail
	$(MAKE) MENU=no
	$(MAKE) -C test PYTHON=$(PYTHON)

clean:
	rm -rf build build-fail build-no-menu

.PHONY: all test clean
