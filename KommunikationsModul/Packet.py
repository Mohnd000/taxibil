import time
import re
import serial
import colors as color
import threading

#======================================
#|Shared variables between threads,   |
#|always make sure to possible race-  |
#|conditions and deadlocks            |
#======================================
# From sensor module
#mn_speed = 0
#mn_distance = 0
#se:sp=%f;di=%f;\0

# From steer module
#mn_swing_angle = 0
#mn_acceleration = 0
#st:an=%f;ac=%f;\0

# To steer module
#mn_drive = 0
#mn_theta = 0
#mn_control = 0
#dr=%u;th=%f;co=%u;\0

class Coms:
    
    sensor_port = "/dev/ttyUSB0"  # Port for the sensor module
    steer_port = "/dev/ttyUSB1"   # Port for the steering module

    def __init__(self, HANDSHAKE=0, BAUD=76800):
        # From sensor module
        self.speed = 0
        self.distance = 0
        #se:sp=%f;di=%f;\0
        
        # From steer module
        self.swing_angle = 0
        self.acceleration = 0
        #st:an=%f;ac=%f;\0
        
        # To steer module
        self.drive = 0
        self.theta = 0
        self.control = 0
        #dr=%u;th=%f;co=%u;\0

        '''
        HANDSHAKE = 0: turn off handshakes
        HANDSHAKE = 1: turn on handshakes
        '''
        self.HANDSHAKE = HANDSHAKE 
        
        #===========
        #MAKE SURE THESE ARE MATCHING ON BOTH THE RPI AND AVR
        #BAUD = 9600
        self.BAUD = BAUD 
        #============

        self.mutex_lock = threading.Lock()
        self.status = 0

    
    '''
    NOTE: this should be written in a more agnostic way, where it should not matter
    what order the usb ports need to be plugged in, can be done by the handshake
    protocol, where the messages recieved after performing the handshake is an
    identifier to what module it is, thus not needing to plug one after the other...
    Too tiresome don't need lowkey tho.
    '''
    def perform_handshake(serial_port, code):
        print(f"{color.GREEN}[INFO] Initiating handshake{color.RESET}")
        while True:
            recieved = serial_port.read_until(b'\0').decode("utf-8")[0:-1] #without \n character
            print(f"[MESSAGE] {recieved}")
            if recieved == "ZION":
                print(f"{color.GREEN}[INFO] recieved keyword{color.RESET}")
                while True:
                    serial_port.write(code.encode())
                    code_word = serial_port.read_until(b'\0').decode('utf-8')[0:-1]
                    print(f"[MESSAGE FROM AVR] {code_word}")
                    if code_word == code[0:-1]:
                        print(f"{color.GREEN}[INFO] Initiated handshake{color.RESET}")
                        return
                
    def send_string(self, serial_port, string):
        try:
            #print(string.encode())
            serial_port.write(string.encode())
        except Exception as e:
            print(f"{color.RED}[INFO] Failed to send packet{color.RESET}", e)
    
    def recieve_string(self, serial_port):
        try:
            recieved = serial_port.read_until(b'\0').decode('utf-8').replace('\0', '').replace('\n', '')
            #print(f"[MESSAGE FROM AVR] {recieved}")
            return recieved
        except Exception as e:
            print(f"{color.RED}[INFO] Error trying to get recieve packet{color.RESET}", e)
    
    def parse_string(self, string):
        try: 
            id = string[0:2]
            if (id == "se"): #sensor module
                to_parse = string[3:]
                parts = to_parse.split(";")
                variables = {}
                for pair in parts:
                    if not pair:
                        continue
                    key, value = pair.split('=')
                    variables[key] = float(value)
                #print(variables["sp"])
                #print(variables["di"])
                speed = variables["sp"]
                distance = variables["di"]
                return speed, distance 
    
            elif (id == "st"): #steer module
                to_parse = string[3:]
                parts = to_parse.split(";")
                variables = {}
                for pair in parts:
                    if not pair:
                        continue
                    key, value = pair.split('=')
                    variables[key] = float(value)
                #print(variables["an"])
                #print(variables["ac"])
                angle = variables["an"]
                acceleration = variables["ac"]
                return angle, acceleration
            else:
                return self.speed, self.distance
        except:
            return -1, -1  

    def steer(self):
        serial_port = None
        while True:
            try:
                # try to connect to USB1 
                serial_port = serial.Serial(
                    self.steer_port, 
                    self.BAUD,
                    bytesize=serial.EIGHTBITS, 
                    parity=serial.PARITY_NONE, 
                    stopbits=serial.STOPBITS_TWO,
                    timeout=0.1,
                )
                print(f"{color.GREEN} Found {self.steer_port} {color.RESET}")
                break
            except:
                print(f"{color.RED} No USB connection found on {self.steer_port}...{color.RESET}")
                print(f"{color.YELLOW} Retrying...{color.RESET}")
                time.sleep(1)
        if (self.HANDSHAKE == 1):
            self.perform_handshake(serial_port, "MONO\0")
    
        while True:
            with self.mutex_lock:
                to_encode = f"dr={self.drive};th={round(-1*self.theta, 4)};co={self.control};\0"

            self.send_string(serial_port, to_encode)
            #self.recieve_string(serial_port)

    
    def sensor(self):
        serial_port = None
        while True:
            try:
                # try to connect to USB0 
                serial_port = serial.Serial(
                    self.sensor_port, 
                    self.BAUD,
                    bytesize=serial.EIGHTBITS, 
                    parity=serial.PARITY_NONE, 
                    stopbits=serial.STOPBITS_TWO,
                    timeout=0.1,
                )
                print(f"{color.GREEN} Found {self.sensor_port} {color.RESET}")
                break
            except:
                print(f"{color.RED} No USB connection found on {sensor_port}...{color.RESET}")
                print(f"{color.YELLOW} Retrying...{color.RESET}")
                time.sleep(1)
        
        if (self.HANDSHAKE == 1):
            self.perform_handshake(serial_port, "MONO\0")
    
        while True:
            to_recieve = self.recieve_string(serial_port)
            local_speed, local_distance = self.parse_string(to_recieve)
            with self.mutex_lock:
                if (local_speed != -1 and local_distance != -1):
                    self.speed = local_speed
                    self.distance = local_distance
