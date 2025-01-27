/*
 * IncFile1.h
 *
 * Created: 2024-11-12 13:07:35
 *  Author: felos046
 */ 


#ifndef pid_H_
#define pid_H_

typedef struct{
	float KP;	//proportionell 
	float KI;	//integral
	float KD;	//derivata
	float prev_error;
	float integral;
	float integral_min;
	float integral_max;
	}PIDController;

void PID_init(PIDController *pid, float KP, float KI, float KD, float integral_min, float integral_max);

float PID_compute(PIDController *pid, float error);




#endif /* pid_H_*/