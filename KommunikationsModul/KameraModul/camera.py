#from picamera2 import Picamera2, Preview
from time import sleep
#from libcamera import Transform
import cv2
#from picamera2.encoders import H264Encoder
import time

import os


# camera = Picamera2()
# camera.start_preview(Preview.QTGL, transform = Transform(hflip=True, vflip = True))
# camera.start()
# sleep(10) 
# camera.close()

# def take_pic():
#     "TAKE PICTURE"
    
#     picam2 = Picamera2()
#     picam2.preview_configuration.main.size = (700, 700)


#     # Sets the resolution of the sensor output to the maximum
#     # picam2.preview_configuration.sensor.output_size = (640, 480)
    

#     # Configure the camera for preview
#     picam2.configure("preview")
#     # Start the camera with the preview
#     picam2.start(show_preview=False)

#     # Pause for 2 seconds to allow the camera to stabilize
#     sleep(0.001)
        
    
#     # Capture the image and save it as 'max.jpg'
#     picam2.capture_file("pictures_of_road/pic_8.jpg")

#     # Close the camera
#     picam2.close()


# #take_pic()

# "Take video"
# def take_vid():
   
#     picam2 = Picamera2()
#     video_config = picam2.create_video_configuration()
#     picam2.configure(video_config)

#     encoder = H264Encoder(10000000)

#     picam2.start_recording(encoder, 'full_line_v.h264')
#     time.sleep(100)
#     picam2.stop_recording()
    
    
def video_toframes():
    video_path = 'full_line_v.h264'  # Ange den faktiska sökvägen till din video
    output_folder = 'frames_full_line'  # Mappen där du vill spara frames

    # Skapa output-mappen om den inte finns
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Läs in videon
    vidcap = cv2.VideoCapture(video_path)
    success, image = vidcap.read()
    count = 0

    while success:
        # Spara varje frame som en bild
        frame_filename = os.path.join(output_folder, f"frame_{count:04d}.jpg")
        cv2.imwrite(frame_filename, image)
        
        success, image = vidcap.read()
        count += 1

    vidcap.release()
    print(f"{count} frames sparades i '{output_folder}'")

if __name__ == "__main__":
    video_toframes()