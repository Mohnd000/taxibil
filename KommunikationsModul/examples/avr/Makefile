PROGRAM_NAME = main
SRC_DIR = src
BUILD_DIR = build
INCLUDE_DIR = include

all: clean upload

# Create the build directory
$(BUILD_DIR):
	mkdir -pv $(BUILD_DIR)


# Compile and build the program for Atmega1284P
$(PROGRAM_NAME): $(BUILD_DIR)
	avr-gcc -mmcu=atmega1284p -Wall -I$(INCLUDE_DIR)/ -Wl,-u,vfprintf -lprintf_flt -lm -Os -o $(BUILD_DIR)/$(PROGRAM_NAME).elf $(SRC_DIR)/$(PROGRAM_NAME).c
	avr-objcopy -j .text -j .data -O ihex $(BUILD_DIR)/$(PROGRAM_NAME).elf $(BUILD_DIR)/$(PROGRAM_NAME).hex

# Upload the built program (hex file) to Atmega1284P using JTAG 
# TODO: turn on 1 Mhz transfer, use correct printf library
upload: $(PROGRAM_NAME)
	avrdude -c atmelice -p m1284p -B 1 -U flash:w:$(BUILD_DIR)/$(PROGRAM_NAME).hex

# Remove build directory with all built files
clean:
	rm -rf $(BUILD_DIR) 
