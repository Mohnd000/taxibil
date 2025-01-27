import cv2
import numpy
import array
import math
import time


last_adjustment = 150

last_average = 490
distance_of_mid = 490
line_corrector = 25



def calc_mid_point(contours,y_of_mid_point,width, direction):
    global last_adjustment
    global last_average
    global distance_of_mid
    global line_corrector

    filtered_contours = []
    adjustment =1
    average_mittPunkt=1
    h = 0
    index = 0
    car_pos_add = 0
    
    for contour in contours:
        if (len(contours) > 1):
            if len(contour)>10:
                filtered_contours.append(contour)
        elif(len(contours) == 1):
            filtered_contours.append(contour)
            
    if(len(filtered_contours)==1 or ((direction == "LEFT" or direction == "RIGHT"  or direction == "LEFT_" or direction == "RIGHT_" ) and len(filtered_contours)!=0 ) ):
        con_right = filtered_contours[0]
        x, y, w, h = cv2.boundingRect(con_right) 
        if(len(filtered_contours)==2):
            con_left = filtered_contours[1]
            x_1, y_1, w_1, h_1 = cv2.boundingRect(con_left) 
            if(w_1/h_1 > w/h ):
                index = 1

        line_pos = sum(point[0][0] for point in filtered_contours[index]) // len(filtered_contours[index])
        
        if(line_pos < (width//2)+line_corrector):# line left
            adjustment = min(filtered_contours[index], key=lambda item: item[0][0])[0][0] 
            
            average_mittPunkt = adjustment + distance_of_mid # (width - 300 )/2
            #filtered_contours.pop()
        elif(line_pos > (width//2)-line_corrector): # line right
            adjustment = line_pos - 980
            average_mittPunkt = line_pos - distance_of_mid
            if(adjustment < 0):
                car_pos_add = adjustment * (-1)
                adjustment = 0
                average_mittPunkt += car_pos_add
            #filtered_contours.pop(0)

        else:




            left_line_x=  last_adjustment
            right_line_x= last_average + 490

            return filtered_contours, last_average  ,left_line_x,right_line_x,last_adjustment , car_pos_add
        

        if(direction == "RIGHT" or direction == "RIGHT_"):

            x_coords = []
            # x_coords = filtered_contours[0][:,:,0].flatten()

           
            x_coords = filtered_contours[0][:,:,0].flatten()
            print("x_coords: ",min(x_coords))
            if(len(filtered_contours)>1):
               x_coords_1 = filtered_contours[1][:,:,0].flatten()
               print("x_coords_1############: ",min(x_coords_1))


            

            #cor = min(min(x_coords_1),min(x_coords))
            if (min(x_coords) < ((width*3)//4)):

            
                left_line_x =  last_adjustment
                l_av = last_average 
                right_line_x= l_av + distance_of_mid
                return filtered_contours, l_av  ,left_line_x,right_line_x,last_adjustment , car_pos_add



           
            line_pos = max(x_coords)#sum(point[0][0] for point in con_right) // len(con_right)
            adjustment = line_pos - 980
            average_mittPunkt = line_pos - distance_of_mid 
            if(adjustment < 0):
                car_pos_add = adjustment * (-1)
                adjustment = 0
                average_mittPunkt += car_pos_add 

            

        elif(direction == "LEFT" or  direction == "LEFT_"):

            x_coords = []
            # x_coords = filtered_contours[0][:,:,0].flatten()

            if (len(filtered_contours)==1):
                x_coords = filtered_contours[0][:,:,0].flatten()
            elif(len(filtered_contours)>1):
                x_coords = filtered_contours[1][:,:,0].flatten()
            
            if (x_coords != []):
                if(max(x_coords) > (width//4)):
                    left_line_x =  last_adjustment
                    l_av = last_average 
                    right_line_x= l_av + distance_of_mid
                    return filtered_contours, l_av  ,left_line_x,right_line_x,last_adjustment , car_pos_add


            con = filtered_contours[0]
            if(len(filtered_contours)>1):
                con = filtered_contours[1]  #THIS WAS con_left instead of filtered_contours[1] 
                                            #(con_left was creating a problem, cannot access con_left here!!!!)

            adjustment = min(con, key=lambda item: item[0][0])[0][0] 
            average_mittPunkt = adjustment + distance_of_mid
        

        last_average = average_mittPunkt
        last_adjustment = adjustment
    elif (len(filtered_contours)>1 and direction != "LEFT" and direction != "RIGHT"  and direction != "LEFT_" and direction != "RIGHT_" ): 
        sum_x_0 = sum(point[0][0] for point in filtered_contours[0]) // len(filtered_contours[0])
        sum_x_1 = sum(point[0][0] for point in filtered_contours[1]) // len(filtered_contours[1])
        adjustment = min(sum_x_0,sum_x_1)
        average_mittPunkt = adjustment+abs(sum_x_0 - sum_x_1) // 2
      #######x_coords = con_right[:,:,0].flatten()
    else:
       # if(direction == "LEFT" or direction == "RIGHT"):

        left_line_x =  last_adjustment
        l_av = last_average 
        right_line_x= l_av + distance_of_mid
        return filtered_contours, l_av  ,left_line_x,right_line_x,last_adjustment , car_pos_add

       # left_line_x =  150
       # l_av = 490 
       # right_line_x= l_av + distance_of_mid
       # return filtered_contours, l_av  ,left_line_x,right_line_x,150 , car_pos_add

    
    left_line_x=  adjustment
    right_line_x= average_mittPunkt + distance_of_mid
    return filtered_contours, average_mittPunkt  ,left_line_x,right_line_x,adjustment , car_pos_add

def get_angle(y_of_mid_point ,car_pos, left_line_x,right_line_x ,average_mittPunkt,width,adjustment):
    dx_right = abs(right_line_x - car_pos[0])
    dy_right = abs(y_of_mid_point - car_pos[1])
    dx_left = abs(left_line_x - car_pos[0])
    dy_left = abs(y_of_mid_point - car_pos[1])
    
    # Beräkna vinklar i radianer och konvertera till grader
    theta_right = math.degrees(math.atan2(dy_right, dx_right))
    theta_left = math.degrees(math.atan2(dy_left, dx_left))
    return theta_left, theta_right
    
   
def process(image, dir_, y_of_mid_point, end_y): #THIS WAS image1 instead of image!!!!
    width = image.shape[1] #THIS WAS image1 instead of image!!!!
 
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) #THIS WAS image1 instead of image!!!!
    _,binary = cv2.threshold(gray, 125, 255, cv2.THRESH_BINARY_INV)      
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    filtered_contours, average_mittPunkt ,left_line_x,right_line_x ,adjustment , car_pos_add = calc_mid_point(contours, y_of_mid_point,width, dir_)
    car_pos = [(width//2) + car_pos_add,end_y]#######height]
    return y_of_mid_point,car_pos, left_line_x,right_line_x,average_mittPunkt,width,adjustment,image,filtered_contours

def new_process(y_of_mid_point,car_pos, left_line_x,right_line_x,average_mittPunkt,width,adjustment,image,filtered_contours):
    theta_left , theta_right = get_angle(y_of_mid_point,car_pos, left_line_x,right_line_x,average_mittPunkt,width,adjustment)
    cv2.circle(image, tuple([average_mittPunkt,y_of_mid_point]), 2, (255, 0, 0), 2)
    cv2.drawContours(image, filtered_contours, -1, (0, 255, 0), 2)
    return theta_left , theta_right



       
       
       
       
       
       
       


   # if(average_mittPunkt < (width//2)-line_corrector): #turn left
       
       
       
   #     dx_right = abs(width - adjustment - car_pos[0])
   #     dy_right = abs(y_of_mid_point - car_pos[1])
   #     dx_left = abs( 150 - car_pos[0])
   #     dy_left = abs(y_of_mid_point - car_pos[1])
   #     theta_right = math.degrees(math.atan2(dy_right, dx_right))
   #     theta_left = math.degrees(math.atan2(dy_left, dx_left))
   #     return theta_left, theta_right
       
   # elif(average_mittPunkt > (width//2)+line_corrector): # turn right
   #     dx_right = abs(width - car_pos[0]-150)
   #     dy_right = abs(y_of_mid_point - car_pos[1])
   #     dx_left = abs(adjustment - car_pos[0])
   #     dy_left = abs(y_of_mid_point - car_pos[1])
   #     theta_right = math.degrees(math.atan2(dy_right, dx_right))
   #     theta_left = math.degrees(math.atan2(dy_left, dx_left))
   #     return theta_left, theta_right
   # else:
   #     dx_right = abs(right_line_x - car_pos[0])
   #     dy_right = abs(y_of_mid_point - car_pos[1])
   #     dx_left = abs(left_line_x - car_pos[0])
   #     dy_left = abs(y_of_mid_point - car_pos[1])
   
   #  else:
   #      dx_right = abs(right_line_x - car_pos[0])
   #      dy_right = abs(y_of_mid_point - car_pos[1])
   #      dx_left = abs(left_line_x - car_pos[0])
   #      dy_left = abs(y_of_mid_point - car_pos[1])
  
   # # Beräkna vinklar i radianer och konvertera till grader
   # theta_right = math.degrees(math.atan2(dy_right, dx_right))
   # theta_left = math.degrees(math.atan2(dy_left, dx_left))
   # return theta_left , theta_right
   
   
   
   
   
   
   
   
   
      
   #cv2.circle(image, tuple([average_mittPunkt,y_of_mid_point]), 2, (255, 0, 0), 2)
   #cv2.drawContours(image, filtered_contours, -1, (0, 255, 0), 2)

   # theta_left , theta_right = get_angle(y_of_mid_point,car_pos, left_line_x,right_line_x,average_mittPunkt,width,status,adjustment)
   # cv2.circle(image, tuple([average_mittPunkt,y_of_mid_point]), 2, (255, 0, 0), 2)
   # cv2.drawContours(image, filtered_contours, -1, (0, 255, 0), 2)
   
   # #cv2.rectangle(image, (-1,-1), (width-1, start_y-1), (0, 0, 255), 2)
   # cv2.imwrite("Contours.jpg", image)
   # cv2.circle(image, tuple([average_mittPunkt,y_of_mid_point]), 2, (255, 0, 0), 2)
   # cv2.drawContours(image, filtered_contours, -1, (0, 255, 0), 2)
   # cv2.imshow("Contours.jpg", image)
   # while True:
   #     if(cv2.waitKey(1) == ord('q')):
   #         break
   # cv2.destroyAllWindows()
   
   
   
   
   
   #image1 = cv2.imread("frames_output/frame_{:04d}.jpg".format(i))
   #image1 = cv2.imread("frames_output/frame_0685.jpg")
   #image1 = cv2.imread("frames_full_line/frame_0961.jpg")
   #image1 = cv2.imread("frames_full_line/frame_{:04d}.jpg".format(i))
  # image1 = cv2.imread("frames_/frame_1443.jpg") #0979





     # height = image1.shape[0]
    # start_y = height //4
    # end_y = height // 2
    # image = image1[start_y:end_y,:]
    # y_of_mid_point=(end_y-start_y)//2