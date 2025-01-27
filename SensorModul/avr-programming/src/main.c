/*
 * GccApplication1.c
 *
 * Created: 2024-11-18 10:41:13
 * Author : albal207
 */ 
#define F_CPU 16000000UL

#include <avr/io.h>
#include <avr/interrupt.h>
#include <stdint.h>
#include <util/delay.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include "coms_sensor.h"

/*---------------------Declare_functions------------------------*/
#define ECHO PB2    //3
#define TRIG PA0   // 40
#define OUTPUT_PIN PA6  //34
#define OUTPUT_PIN_ PA7  

/*Declare functions*/
void send_trig(void);
void init(void);
float us_to_cm(float time_us);
float get_speed(void);
int expression(float time_us, float speed );

/*Declare variables*/
const float CIRC = 0.025; // The wheel's circumference in meters (c/10)
volatile uint16_t  curr_left_time, last_left_time= 0;
volatile uint16_t  curr_right_time, last_right_time= 0;
volatile uint16_t echo_duration = 0;

volatile float speed  = 0;
volatile float distance = 0;
volatile uint16_t counter = 0;


volatile uint8_t buffer_index = 0;
uint8_t recieve_buffer[BUFFER_SIZE] = {0};
uint8_t send_buffer[BUFFER_SIZE] = {0};
volatile uint8_t status = 0;
/*--------------------------------------------------------------*/


/*---------------------Initialize------------------------*/

/*Initialize code and pins*/
void init(void){
	//Set PB2 as input
	DDRB &= ~(1 << ECHO);
	//Set PA0 as output
	DDRA |= (1 << TRIG); 
	//Set PA6 as output
	DDRA |= (1 << OUTPUT_PIN);
	//Set PA7 as output
	DDRA |= (1 << OUTPUT_PIN_);
	//Activate interrupts
	EICRA |= (1 << ISC01) |(1 << ISC00) | (1 << ISC11) | (1 << ISC10)|  (1 << ISC21) |  (1 << ISC20) ;
	EIMSK = (1 << INT1) | (1 << INT0)| (1 << INT2) ; // kanske aktivera INT2, OM DET FUNKAR	
	//init Timer 
	//___________ ECHO_______________
	TCCR3A = 0; 
	TCCR3B = (1 << CS12) | (1 << CS10); //1024
	TCNT3 = 0; // echo
	//___________ HALL_______________
	TCCR1A = 0;                          
    TCCR1B = (1 << CS12) | (1 << CS10);  // 1024
	TCNT1 = 0; // Speed
	//___________AFTER_ECHO_______________
	TCCR2A = 0;                          
    TCCR2B = (1 << CS22) | (1 << CS21)| (1 << CS20);   //1024
	OCR2A = 155 ;//155; // ((16 000 000 * 0.01 (10 MS) ) / 1024 ) -1 
	TIMSK2 = (1 << OCIE2A ); // AKTIVERA COUNTER
	TCNT2 = 0; // AFTER ECHO DURATION

}
/*--------------------------------------------------------------*/

/*---------------------ULTRA_LJUDSSENSOR------------------------*/


/*Sending trigger to ultraljudssensor*/
void send_trig(void){
	PORTA |= (1 << TRIG); // Set PA0 high
	_delay_us(10);   
	PORTA &= ~(1 << TRIG); // Set PA0 low
}

/*Converts microseconds (us) to centimeters (cm)*/
float us_to_cm(float time_us){
	//Calculates the distance based on the speed of sound.
	return (time_us*1.15);	
}
/*--------------------------------------------------------------*/

/*---------------------Halleffektsensor-------------------------*/
//maybe should be double, however float for now
float get_speed(void){
	float time_L = curr_left_time * 0.000064;
	float time_R = curr_right_time * 0.000064;
	
	if (time_L !=0 && time_R !=0){
		float right_speed = CIRC/time_R;
		float left_speed = CIRC/time_L;
		counter +=1;
		if (counter >= 1000){
 			curr_right_time =0;
 			curr_left_time=0;
 			counter = 0;
 		}

		return ((left_speed+right_speed)/2)*3.6;	
	}
	return -1;
}

/*--------------------------------------------------------------*/
/*----------------------SEND_TO_COMMUNICATION--------------------*/

int expression(float time_us, float speed ){
	if (time_us==-1 && speed ==-1){ //F U and F H
		return 1;
	}else if (time_us==-1 && speed !=-1){ // F U and T H
		return 2;
	}  else if (time_us !=-1 && speed !=-1){ // T U and T H
		return 3;
	} else if (time_us !=-1 && speed ==-1){ // T U and F H
		return 4;
	}
	return 0;
}

static void perform_handshake(uint8_t* buffer) {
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

int main(void) {
	USART_init();
	hp_clear_buffer(recieve_buffer, BUFFER_SIZE);
	hp_clear_buffer(send_buffer, BUFFER_SIZE);
	int exp =0;
	init();
	send_trig();
	sei();
	//perform_handshake(send_buffer);
	while(1){
		cli();
		
		speed = get_speed();
		
		exp = expression(echo_duration, speed);
		switch(exp){
			case 1:
				speed = 0;
				distance = 0;
				break;
			case 2:
				distance = 0;
				break;
			case 3:
				distance = us_to_cm(echo_duration);
				break;
			case 4:
				speed = 0;
				distance = us_to_cm(echo_duration);
				break;
		}
		sei();
	}
	return 0;
}

/*--------------------------------------------------------------*/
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

ISR(INT0_vect){
	uint16_t tic = TCNT1; // THIS read is the timestamp
	curr_left_time = tic - last_left_time; // to be read by main()
	last_left_time = tic; // to be used next interrupt;
	counter = 0;
}

ISR(INT1_vect){
	uint16_t tic = TCNT1; // THIS read is the timestamp
	curr_right_time = tic - last_right_time; // to be read by main()
	last_right_time = tic; // to be used next interrupt;
}

ISR(INT2_vect){
	if ( (EICRA & (1 << ISC20)  ) ==  (0 << ISC20) ){ // falling
		echo_duration = TCNT3;
		PORTA = (1 << OUTPUT_PIN) | (0 << OUTPUT_PIN_); // for testing
		EICRA |= (1 << ISC20); //make it rising
		snprintf(send_buffer, BUFFER_SIZE, "se:sp=%f;di=%f;\n", speed, distance); 
		hp_send_string(send_buffer);
		TCNT2 = 0; // START AFTER ECHO TIMER
	}else{  //risinng
		TCNT3 = 0;
		PORTA = (0 << OUTPUT_PIN) | (1 << OUTPUT_PIN_); // for testing
		EICRA &= ~(1 << ISC20); // make it falling
	}
}

ISR(TIMER2_COMPA_vect){
	send_trig();
}

/*ISR(TIMER1_OVF_vect) {
    overflow_count++; // overflow_count will overflow every 544 years.
}*/