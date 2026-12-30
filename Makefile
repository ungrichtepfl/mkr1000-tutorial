MAKEFLAGS += --warn-undefined-variables
SHELL := /bin/bash
.SHELLFLAGS := -u -o pipefail -c

.EXTRA_PREREQS := Makefile

SRC_DIR := .
BUILD_DIR := ./build
SPECS_FILE := ./mkr1000.specs
LINKER_SCRIPT_SRC := ./mkr1000.ld.S
LINKER_SCRIPT := ${BUILD_DIR}/mkr1000.ld

ARMGGC_ROOT := /opt/arm-gnu-toolchain-15.2.rel1-x86_64-arm-none-eabi
SYSROOT := ${ARMGGC_ROOT}/arm_none_eabi
CC_BIN := ${ARMGGC_ROOT}/bin
CC := ${CC_BIN}/arm-none-eabi-gcc --sysroot=${SYSROOT}
OBJCOPY := ${CC_BIN}/arm-none-eabi-objcopy

CSTANDART := gnu23
ARM_FLAGS := -mcpu=cortex-m0plus
CFLAGS := ${ARM_FLAGS} -std=${CSTANDART} -MMD -MP -ffreestanding
LD_FLAGS := ${ARM_FLAGS} --specs=${SPECS_FILE} -T ${LINKER_SCRIPT}

FIRMWARE_ELF := ${BUILD_DIR}/main.elf
FIRMWARE_BIN := ${BUILD_DIR}/main.bin

SOURCES := $(filter-out ${LINKER_SCRIPT_SRC},$(wildcard ${SRC_DIR}/*.c) $(wildcard ${SRC_DIR}/*.S))
OBJS := $(addprefix ${BUILD_DIR}/,$(addsuffix .o,$(notdir $(basename ${SOURCES}))))

# NOTE: Change when you switch compiler
SANITIZE_OUTPUT_CMD := 2>&1 >/dev/null | sed 's/$(subst /,\/,${CC_BIN})\///g' | sed 's/lib\/gcc\/arm-none-eabi\///g' | sed 's/15\.2\.1\///g' | sed 's/\.\.\///g'

BOOTLOADER_SIZE  := 0x2000

.DELETE_ON_ERROR:

.PHONY: compiledb
compiledb: | ${BUILD_DIR}
	compiledb -o ${BUILD_DIR}/compile_commands.json make all

.PHONY: all
all: ${FIRMWARE_ELF}

${FIRMWARE_ELF}: ${OBJS} ${LINKER_SCRIPT} ${SPECS_FILE}
	${CC} ${LD_FLAGS} -o $@ ${OBJS} ${SANITIZE_OUTPUT_CMD}

${FIRMWARE_BIN}: ${FIRMWARE_ELF}
	${OBJCOPY} -O binary $< $@

${BUILD_DIR}/%.o: ${SRC_DIR}/%.c | ${BUILD_DIR}
	${CC} ${CFLAGS} -c -o $@ $< ${SANITIZE_OUTPUT_CMD}

${BUILD_DIR}/%.o: ${SRC_DIR}/%.S | ${BUILD_DIR}
	${CC} ${CFLAGS} -c -o $@ $< ${SANITIZE_OUTPUT_CMD}

${LINKER_SCRIPT}: ${LINKER_SCRIPT_SRC} | ${BUILD_DIR}
	${CC} -E -P -DBOOTLOADER_SIZE=${BOOTLOADER_SIZE} -o $@ $< ${SANITIZE_OUTPUT_CMD}

${BUILD_DIR}:
	mkdir -p ${BUILD_DIR}

-include ${OBJS:.o=.d} ${LINKER_SCRIPT}.d

.PHONY: clean
clean:
	rm ${BUILD_DIR} -rf

.PHONY: flash
flash: ${FIRMWARE_BIN}
	bossac -p /dev/ttyACM0 --arduino-erase # Resets arduino to bootloader mode
	sleep 3 # takes a while until it is in bootloader mode
	bossac -p /dev/ttyACM0 --erase --write --verify --reset -o ${BOOTLOADER_SIZE} ${FIRMWARE_BIN}

