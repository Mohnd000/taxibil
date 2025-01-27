import time

class PIDController:
    def __init__(self, KP, KI, KD, integral_min, integral_max):
        self.KP = KP
        self.KI = KI
        self.KD = KD
        self.prev_error = 10  # Initial error
        self.integral = 0.0
        self.integral_min = integral_min
        self.integral_max = integral_max

    def compute(self, error):
        # Proportional term
        proportional = self.KP * error

        # Integral term
        self.integral += error
        self.integral = max(min(self.integral, self.integral_max), self.integral_min)
        integral = self.KI * self.integral

        # Derivative term
        derivative = self.KD * (error - self.prev_error)

        # PID output
        output = proportional + integral + derivative
        self.prev_error = error

        return output


class RC_Car:
    def __init__(self):
        # Constants
        self.ICR1 = 4999
        self.PWM_START_STYR = 375
        self.PWM_START_HASTIGHET = 0
        self.motor_speed = self.PWM_START_HASTIGHET
        self.servo_position = self.PWM_START_STYR

        # PID Controller
        self.steering_pid = PIDController(KP=1, KI=0.1, KD=0.05, integral_min=-50, integral_max=50)

    def set_motor_speed(self, speed):
        # Clamp speed between 0 and 255
        self.motor_speed = max(0, min(255, speed))
        print(f"Motor speed set to: {self.motor_speed}")

    def set_servo_position(self, pulse_ms):
        # Clamp pulse width between 1.0 and 2.0 ms
        pulse_ms = max(1.0, min(2.0, pulse_ms))
        new_styr = (pulse_ms / 20.0) * (self.ICR1 + 1)
        self.servo_position = int(new_styr)
        print(f"Servo position set to: {self.servo_position} (Pulse: {pulse_ms:.2f} ms)")

    def convert_pid_output(self, input_value):
        input_max = self.steering_pid.KP * 50 + self.steering_pid.KI * 50 + self.steering_pid.KD * 50 * 2
        input_min = -input_max
        output_min = 1.0
        output_max = 2.0
        pulse = output_min + ((input_value - input_min) * (output_max - output_min) / (input_max - input_min))
        return max(output_min, min(output_max, pulse))

    def apply_brake(self):
        self.motor_speed = 0
        print("Brake applied!")

    def release_brake(self):
        print("Brake released!")

    def simulate_drive(self, errors):
        for error in errors:
            print(f"\nCurrent steering error: {error}")
            pid_output = self.steering_pid.compute(error)
            pulse = self.convert_pid_output(pid_output)
            self.set_servo_position(pulse)
            time.sleep(0.1)  # Simulate delay for movement


# Simulation parameters
vinklar = [10, 10, 10, 10.5, 9, 9, 9, 9, 9, 9, 8, 8, 8, 8, 7, 7, 7, 7, 6, 6, 6, 5, 5, 5, 4, 4, 3, -3, -5, -6, -10]

# Create RC car instance
rc_car = RC_Car()

# Simulate driving
rc_car.simulate_drive(vinklar)
