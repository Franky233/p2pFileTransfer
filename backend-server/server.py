import json
import random
import socket
import threading
from db_operations import *

PORT = random.randint(9000, 9999)
ADDRESS = '127.0.0.1'
MAX_CLIENTS = 5
SERVER_ID = -1

def setID(id):
    global SERVER_ID
    SERVER_ID = id
    print(f"Set Server ID to {SERVER_ID}")

def client_connection(address, sock):
    addressString = f"{address[0]}:{address[1]}"
    print(f"Connected to client at address {addressString}.")

    while True:
        # Receive data from client
        data = sock.recv(1024)
        data_json = json.loads(data.decode("utf-8"))

        message = data_json.get("message", "")
        
        if message == "addfile":
            con, cur = get_connection()
            add_client_file(cur, con, 
                            data_json.get("id", ""),
                            data_json.get("filename", ""), 
                            data_json.get("filesize", ""))
            sock.send(json.dumps({"message": "ack"}).encode("utf-8"))
            
        if message == "removefile":
            con, cur = get_connection()
            remove_client_file(cur, con,
                               data_json.get("id", ""),
                               data_json.get("filename", ""))
        
        if message == "filelocation":
            con, cur = get_connection()
            get_file_location(cur, con, 
                              data_json.get("filename", ""))
            
        if message == "metadata":
            con, cur = get_connection()
            get_all_clients(cur, con)

        else:
            break
    sock.close()

def run_server():
    # Initialize connection to proxy
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as proxy_sock:
            proxy_sock.connect(("127.0.0.1", 8080))

            # Send initialization message to proxy
            init_message = json.dumps({"message": "server_online", "port": PORT}).encode("utf-8")
            proxy_sock.send(init_message)

            # Optional: Read acknowledgment from proxy
            response = proxy_sock.recv(1024).decode("utf-8")
            json_response = json.loads(response)
            if json_response.get("message", "") == "ack":
                setID(json_response.get("id", ""))
            else:
                print("Error: Could not connect to proxy at 127.0.0.1:8080, exiting program.")
                quit()

    except ConnectionRefusedError:
        print("Error: Could not connect to proxy at 127.0.0.1:8080")

    # Continue running the actual server logic...
    print("Server is now online and known to proxy.")
        
    # Create the socket, bind, and begin listening for up to 
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind((ADDRESS, PORT))
    sock.listen(MAX_CLIENTS)
    print(f"Listening on {ADDRESS}:{PORT}")
    # Main program loop
    try:
        while True:
            # Attempt to accept client connection
            conn, addr = sock.accept()
            
            # Create a client thread
            client_thread = threading.Thread(target=client_connection, args=(addr, conn))
            client_thread.daemon = True
            client_thread.start()

            # Add new client to dictionary
            # lock.acquire()
            # connectedClients[fileAddress] = []
            # lock.release()
            pass
    except KeyboardInterrupt:
        print("Exit Main")

if __name__ == "__main__":
    run_server()