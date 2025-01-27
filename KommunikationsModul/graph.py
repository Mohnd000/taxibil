import math
# why queue not stack? Because I want to
from queue import Queue

class Node:
    """Represents a node in the graph, with name, coordinates, and neighbors."""
    def __init__(self, name, x, y):
        self.name = name
        self.x = x
        self.y = y
        self.neighbors = []  # Stores tuples of (neighbor, direction)
        self.visited = False
        self.dir = "-"
        self.previous = None

    def add_edge(self, neighbor, direction):
        """Adds a neighbor node (edge) with a direction."""
        self.dir = direction
        self.neighbors.append((neighbor, direction))

    def __repr__(self):
        """String representation of the node."""
        return self.name

    def __lt__(self, other):
        """Custom comparison for PriorityQueue."""
        return self.name < other.name
    def set_direction(self, dir_):
        self.dir = dir_

class Graph:
    """Represents the graph and handles pathfinding."""
    def __init__(self, use_preset=False):
        self.nodes = []
        
        if (use_preset == True):
            self.init_preset()
       
    def add_node(self, node):
        """Adds a node to the graph."""
        self.nodes.append(node)

    def get_node(self, name):
        """Finds a node by its name."""
        for node in self.nodes:
            if node.name == name:
                return node
        return None

    def add_sub_nodes(self, start, end, node_direction, count=12):
        """Adds sub-nodes between two main nodes."""
        start_node = self.get_node(start)
        end_node = self.get_node(end)
        if not start_node or not end_node:
            print(f"Error: One or both nodes '{start}' or '{end}' do not exist.")
            return


        if(start[0] == end[0] and start[1] == end[1]):


            if(start[0] == "M" ):
                count -= 2 

            dx = (end_node.x - start_node.x) / count
            dy = (end_node.y - start_node.y) / count
          
            prev_node_name = f"{start}_{end}_{1}"
            prev_node = Node(prev_node_name, start_node.x + 1 * dx, start_node.y + 1 * dy)
            self.add_node(prev_node)
            
            for i in range(1, count):
               
                

                sub_node_name = f"{start}_{end}_{i+1}"  # Name intermediate nodes uniquely
                sub_node = Node(sub_node_name, start_node.x + i * dx, start_node.y + i * dy)
                self.add_node(sub_node)
                
                prev_node.add_edge(sub_node, node_direction)
                
                prev_node = sub_node        
               
               
    def make_sub_nodes(self):
        # Ta bort de första 14 noderna
        self.nodes = self.nodes[14:]

        # Definiera mappning av noder till kanter och riktningar
        edge_mapping = {
            "URR_URL_12": [("MMU_MMD_1", "LEFT"), ("ULR_ULL_1", "FORWARD__")],
            "DLL_DLR_12": [("MMD_MMU_1", "LEFT"), ("DRL_DRR_1", "FORWARD__")],
            "MMU_MMD_10": [("DLR_DLL_1", "RIGHT"), ("DRL_DRR_1", "LEFT")],
            "MMD_MMU_10": [("URL_URR_1", "RIGHT"), ("ULR_ULL_1", "LEFT")],
            "DRR_DRL_12": [("MMD_MMU_1", "RIGHT"), ("DLR_DLL_1", "FORWARD__")],
            "ULL_ULR_12": [("URL_URR_1", "FORWARD__"), ("MMU_MMD_1", "RIGHT")],
            "URL_URR_12": [("MRU_MRD_1", "FORWARD_")],
            "MRU_MRD_10": [("DRR_DRL_1", "FORWARD_")],
            "DLR_DLL_12": [("MLD_MLU_1", "FORWARD_")],
            "MLD_MLU_10": [("ULL_ULR_1", "FORWARD_")],
            "ULR_ULL_12": [("MLU_MLD_1", "FORWARD_")],
            "MLU_MLD_10": [("DLL_DLR_1", "FORWARD_")],
            "DRL_DRR_12": [("MRD_MRU_1", "FORWARD_")],
            "MRD_MRU_10": [("URR_URL_1", "FORWARD_")],
        }

        # Iterera genom noder och tillämpa rätt kanter
        for node in self.nodes:
            node_str = str(node)
            if node_str in edge_mapping:
                for edge, direction in edge_mapping[node_str]:
                    node.add_edge(self.get_node(edge), direction)

           
    # Connect two main nodes with sub nodes
    def connect_main_nodes(self, name1, name2, node_direction = "FORWARD"):
        self.add_sub_nodes(name1, name2, node_direction)

    def find_path(self, start_name, end_name, side):
        start_node = self.get_node(start_name)
        end_node = self.get_node(end_name)

        

        if not start_node or not end_node:
            print("Invalid start or end node.")
            return None

        return self.find_shortest_path(start_node, end_node, "FORWARD")
       
  
    def find_shortest_path(self, start_node, end_node, direction):
        """
        A function that implements the breadth-first search algorithm 
        and returns the shortest path.
        """
        self.reset_data()

        search = []
        queue = Queue()
        possible_node = None
        start_node.visited = True
        
        search.append(start_node)
        curr = start_node

        # Iterate as long as the current node (from the queue) is not the end
        while curr != end_node:
                
            search.append(curr)

            # Iterate through all edges connected to the current node
            for neighbor ,dir_ in curr.neighbors:
                # Get the neighbor from the edge
                # Check if it's visited
                # If not, mark it as visited and check if it's the end
                possible_node = neighbor
                #print("node:  ------>  ",curr)
                if not possible_node.visited:
                    queue.put(possible_node)
                    possible_node.visited = True
                    possible_node.previous = curr

            # Use the queue to determine the next node to look at
            curr = queue.get()
            

        search.append(end_node)


        path = self.create_path(start_node, end_node)

        path = self.set_dir_nodes(path)

        # for node in path:
        #     print("node.dir: ", node.dir, " node: ", node)
        
        self.reset_data()
        
        return path


    def create_path(self,start, end):
       """
       Creates a path from the start vertex to the end vertex.
       """
       path = []
       while end != start:
           path.append(end)
           end = end.previous
       path.append(start)

       return path

   
    def all_neighbours_visited(self,start_node):
        check = True
        for neighbor ,dir_ in start_node.neighbors:
            check_node = neighbor
            if not check_node.visited:
                check = False
        return check
   
    def reset_data(self):
       
        for node in self.nodes:
            node.visited = False
            node.previous = None

    def set_dir_nodes(self, path): ##Detta antar att noder är globala
        flag = 0
        i = 0
        for node in path:
            if flag == 1 and (str(node)[-2:] != ("12") or (str(node)[-2:] != ("10") and str(node)[0] == ("M"))):
                node.set_direction(direction)    
                if i < len(path)-1:
                    if str(path[i+1])[-2:] == ("12") or (str(path[i+1])[-2:] == ("10") and str(path[i+1])[0] == ("M")):
                        flag = 0
            
            elif str(node)[-2:] == ("12") or (str(node)[-2:] == ("10")and str(node)[0] == ("M")): ##add all middle nodes
                if(len(node.neighbors) > 1):
                    
                    neighbors = node.neighbors
                    for neighbor  , dir_ in neighbors :
                        if neighbor == path[i-1]:
                            if(dir_ == "RIGHT" or dir_ == "LEFT"):


                                node.set_direction(dir_+"_")
                                direction = dir_
                                flag = 1

            i += 1
        path = path[::-1]
        return path
    
    def set_back_dir_node(self, path):
        "set back direction to forward"
        for node in path:
            if (str(node)[-2:] != ("12") or (str(node)[-2:] != ("10") and str(node)[0] == ("M"))):
                direction = "FOWRWARD"
                node.set_direction(direction)    
                


                


    # def init_preset(self):
    #     self.add_node(Node("ULL", 100, 300))
    #     self.add_node(Node("ULR", 225, 300))
    #     self.add_node(Node("URL", 425, 300))
    #     self.add_node(Node("URR", 550, 300))
    #     self.add_node(Node("MLU", 0, 200))
    #     self.add_node(Node("MLD", 0, 100))
    #     self.add_node(Node("MMU", 325, 200))
    #     self.add_node(Node("MMD", 325, 100))
    #     self.add_node(Node("MRU", 650, 200))
    #     self.add_node(Node("MRD", 650, 100))
    #     self.add_node(Node("DLL", 100, 0))
    #     self.add_node(Node("DLR", 225, 0))
    #     self.add_node(Node("DRL", 425, 0))
    #     self.add_node(Node("DRR", 550, 0))


    #     self.connect_main_nodes("ULL", "MLU")
    #     self.connect_main_nodes("ULL", "ULR")
    #     self.connect_main_nodes("ULR", "MMU")
    #     self.connect_main_nodes("ULR", "URL")
    #     self.connect_main_nodes("ULR", "ULL")
    #     self.connect_main_nodes("URL", "MMU")
    #     self.connect_main_nodes("URL", "URR")
    #     self.connect_main_nodes("URL", "ULR")
    #     self.connect_main_nodes("URR", "URL")
    #     self.connect_main_nodes("URR", "MRU")
    #     self.connect_main_nodes("DLL", "MLD")
    #     self.connect_main_nodes("DLL", "DLR")
    #     self.connect_main_nodes("DLR", "DLL")
    #     self.connect_main_nodes("DLR", "MMD")
    #     self.connect_main_nodes("DLR", "DRL")
    #     self.connect_main_nodes("DRL", "MMD")
    #     self.connect_main_nodes("DRL", "DRR")
    #     self.connect_main_nodes("DRL", "DLR")
    #     self.connect_main_nodes("DRR", "MRD")
    #     self.connect_main_nodes("DRR", "DRL")
    #     self.connect_main_nodes("MLU", "ULL")
    #     self.connect_main_nodes("MLU", "MLD")
    #     self.connect_main_nodes("MLD", "MLU")
    #     self.connect_main_nodes("MLD", "DLL")
    #     self.connect_main_nodes("MRU", "MRD")
    #     self.connect_main_nodes("MRU", "URR")
    #     self.connect_main_nodes("MRD", "MRU")
    #     self.connect_main_nodes("MRD", "DRR")
    #     self.connect_main_nodes("MMU", "MMD")
    #     self.connect_main_nodes("MMU", "URL")
    #     self.connect_main_nodes("MMU", "ULR")
    #     self.connect_main_nodes("MMD", "DLR")
    #     self.connect_main_nodes("MMD", "DRL")
    #     self.connect_main_nodes("MMD", "MMU")
    #     self.make_sub_nodes()
