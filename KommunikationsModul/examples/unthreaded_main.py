import serial
import sys
sys.path.append("/home/taxi13/Desktop/taxibil/KommunikationsModul/")
import colors as color
import Packet
import time
import os
import threading

# Instructions how to run:
# 1. upload program first to avr
# 2. then start this
# this is because the avr sends a message to initiate
# a handshake before anything can happen
def main():
    buffer = bytearray()
    buffer_text = bytearray(b'!The Sky Remains The Same As Ever.')    
    os.system('clear')
    serial_port = None
    while True:
        try:
            # try to connect to USB0 
            serial_port = serial.Serial(
                Packet.sensor_port, 
                Packet.BAUD,
                bytesize=serial.EIGHTBITS, 
                parity=serial.PARITY_NONE, 
                stopbits=serial.STOPBITS_TWO,
                timeout=1,
            )
            print(f"{color.GREEN} Found {Packet.sensor_port} {color.RESET}")
            break
        except:
            print(f"{color.RED} No USB connection found on {Packet.sensor_port}...{color.RESET}")
            print(f"{color.YELLOW} Retrying...{color.RESET}")
            time.sleep(2)
            os.system('clear')

    Packet.perform_handshake(serial_port, "MONO\0")

    to_encode = ";rpi;speed:15;pid:12;test:5;\0"
    while True:
        Packet.send_string(serial_port, to_encode)
        to_recieve = Packet.recieve_string(serial_port)

if __name__ == "__main__":
    main()