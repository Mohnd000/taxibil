import sys
import os

def disable_echo():
    if sys.platform.startswith('linux') or sys.platform == 'darwin':
        os.system('stty -echo')

def restore_echo():
    if sys.platform.startswith('linux') or sys.platform == 'darwin':
        os.system('stty echo')

def encode_image(path):
    with open(path, "rb") as img_file:
        return img_file.read()
