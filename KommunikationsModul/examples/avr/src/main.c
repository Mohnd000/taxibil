#include "main.h"

volatile uint8_t buffer_index = 0;
uint8_t recieve_buffer[BUFFER_SIZE] = {0};
uint8_t send_buffer[BUFFER_SIZE] = {0};
volatile uint8_t status = 0;

void USART_init() {
	//set baud rate using UBRR
	UBRR0H = UBRR_NORMAL >> 8;
	UBRR0L = UBRR_NORMAL;
	
	//enable receiver and transmitter
	UCSR0B = (1<<RXEN0) | RX_INTERRUPT |(1<<TXEN0);

	//frame data: 8 bit, 2 stop bit
	UCSR0C = ASYNCHRONOUS | DISABLED | TWO_BIT | EIGHT_BIT;
}

void perform_handshake(uint8_t* buffer) {
	for(;;) {
		hp_send_string("ZION");
		if (status == 1) {
			cli();
			status = 0;
			if (strcmp((const char*)&buffer[0], "MONO") == 0) {
				hp_send_string(buffer);
				hp_clear_buffer(buffer, BUFFER_SIZE);
				sei();
				return;
			}
			sei();
		}
	}
}

int main() {
    USART_init();
    hp_clear_buffer(recieve_buffer, BUFFER_SIZE);
    hp_clear_buffer(send_buffer, BUFFER_SIZE);
    uint8_t drive = 1;
    uint8_t control = 3;
    float theta = 10.23;
    
    sei();
    //perform_handshake(send_buffer);

    while (1) {
	snprintf(send_buffer, BUFFER_SIZE, "dr=%u;th=%f;co=%u\n", drive, theta, control); // IMPORTANT!!!! TURN ON CORRECT PRINTF FUNCTION
        hp_send_string(send_buffer);
    }
    return 0;
}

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
