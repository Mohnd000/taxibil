/*
 * CFile2.c
 *
 * Created: 2024-11-11 14:03:37
 *  Author: felos046
 */ 
#include "pid.h"

void PID_init(PIDController *pid, float KP, float KI, float KD,float integral_min,float integral_max){
	pid->KP = KP;
	pid->KI = KI;
	pid->KD = KD;
	pid->prev_error = 0; // ndrat fr n 0
	pid->integral = 0.0;
	pid->integral_min;
	pid->integral_max;
}
float PID_compute(PIDController *pid, float error){ //kameramodul g r om vinklen h ger vinkel v nster till ett fel och skickar till oss. annars float v nster/h ger och g ra sj lva
	
	// Proportionella delen, behandlar nutida fel rakt av.
	float proportional = pid->KP * error;
	
	// Integral delen, summera gamla fel f r att ber kna kvalificerade gissningar p  framtida. best mda max/min tak f r att slippa windup.
	pid->integral += error;
	if (pid->integral > pid->integral_max){
		pid->integral = pid->integral_max;
	}
	else if(pid->integral < pid->integral_min){
		pid->integral = pid->integral_min;
	}
	float integral = pid->KI * pid->integral;
	
	// Derivata delen, blir som en "tangent" mellan nuvarande och f rra felet. Anv nds f r att korrigera egna styrningen fr n f reg ende fel.
	float derivative = pid->KD * (error - pid->prev_error);
	
	float output = proportional + integral + derivative;
	
	pid->prev_error = error;
	
	return output;
	
	
}
