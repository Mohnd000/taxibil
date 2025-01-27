#ifndef MAIN__H__
#define MAIN__H__

#include <avr/io.h>
#include <avr/interrupt.h>
#include <stdint.h>
#include <util/delay.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>

#define F_CPU 16000000UL
#define BAUD (76800)
#define UBRR_NORMAL (((F_CPU / (BAUD * 16UL))) - 1)
#define RX_INTERRUPT (1<<RXCIE0)
#define TX_INTERRUPT (1<<TXCIE0)
#define ASYNCHRONOUS (0<<UMSEL00) // USART Mode Selection

#define DISABLED    (0<<UPM00)
#define EVEN_PARITY (2<<UPM00)
#define ODD_PARITY  (3<<UPM00)

#define ONE_BIT (0<<USBS0)
#define TWO_BIT (1<<USBS0)

#define FIVE_BIT  (0<<UCSZ00)
#define SIX_BIT   (1<<UCSZ00)
#define SEVEN_BIT (2<<UCSZ00)
#define EIGHT_BIT (3<<UCSZ00)

#define PARSE_SUCCESS 0
#define ERROR -1

#define BUFFER_SIZE 128
#define TOKEN_SIZE 10

typedef enum {
	F,
	B,
	V,
	H,
	FV,
	FH,
	NUM_OF_DRIVE

} drive_e;

void USART_transmit(uint8_t byte) {
	while(!(UCSR0A & (1<<UDRE0))) {};
	UDR0 = byte;
}

uint8_t USART_receive() {
	volatile uint8_t byte;
	while (!(UCSR0A & (1 << RXC0))) {}; //Tthis waits until something is recieved.
	byte = UDR0;
	return byte;
}

void hp_clear_buffer(uint8_t* buffer, uint8_t size) {
	for(int i = 0; i < size; i++) {
		buffer[i] = 0;
	}
}

void hp_send_buffer(uint8_t* buffer, uint8_t size) {
	for(int i = 0; i < size; i++) {
		USART_transmit(buffer[i]);
	}
}

void hp_send_string(char* data) {
	for(int i = 0; ; i++) {
		USART_transmit(data[i]);
		if (data[i] == '\0') {
			//USART_transmit('\n');
			break;
		}
	}
}
/*                                  manual/auto                 F, B, V, H, FV, FH*/
/*                                    dr=%d           th=#f           co=%d*/
void parser(uint8_t* buffer, uint8_t* drive, float* theta, uint8_t* control) {
	char local[BUFFER_SIZE];
    char* save_ptr, token_ptr;
	strncpy(local, (char*)buffer, BUFFER_SIZE - 1);
    local[BUFFER_SIZE - 1] = '\0';

	char* token;
	for (token = strtok_r(local, ";", &save_ptr); token != NULL; token = strtok_r(NULL, ";", &save_ptr)) {
        char local_token[TOKEN_SIZE] = {0};
        strncpy(local_token, token, TOKEN_SIZE - 1);
        local_token[TOKEN_SIZE - 1] = '\0';

        char* key = strtok(local_token, "=");
        char* value = strtok(NULL, "=");

        if (key != NULL && value != NULL) {
            if(strcmp(key, "dr") == 0) *drive = atoi(value);
            if(strcmp(key, "th") == 0) *theta = atof(value);
            if(strcmp(key, "co") == 0) *control = atoi(value);
        }
	}
}
#endif //MAIN__H__
