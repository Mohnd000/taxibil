import serial
from camera import VideoCaptureSync as VCS
import colors as color
import Packet
import helper
import time
import threading
import websockets
import asyncio
import json
import graph 

'''
DEBUG = 1: runs car traveled distance test.
DEBUG = 2: runs car path following test.
DEBUG = /∈ {1, 2} : will start the main loop of the program with threads etc. etc.
'''
DEBUG = 4
HANDSHAKE = 0

image_path = "/home/taxi13/Desktop/taxibil/KommunikationsModul/video_image/img_test.jpg"
HOST = "0.0.0.0"
PORT = 9001     
coms_object = Packet.Coms()
current_graph = None
node_stack = []
start_node = None
end_node = None
current_node = None
current_path = None
distance_traveled = 0
mutex_lock = threading.Lock()


def make_graph():
    local_graph = graph.Graph()

    ULL = graph.Node("ULL", 100, 300)
    ULR = graph.Node("ULR", 225, 300)
    URL = graph.Node("URL", 425, 300)
    URR = graph.Node("URR", 550, 300)
    MLU = graph.Node("MLU", 0, 200)
    MLD = graph.Node("MLD", 0, 100)
    MMU = graph.Node("MMU", 325, 200)
    MMD = graph.Node("MMD", 325, 100)
    MRU = graph.Node("MRU", 650, 200)
    MRD = graph.Node("MRD", 650, 100)
    DLL = graph.Node("DLL", 100, 0)
    DLR = graph.Node("DLR", 225, 0)  
    DRL = graph.Node("DRL", 425, 0)  
    DRR = graph.Node("DRR", 550, 0)



    local_graph.add_node(ULL)
    local_graph.add_node(ULR)
    local_graph.add_node(URL)
    local_graph.add_node(URR)
    local_graph.add_node(MLU)
    local_graph.add_node(MLD)
    local_graph.add_node(MMU)
    local_graph.add_node(MMD)
    local_graph.add_node(MRU)
    local_graph.add_node(MRD)
    local_graph.add_node(DLL)
    local_graph.add_node(DLR)
    local_graph.add_node(DRL)
    local_graph.add_node(DRR)


    local_graph.connect_main_nodes("ULL", "MLU")
    local_graph.connect_main_nodes("ULL", "ULR")
    local_graph.connect_main_nodes("ULR", "MMU")
    local_graph.connect_main_nodes("ULR", "URL")
    local_graph.connect_main_nodes("ULR", "ULL")
    local_graph.connect_main_nodes("URL", "MMU")
    local_graph.connect_main_nodes("URL", "URR")
    local_graph.connect_main_nodes("URL", "ULR")
    local_graph.connect_main_nodes("URR", "URL")
    local_graph.connect_main_nodes("URR", "MRU")
    local_graph.connect_main_nodes("DLL", "MLD")
    local_graph.connect_main_nodes("DLL", "DLR")
    local_graph.connect_main_nodes("DLR", "DLL")
    local_graph.connect_main_nodes("DLR", "MMD")
    local_graph.connect_main_nodes("DLR", "DRL")
    local_graph.connect_main_nodes("DRL", "MMD")
    local_graph.connect_main_nodes("DRL", "DRR")
    local_graph.connect_main_nodes("DRL", "DLR")
    local_graph.connect_main_nodes("DRR", "MRD")
    local_graph.connect_main_nodes("DRR", "DRL")
    local_graph.connect_main_nodes("MLU", "ULL")
    local_graph.connect_main_nodes("MLU", "MLD")
    local_graph.connect_main_nodes("MLD", "MLU")
    local_graph.connect_main_nodes("MLD", "DLL")
    local_graph.connect_main_nodes("MRU", "MRD")
    local_graph.connect_main_nodes("MRU", "URR")
    local_graph.connect_main_nodes("MRD", "MRU")
    local_graph.connect_main_nodes("MRD", "DRR")
    local_graph.connect_main_nodes("MMU", "MMD")
    local_graph.connect_main_nodes("MMU", "URL")
    local_graph.connect_main_nodes("MMU", "ULR")
    local_graph.connect_main_nodes("MMD", "DLR")
    local_graph.connect_main_nodes("MMD", "DRL")
    local_graph.connect_main_nodes("MMD", "MMU")

    local_graph.make_sub_nodes()
    return local_graph

async def send_handler(websocket):
    global coms_object
    while True:
        with coms_object.mutex_lock:
            data = {
                "id": "data_packet",
                "speed": coms_object.speed,
                "distance": coms_object.distance,
                "angle": coms_object.swing_angle,
                "acceleration": coms_object.acceleration,
                "drive": coms_object.drive,
                "theta": coms_object.theta,
                "control": coms_object.control,
            }
        await websocket.send(helper.encode_image(image_path))
        await websocket.send(json.dumps(data))
        await asyncio.sleep(0.1)

async def recieve_handler(websocket):
    global coms_object
    async for message in websocket:
        print(f"Received message from client: {message}")
        if (message[0:5] == "JSON>"):
            temp_list = message.split('>')
            temp_list.pop(0)
            temp_list = temp_list[::-1]
            for item in temp_list:
                node_stack.append(item)
        else:
            with coms_object.mutex_lock:
                if message == "manual":
                    coms_object.drive = 0
                elif message == "auto":
                    coms_object.drive = 1 
                elif message == "brake":
                    coms_object.control = 2
                elif message == "forward":
                    coms_object.control = 1
                elif message == "forward_left":
                    coms_object.control = 3
                elif message == "forward_right":
                    coms_object.control = 4
                elif message == "neutral":
                    coms_object.control = 0

async def handler(websocket, path):
    print(f"Connected to {websocket.remote_address}")
    send_task = asyncio.create_task(send_handler(websocket))
    recieve_task = asyncio.create_task(recieve_handler(websocket))
    done, pending = await asyncio.wait(
        [send_task, recieve_task],
        return_when=asyncio.FIRST_COMPLETED,
    )
    for task in pending:
        task.cancel()



def start_websocket_server():
    # Start the WebSocket server
    print(f"Starting WebSocket server on ws://{HOST}:{PORT}")
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    server = websockets.serve(handler, HOST, PORT)
    loop.run_until_complete(server)
    loop.run_forever()

def main():
    global coms_object
    global distance_traveled
    if (DEBUG == 1):
        steer_t = threading.Thread(target=coms_object.steer, daemon=True)
        sensor_t = threading.Thread(target=coms_object.sensor, daemon=True)
        
        steer_t.start()
        sensor_t.start()
        try:
     
            start_time = time.time()
            before = 0
            while True:
                #with coms_object.mutex_lock:
                #    obstacle_distance = coms_object.distance
                #    # Wait until obstacle is removed
                #while obstacle_distance < 80:
                #    print(f"Obstacle detected at distance: {obstacle_distance} cm")
                #    with coms_object.mutex_lock:
                #        obstacle_distance = coms_object.distance
                #        coms_object.control = 2

                # get direction of current node, send the direction
                # calculate distance travelled to check when to take next node.
                
                with coms_object.mutex_lock:
                    coms_object.control = 1 

                with coms_object.mutex_lock:
                    # this could be a problem in that 4 km/h is 111 cm/s, meaning we have already
                    # passed multiple nodes
                    car_speed = (coms_object.speed / 3.6) * 100
                    

                end_time = time.time()
                
                elapsed_time = end_time - start_time #- 0.18

                v = (before + car_speed) / 2
                before = car_speed
                distance_traveled = ( v * elapsed_time)
               
                if (distance_traveled >= 50):
                    with coms_object.mutex_lock:
                        coms_object.control = 2
                    break
        except KeyboardInterrupt:
            with coms_object.mutex_lock:
                coms_object.control = 2
        steer_t.join()
        sensor_t.join()

    elif (DEBUG == 2):

        server_t = threading.Thread(target=start_websocket_server, daemon=True)
        steer_t = threading.Thread(target=coms_object.steer, daemon=True)
        sensor_t = threading.Thread(target=coms_object.sensor, daemon=True)
        
        server_t.start()
        steer_t.start()
        sensor_t.start()

        '''
        IF YOU ARE RUNNING THIS TEST PLEASE PROVIDE THE 
        STARTING AND ENDING NODES!!!!!!!!!!!!!
        '''
        start_node = None
        end_node = None
        current_path =local_graph.find_path(start_node, end_node, "FORWARD")
        current_node = current_path.pop(0) 

        # drive the path between two current nodes
        
        while (current_path):

            #== check obstacle in way code
            with coms_object.mutex_lock:
                obstacle_distance = coms_object.distance
            # Wait until obstacle is removed
            while obstacle_distance < 80:
                print(f"Obstacle detected at distance: {obstacle_distance} cm")
                with coms_object.mutex_lock:
                    obstacle_distance = coms_object.distance
                    coms_object.control = 2

            with coms_object.mutex_lock:
                # If we get a request to switch to manual driving
                # get out of loop
                if (coms_object.drive == 0):
                    local_drive = 0
                    break
         

            # get direction of current node, send the direction
            # calculate distance travelled to check when to take next node.
            start_time = time.time()
            direction = current_node.dir
            with coms_object.mutex_lock:
                if (direction == "FORWARD" or direction == "FORWARD_"or direction == "FORWARD__"):
                    coms_object.control = 1
                elif message == "LEFT":
                    coms_object.control = 3
                elif message == "RIGHT":
                    coms_object.control = 4
         
            end_time = time.time()
            elapsed_time = end_time - start_time
            
            with coms_object.mutex_lock:
                # this could be a problem in that 4 km/h is 111 cm/s, meaning we have already
                # passed multiple nodes
                car_speed = round((coms_object.speed / 3.6) * 100, 2)

            distance_traveled += (car_speed * elapsed_time)

            #print("speed: ", car_speed, "time: ", elapsed_time, "distance: ", distance_traveled)
            if (direction == "FORWARD" and distance_traveled >= 10):
                current_node = current_path.pop(0)
                distance_traveled = 0
            elif (direction == "FORWARD__" and len(node.neighbors) == 2 and distance_traveled >= 250):
                current_node = current_path.pop(0) 
                distance_traveled = 0
            elif (direction == "FORWARD_" and len(node.neighbors) == 1 and distance_traveled >= 200):
                print("in 200 cm")
                current_node = current_path.pop(0) 
                distance_traveled = 0
            elif ((direction == "RIGHT" or direction == "LEFT") and distance_traveled >= 200):
                print("in 200 cm")
                current_node = current_path.pop(0) 
                distance_traveled = 0

        # stop car when we have completed the node stack
        # which is all the nodes we need to go through
        with coms_object.mutex_lock:
            coms_object.control = 2

        server_t.join()
        steer_t.join()
        sensor_t.join()
    elif (DEBUG == 3):
        current_path =local_graph.find_path("ULL_ULR_10", "URL_URR_10", "FORWARD")
        print(current_path)

    else:
        try:
            VCS_object = VCS.VideoCaptureSync() 
            
            cap_t = threading.Thread(target=VCS_object.capture, daemon=True)
            server_t = threading.Thread(target=start_websocket_server, daemon=True)
            steer_t = threading.Thread(target=coms_object.steer, daemon=True)
            sensor_t = threading.Thread(target=coms_object.sensor, daemon=True)
                
            cap_t.start()
            server_t.start()
            steer_t.start()
            sensor_t.start()

            try: 
                while True:
                    # get driving type
                    with coms_object.mutex_lock:
                        local_drive = coms_object.drive

                    if (local_drive == 1):
                        with coms_object.mutex_lock:
                            # If we get a request to switch to manual driving
                            # get out of loop
                            if (coms_object.drive == 0):
                                coms_object.control = 2
                                local_drive = 0
                                continue

                        local_node_stack = None
                        with mutex_lock:
                            local_node_stack = node_stack.copy()
                            node_stack.clear()
                            

                        while (local_node_stack):
                            with coms_object.mutex_lock:
                                # If we get a request to switch to manual driving
                                # get out of loop
                                if (coms_object.drive == 0):
                                    coms_object.control = 2
                                    local_drive = 0
                                    break

                            with mutex_lock:
                                if len(local_node_stack) == 2:
                                    local_start_node = local_node_stack.pop()
                                    local_end_node = local_node_stack.pop()
                                else:
                                    local_start_node = local_node_stack.pop()
                                    local_end_node = local_node_stack[-1] # not 0 otherwise we are peeking into the last element in stack not first.

                            if (local_start_node != None and local_end_node != None):
                                
                                #THIS was added to make sure that find_path doesn't have problem withn directions in future calls
                                current_graph = make_graph()
                                current_path =current_graph.find_path(local_start_node, local_end_node, "FORWARD")
                               # print(current_path)
                                if (current_path != None):
                                    current_node = current_path.pop(0) 
                            
                            start_time = time.time()
                            before = 0
                            print("start_node: ", local_start_node, "end_node ", local_end_node)
                            while (current_path):

                                # #== check obstacle in way code
                                with coms_object.mutex_lock:
                                    obstacle_distance = coms_object.distance
                                    # Wait until obstacle is removed
                                if (obstacle_distance < 40):
                                    obstacle_time = time.time() 
                                    while obstacle_distance < 40:
                                        print(f"Obstacle detected at distance: {obstacle_distance} cm")
                                        with coms_object.mutex_lock:
                                            obstacle_distance = coms_object.distance
                                            coms_object.control = 2
                                    obstacle_end_time = time.time()
                                    delta_obstacle_time = obstacle_end_time - obstacle_time
                                    start_time = time.time() - delta_obstacle_time

                                with coms_object.mutex_lock:
                                    coms_object.status, coms_object.theta = VCS_object.get()
                                    # If we get a request to switch to manual driving
                                    # get out of loop
                                    if (coms_object.drive == 0):
                                        local_drive = 0
                                        break

                                # get direction of current node, send the direction
                                # calculate distance travelled to check when to take next node.
                                direction = current_node.dir
                                with mutex_lock:
                                    VCS_object.dir = direction
                               # print("direction: ", direction)
                                with coms_object.mutex_lock:
                                    if (direction == "FORWARD" or direction == "FORWARD_" or direction == "FORWARD__"):
                                        coms_object.control = 1
                                    elif direction == "LEFT" or direction == "LEFT_":
                                        coms_object.control = 1
                                        #coms_object.control = 3
                                    elif direction == "RIGHT" or direction == "RIGHT_":
                                        coms_object.control = 1
                                        #coms_object.control = 4
                                
                                VCS_object.update()

                                with coms_object.mutex_lock:
                                    # this could be a problem in that 4 km/h is 111 cm/s, meaning we have already
                                    # passed multiple nodes
                                    car_speed = (coms_object.speed / 3.6) * 100  

                                    #car_speed = 55
                                end_time = time.time()
                
                                elapsed_time = end_time - start_time #- 0.18

                                v = (before + car_speed) / 2
                                before = car_speed
                                distance_traveled = ( v * elapsed_time)
                                #print("speed: ", car_speed, "time: ", elapsed_time, "distance: ", distance_traveled)
                                #print("distance: ", distance_traveled, "direction: ", direction, "car_speed: ", car_speed)
                                if ((direction == "FORWARD" or direction == "RIGHT" or direction == "LEFT" ) and distance_traveled >= 10 ):
                                    current_node = current_path.pop(0)
                                    start_time = time.time()
                                    distance_traveled = 0
                                elif (direction == "FORWARD__" and len(current_node.neighbors) == 2 and distance_traveled >= 200):
                                    current_node = current_path.pop(0)
                                    start_time = time.time()
                                    distance_traveled = 0
                                elif (direction == "FORWARD_" and len(current_node.neighbors) == 1 and distance_traveled >= 150):
                                    current_node = current_path.pop(0) 
                                    start_time = time.time()
                                    distance_traveled = 0
                                elif ((direction == "RIGHT_" or direction == "LEFT_") and distance_traveled >= 150):
                                    current_node = current_path.pop(0) 
                                    start_time = time.time()
                                    distance_traveled = 0
                            # stop car when we have completed the node stack
                            # which is all the nodes we need to go through
                            with coms_object.mutex_lock:
                                coms_object.control = 2
                            time.sleep(2)

                        # stop car when we have completed the node stack
                        # which is all the nodes we need to go through
                        with coms_object.mutex_lock:
                            coms_object.control = 2
                            coms_object.drive = 0
                            local_drive = 0
                    else:
                        VCS_object.update() # always update the camera even if manual
                        with coms_object.mutex_lock:
                            local_speed = coms_object.speed
                            local_distance = coms_object.distance
                            coms_object.status, coms_object.theta = VCS_object.get()
                        print("[MANUAL] current car_speed", local_speed, " obstacle: ", local_distance)



            except KeyboardInterrupt:
                cap_t.join()
                server_t.join()
                steer_t.join()
                sensor_t.join()
        except Exception as e:
            print(e)


if __name__ == "__main__":
    main()
