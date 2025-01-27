/*
 * Styrmodul1.c
 *
 * Created: 2024-11-05 11:57:46
 * Author : felos046
 */ 

//TODO: kommunikation fungerar inte på 16MHz för någon anledning bara 8MHz
#define F_CPU 16000000UL  // Klockfrekvens på chip
#include <util/delay.h>
#include <stdbool.h>
#include <stdio.h>
#include <limits.h>
#include <avr/io.h>
#include <avr/interrupt.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include "pid.h"
#include "coms_steer.h"



#define PWM_START_HASTIGHET 0 // 0-255
#define PWM_MOTOR PD7          
#define BROMS PD6

//
#define PWM_START_STYR 375 //250 vänster 375 rakt 500 höger
#define PWM_STYR PD5     

volatile uint8_t buffer_index = 0;
uint8_t recieve_buffer[BUFFER_SIZE] = {0};
uint8_t send_buffer[BUFFER_SIZE] = {0};
	
volatile uint8_t status = 0;
volatile uint8_t auto_driving = 0;
volatile direction control = S;
//volatile uint8_t control = 0;
volatile float error = 0;

int counter_L=0;
int counter_R =0;

#define PWM_STYR PD5   

//pid konstanter
#define KP 10
#define KI 0.00
#define KD 0.1
#define integral_min -50
#define integral_max 50

#define styrvinkel 25


void init_pwm_motor() {
    // Sätter PD7, PD6 som output
    DDRD |= (1 << PWM_MOTOR);
	DDRD |= (1 << BROMS);
    
    // Sätter timer2 till fast PWM
    TCCR2A |= (1 << COM2A1) | (1 << WGM20) | (1 << WGM21); // Pulsar under hög
    TCCR2B |= (1 << CS22); //Prescale 64

    // Starthastighet
    OCR2A = PWM_START_HASTIGHET;
}

void init_pwm_styrservo() {
    // PD6 som output för styrservo
    DDRD |= (1 << PWM_STYR);
    
    // Timer 1 fast PWM
	TCCR1A |= (1 << COM1A1)| (1 << WGM11);
    TCCR1B |= (1 << WGM13) | (1 << WGM12)| (1 << CS11) | (1 << CS10); // Fast PWM, non-inverted mode prescale 64
	
	ICR1 = 4999; // Toppvärde för att få 50Hz
	
	OCR1A = PWM_START_STYR;
}

void set_motor_speed(uint8_t speed) {
	// Sätt duty cycle för motor (0-255)
	if (speed < 0) speed = 0;
	if (speed > 255) speed = 255;
	OCR2A = speed;
}

void apply_brake(){
	OCR2A = 0;
	PORTD |= (1 << BROMS); // Gissning att broms ska få effekt, vet ej vad den ska göra
}

void release_brake() {
	PORTD &= ~(1 << BROMS); // Sätter broms låg, inverterad and
}

void set_servo_position(float pulse_ms) {
	// Konvertera pulsbredden i ms till motsvarande OCR1A värde
	
	if (pulse_ms < 1.0) {
		pulse_ms = 1.0;
	}
	else if (pulse_ms > 2.0){
		 pulse_ms = 2.0;
	}

	float new_styr = ((pulse_ms / 20.0) * (ICR1 + 1));
//	printf("new_styr: %.2f\n", new_styr);
	OCR1A = (uint16_t)new_styr;
}

void manual_turn_left(){
	set_servo_position(1.3);
	set_motor_speed(100);
}

void manual_turn_right(){
	set_servo_position(1.78);
	set_motor_speed(100);
}

void manual_drive_forward(){
	set_servo_position(1.55);
	set_motor_speed(100);
}

void manual_stand_still(){
	set_servo_position(1.55);
	set_motor_speed(0);
}

// PID controller, tar in KP, KI, KD, Integral_min och Integral_max
// PIDController steering_pid;
// PID_init(&steering_pid, KP, KI, KD, integral_min, integral_max);

float input_error = 0; // Input från kommunikationsmodul

// Också
float convert_to_pulse(float input, float dir){
	
//	printf("%.2f\n",input);
	float input_max = (KP * styrvinkel) + (KI * integral_max) + (KD * styrvinkel * 2); // Kanske ta bort *2  ( 250 + 2.5 + 5) = 257.5
	float input_min = -input_max;
	
	float output_min = 1;
	float output_max = 2;
	
	float pulse =dir + output_min + (((input - input_min)*(output_max-output_min))/(input_max-input_min));  // 0.05 + 1+  (theta - 257.5)*(1)/(257.5+257.5)
	float testpulse = pulse;
	//printf(" %.2f\n",testpulse);
	return pulse;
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


// Interrupt med brake


int main(void) {

	 
	USART_init();

    hp_clear_buffer(recieve_buffer, BUFFER_SIZE);
    hp_clear_buffer(send_buffer, BUFFER_SIZE);
	init_pwm_motor();
	init_pwm_styrservo();
	

	PIDController steering_pid;
	PID_init(&steering_pid, KP, KI, KD, integral_min, integral_max);
	

	sei();
	//perform_handshake(recieve_buffer);
	while (1) {
		while (!auto_driving) {
			// Ta in data
			cli();
			if (status == 1) {
				parser(recieve_buffer, &auto_driving, &error, &control);
				status = 0;
				//uint8_t local_send_buffer[25];
				//snprintf(local_send_buffer, 25, "st:dr=%hhu;th=%.2f;co=%hhu;\n", auto_driving, error, control);
				//hp_send_string(local_send_buffer);
			}
			sei();
			// S, F, B, FV, FH
			if(control == S){
				release_brake();
				manual_stand_still();
			}
			else if(control == F){
				release_brake();
				manual_drive_forward();
			}
			else if(control == B){
				apply_brake();
			}
			else if(control == FV){
				release_brake();
				manual_turn_left();
			}
			else if(control == FH){
				release_brake();
				manual_turn_right();
			}
		}
		
		while(auto_driving){
			// Ta in data
			cli();
			if (status == 1) {
				parser(recieve_buffer, &auto_driving, &error, &control);
				status = 0;
				//uint8_t local_send_buffer[25];
				//snprintf(local_send_buffer, 25, "st:dr=%hhu;th=%.2f;co=%hhu;\n", auto_driving, error, control);
				//hp_send_string(local_send_buffer);
			}
			sei();
			if(control == S){
				cli();
				release_brake();
				manual_stand_still();
				sei();
			}
			else if(control == F){
				counter_R =0;
				release_brake();
			
				set_motor_speed(100);

				float pid_error = PID_compute(&steering_pid, error);
				float pulse = convert_to_pulse(pid_error, 0.05);
				set_servo_position(pulse);
			}
			else if(control == B){
				apply_brake();
			}
			else if(control == FV){
				release_brake();
			
				set_motor_speed(110);


				float pid_error = PID_compute(&steering_pid, error);
				float pulse = convert_to_pulse(pid_error,-0.23);
				set_servo_position(pulse);

				// float pid_error = PID_compute(&steering_pid, error);
				// float pulse = convert_to_pulse(pid_error);
				// set_servo_position(pulse);
				

				// while (counter_L!=500){
				// 	counter_L += 1;

					// float pid_error = PID_compute(&steering_pid, error);
					// float pulse = convert_to_pulse(pid_error);
					// set_servo_position(pulse);
				// }
				// release_brake();
				// manual_turn_left();

			
			}
			else if(control == FH){
				release_brake();
				manual_turn_right();
				// counter_R +=1;
				// if (counter_R <35000){
				// 	release_brake();
				// 	manual_turn_right();
				// }else{
				// 	float pid_error = PID_compute(&steering_pid, error);
				// 	float pulse = convert_to_pulse(pid_error,0.05);
				// 	set_servo_position(pulse);
				// }
		
				

			


				// while (counter_R!=500){
				// 	counter_R += 1;
				// 	float pid_error = PID_compute(&steering_pid, error);
				// 	float pulse = convert_to_pulse(pid_error);
				// 	set_servo_position(pulse);
				// }
				// counter_R =0;

				
				// release_brake();
				// manual_turn_right();
			}	
		}
	}
}


ISR(USART0_RX_vect) {
	uint8_t byte = UDR0;
	if (buffer_index == BUFFER_SIZE - 1) buffer_index = 0;
	recieve_buffer[(buffer_index++)] = byte;
	if ((char)byte == '\0' || (char)byte == '\n') {
		for (int i = 0; i < BUFFER_SIZE; i++) send_buffer[i] = recieve_buffer[i];
		buffer_index = 0;
		status = 1;
	}
}


/*
 Skicka data 
			snprintf(send_buffer, BUFFER_SIZE, "st:an=%f;ac=%f\n", angle, acceleration);
			hp_send_string(send_buffer);
*/

	/*for (int i = 0; i < arrlength; i++) {
				
				float error = vinklar[i];
				//printf("Vinkelfel: %.2f\n", error);
				float pid_error = PID_compute(&steering_pid, error);
				float convert = convert_to_pulse(pid_error);
				set_servo_position(convert);
			}*/
