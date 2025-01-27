/*
 * CFile1.c
 *
 * Created: 2024-11-09 14:20:48
 *  Author: felos046
 */ 
#include <avr/io.h>

#define PWM_START_STYR 128       // Servo PWM start position (0-255)
#define PWM_STYR PD6             // Servo PWM output pin (OC0A)

void init_pwm_styrservo() {
    // Set PD6 (OC0A) as output for Steering Servo PWM
    DDRD |= (1 << PWM_STYR);
    
    // Configure Timer0 for Fast PWM mode
    TCCR0A |= (1 << COM0A1) | (1 << WGM00) | (1 << WGM01); // Fast PWM, non-inverted mode
    TCCR0B |= (1 << CS01) | (1 << CS00);  // Prescaler of 64 (to lower frequency)

    // Set starting duty cycle for steering
    OCR0A = PWM_START_STYR;
}

int main(void) {
    init_pwm_styrservo();
    
    while (1) {
        // You can adjust OCR0A to control the steering dynamically
        // This example keeps it constant at PWM_START_STYR (128)
        OCR0A = PWM_START_STYR;  
        
        // To add some dynamic change, you can vary OCR0A over time
        // Example: adjust OCR0A value between 64 to 192 to simulate steering left and right
        for (uint8_t pos = 64; pos <= 192; pos++) {
            OCR0A = pos;
            _delay_ms(50);  // Small delay to observe the change
        }
    }
}
