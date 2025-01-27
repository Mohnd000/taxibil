#ifndef MAIN__H__
#define MAIN__H__ 

#include <avr/io.h>
#include <avr/interrupt.h>
#include <stdint.h>
#include <util/delay.h>

//#define BAUD 9600 
#define BAUD 57600 
//#define UBRR_NORMAL (((F_CPU / (BAUD * 16UL))) - 1)	
#define UBRR_NORMAL (((F_CPU / (BAUD * 8UL))) - 1)	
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

#define BUFFER_SIZE 100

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
    if (data[i] == '\0') break;
  }
}

#endif //MAIN__H__