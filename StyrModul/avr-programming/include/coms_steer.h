#ifndef COMS__H__
#define COMS__H__

#include <avr/io.h>
#include <avr/interrupt.h>
#include <stdint.h>
#include <util/delay.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>

#define F_CPU 16000000UL 
//#define BAUD 9600
#define BAUD 76800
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

#define BUFFER_SIZE 50
#define TOKEN_SIZE 10

/*
======================================
|IMPORTANT: COPY THESE TO YOUR FOLDER|
|variables on top                    |
|interrupt does not matter where     |
======================================
volatile uint8_t buffer_index = 0;
uint8_t recieve_buffer[BUFFER_SIZE] = {0};
uint8_t send_buffer[BUFFER_SIZE] = {0};
volatile uint8_t status = 0;

ISR(USART0_RX_vect) {
	uint8_t byte = UDR0;
	if (buffer_index == BUFFER_SIZE) buffer_index = 0;
	recieve_buffer[(buffer_index++)] = byte;
	if ((char)byte == '\0' || (char)byte == '\n') {
		for (int i = 0; i < BUFFER_SIZE; i++) send_buffer[i] = recieve_buffer[i];
		buffer_index = 0;
		status = 1;
		hp_clear_buffer(recieve_buffer, BUFFER_SIZE);
	}
}

======================================
|IMPORTANT: Call this at the begining|
|of your main function               |
======================================
USART_init();
hp_clear_buffer(recieve_buffer, BUFFER_SIZE);
hp_clear_buffer(send_buffer, BUFFER_SIZE);
sei();
perform_handshake(send_buffer); IMPORTANT! TURN THIS OFF IF YOU WANT TO DEBUG


==========================
|EXAMPLE CODE FOR SENDING|
==========================
IMPORTANT INFORMATION:
1.ALWAYS END THE STRING WITH '\n', this ensures that python interprets as a line when reading
2.TURN ON CORRECT PRINTF FUNCTION in atmel settings in atmel settings, otherwise you will get a '?' instead of float
3. ';' between each new key, '=' between each key and value 
snprintf(send_buffer, BUFFER_SIZE, "an=%f;ac=%f\n", angle, acceleration); 
hp_send_string(send_buffer);


==========================
|EXAMPLE CODE FOR RECIEVEING|
==========================
IMPORTANT: Make sure interrupts are turned on. status is set when we recieve a whole string ending in \0. All strings sent from the raspberry pi
has to end in \0.
if (status == 1) {
    cli();
	parser(uint8_t* buffer, uint8_t* drive, float* theta, uint8_t* control)
    status = 0;
    sei();
} 
*/
typedef enum direction_e {
	S,
	F,
	B,
	FV,
	FH,
	NUM_OF_DIR
} direction;


void USART_transmit(uint8_t byte) {
	while(!(UCSR0A & (1<<UDRE0))) {};
	UDR0 = byte;
}

uint8_t USART_receive() {
	volatile uint8_t byte;
	while (!(UCSR0A & (1 << RXC0))) ; //Tthis waits until something is recieved.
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

/*                                  manual/auto                S, F, B, FV, FH*/
/*                                    dr=%d           th=#f           co=%d*/
void parser(uint8_t* buffer, volatile uint8_t* drive, volatile float* theta, volatile direction* control) {
	char local[BUFFER_SIZE];
    char* save_ptr, token_ptr;
	
	uint8_t drive_local = 0;
	float theta_local = 0.0f;
	direction control_local = 0;

	for (int i = 0; i < BUFFER_SIZE - 1; i++) {
		local[i] = buffer[i];
		if (buffer[i] == '\0') {
			local[i] = '\0';
			break;
		}
	}

	char* token;
	for (token = strtok_r(local, ";", &save_ptr); token != NULL; token = strtok_r(NULL, ";", &save_ptr)) {
		char local_token[TOKEN_SIZE] = {0};
		strncpy(local_token, token, TOKEN_SIZE - 1);
		local_token[TOKEN_SIZE - 1] = '\0';

		char* key = strtok(local_token, "=");
		char* value = strtok(NULL, "=");

		if (key != NULL && value != NULL) {
			if(strcmp(key, "dr") == 0) {
				uint8_t local_value = atoi(value);
				if (0 <= local_value && local_value < NUM_OF_DIR) {
					drive_local = atoi(value);
				}
			}
			if(strcmp(key, "th") == 0) {
				theta_local = (float)atof(value);

			}
			if(strcmp(key, "co") == 0) {
				uint8_t local_value = atoi(value);
				if (0 <= local_value && local_value < NUM_OF_DIR) {
					control_local  = (direction)local_value;
				}

			}
		}
	}
	*drive = drive_local;
	*theta = theta_local;
	*control = control_local;
}


void USART_init() {
	//set baud rate using UBRR
	UBRR0H = UBRR_NORMAL >> 8;
	UBRR0L = UBRR_NORMAL;
	
	//enable receiver and transmitter
	UCSR0B = (1<<RXEN0) | RX_INTERRUPT |(1<<TXEN0);

	//frame data: 8 bit, 2 stop bit
	UCSR0C = ASYNCHRONOUS | DISABLED | TWO_BIT | EIGHT_BIT;
}

#endif //COMS__H__
