PROGRAM_NAME = main
SRC_DIR = src
BUILD_DIR = build
INCLUDE_DIR = include

# Compiler flags
C_FLAGS = -mmcu=atmega1284p -Wall -I$(INCLUDE_DIR) -Wl,-u,vfprintf -lprintf_flt -lm

# Gather all C source files in the SRC_DIR
SRC_FILES = $(wildcard $(SRC_DIR)/*.c)
OBJ_FILES = $(patsubst $(SRC_DIR)/%.c,$(BUILD_DIR)/%.o,$(SRC_FILES))

all: clean upload

# Create the build directory
$(BUILD_DIR):
	mkdir -pv $(BUILD_DIR)

# Compile and build the program for Atmega1284P
$(PROGRAM_NAME): $(OBJ_FILES) | $(BUILD_DIR)
	avr-gcc $(C_FLAGS) -Os -o $(BUILD_DIR)/$(PROGRAM_NAME).elf $(OBJ_FILES)
	avr-objcopy -j .text -j .data -O ihex $(BUILD_DIR)/$(PROGRAM_NAME).elf $(BUILD_DIR)/$(PROGRAM_NAME).hex

# Compile each C source file into an object file
$(BUILD_DIR)/%.o: $(SRC_DIR)/%.c | $(BUILD_DIR)
	avr-gcc $(C_FLAGS) -c $< -o $@

# Upload the built program (hex file) to Atmega1284P using JTAG 
upload: $(PROGRAM_NAME)
	avrdude -c atmelice -p m1284p -B 1 -U flash:w:$(BUILD_DIR)/$(PROGRAM_NAME).hex

# Remove build directory with all built files
clean:
	rm -rf $(BUILD_DIR)
