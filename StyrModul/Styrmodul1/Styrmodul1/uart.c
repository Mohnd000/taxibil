/*
 * uart.c
 *
 * Created: 2024-11-15 11:25:50
 *  Author: felos046
 */ 

#include <avr/io.h>

void UART0_init(unsigned int baudrate) {
	// Beräkna UBRR (USART Baud Rate Register) värde
	unsigned int ubrr = 16000000 / 16 / baudrate - 1;

	// Ställ in baudrate
	UBRR0H = (unsigned char)(ubrr >> 8);
	UBRR0L = (unsigned char)ubrr;

	// Aktivera mottagare och avsändare
	UCSR0B = (1 << RXEN0) | (1 << TXEN0);

	// Ställ in dataformat: 8 databitar, 1 stoppbit
	UCSR0C = (1 << UCSZ01) | (1 << UCSZ00);  // UCSZ01 och UCSZ00 för 8 bitar
}
