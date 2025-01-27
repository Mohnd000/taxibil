from picamera2 import Picamera2, Preview
import cv2
import threading
import time
from .frame_processing import *
import math
"Video Capture class that capture video and process it at the same time"
class VideoCaptureSync:
    def __init__(self):
        self.picam2 = Picamera2()
        self.picam2.configure(self.picam2.create_video_configuration()) #configure
       # self.picam2.set_controls({"Contrast": 1.0,"Brightness": 0.0,"Saturation": 0.0})
        self.frame = None
        self.stop_event = None
        self.cap = None
        self.counter = 0
        self.theta = 0
        self.theta_left = 0
        self.theta_right = 0
        self.status = None
        self.image_path = "/home/taxi13/Desktop/taxibil/KommunikationsModul/video_image/img_test.jpg"

        self.old_average_point = None
        self.image = None
        self.y_of_mid_point = 0
        self.car_pos = 0
        self.left_line_x= 0
        self.right_line_x= 0
        self.average_mittPunkt= 0
        self.width= 0
        self.adjustment= 0
        self.filtered_contours =[]
        self.dir = None


    def capture(self):
        self.picam2.start()
       
    def update(self):       
        self.frame = self.picam2.capture_array()
        self.analyse()

    def analyse(self):  
        img = self.frame
      
        if self.dir == "RIGHT_" or self.dir == "RIGHT" or self.dir == "LEFT_" or self.dir == "LEFT":
            ###try shifting the image even lower if it doesn't give good soltion 
            width = img.shape[1]
            height = img.shape[0]
            start_y = height // 2 
            end_y = 3*height // 4
            im = img[start_y:end_y,:]
            y_of_mid_point=(end_y-start_y)//2

        else:
            width = img.shape[1]
            height = img.shape[0]
            start_y = height //4
            end_y = height // 2
            im = img[start_y:end_y,:]
            y_of_mid_point=(end_y-start_y)//2

        self.y_of_mid_point,self.car_pos, self.left_line_x,self.right_line_x,self.average_mittPunkt,self.width,self.adjustment,self.image,self.filtered_contours = process(im, self.dir, y_of_mid_point , end_y)
        av = self.average_mittPunkt
        old = self.old_average_point

        if(av == -1):
            av = self.old_average_point

        else:
            self.old_average_point = av

        self.theta_left,self.theta_right = new_process(self.y_of_mid_point,self.car_pos, self.left_line_x,self.right_line_x,av,self.width,self.adjustment,self.image,self.filtered_contours)
        new_resolution = (640, 360)
        resized_image = cv2.resize(img, new_resolution)

        cv2.imwrite(self.image_path, resized_image)
        
    def get(self):
        if (self.dir == "RIGHT_" or self.dir == "RIGHT" ): # Try adding left and left_, if it has problem 
            self.theta = 2*((self.theta_right - self.theta_left) / 2)
        else:
             self.theta = 1.5*((self.theta_right - self.theta_left) / 2)
        if (self.status == "LINE"):
            self.status = 1
        else:
            self.status = 0

        return self.status, self.theta 
