# Constants for port and address
import random
import socket
import threading
import json

PORT = 8080
ADDRESS = '127.0.0.1'
MAX_CLIENTS = 5
servers = {}
PRIMARY_SERVER_IP = None
PRIMARY_SERVER_PORT = None
lock = threading.Lock()

def connect_to_server(sock, message):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_sock:
            server_sock.settimeout(0)  # Set timeout for connection

            # Attempt to connect to the primary server first
            server_sock.connect((PRIMARY_SERVER_IP, PRIMARY_SERVER_PORT))
            
            # Send message to the primary server
            server_sock.send(json.dumps(message).encode("utf-8"))

            # Wait for a response
            server_response = server_sock.recv(1024)
            if not server_response:
                print("No response from primary server. Moving to backups.")
                raise ConnectionError("Primary server didn't respond")
            else:
                # Send response back to client if primary server responds
                sock.send(server_response)
                return  # Successful connection, exit function

    except (socket.timeout, socket.error, ConnectionError) as e:
        print(f"Error connecting to primary server {PRIMARY_SERVER_IP}:{PRIMARY_SERVER_IP}: {e}")
        print("Attempting to connect to backup servers...")

        # # Iterate through backup servers (excluding the primary server)
        global servers
        for server in servers.values():
            print('server? - ', server)
            ip, port = server.split(":")
            port = int(port)  # Convert port to integer
            
            # Skip primary server if it’s in the list of backups
            if ip == PRIMARY_SERVER_IP and port == PRIMARY_SERVER_PORT:
                continue
            
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as backup_sock:
                    backup_sock.settimeout(0.5)  # Set timeout for connection
                    print(f"Attempting to connect to backup server {ip}:{port}")
                    backup_sock.connect((ip, port))
                    print(f"Connected to backup server {ip}:{port}")

                    # Send message to the backup server
                    backup_sock.send(json.dumps(message).encode("utf-8"))

                    # Wait for a response from the backup server
                    backup_response = backup_sock.recv(1024)
                    if not backup_response:
                        print(f"No response from backup server {ip}:{port}")
                    else:
                        # Send response back to client if backup server responds
                        sock.send(backup_response)
                        return  # Successful connection to a backup server, exit function

            except (socket.timeout, socket.error) as backup_error:
                print(f"Error connecting to backup server {ip}:{port}: {backup_error}")
                continue  # Try next backup server if one fails

        # If no servers responded, send an error to the client
        print("All servers failed. Sending error response to client.")
        sock.send(json.dumps({"error": "Unable to connect to any server"}).encode("utf-8"))

def handle_client(address, sock, data):
    addressString = f"{address[0]}:{address[1]}"
    print(f"Connected to client at address {addressString}.")

    # sock.send(f"ack\n".encode("utf-8"))  # Acknowledge connection

    # Receive data from client
    # data = sock.recv(1024).decode("utf-8")

    print(data)
    # If client disconnected, break loop
    if not data:
        print(f"{addressString} disconnected (no message).")
        sock.close()
        return

    # Try to parse JSON
    try:
        # message = json.loads(data)
        message_type = data.get("message", "")

        print(message_type)
        # Check if message type is valid
        if message_type not in ("addfile", "removefile", "metadata"):
            print(f"Invalid message type from {addressString}: {message_type}")

            # Send empty JSON as response
            sock.send(json.dumps({}).encode("utf-8"))
            sock.close()
            return  # Close connection after invalid message
        else:
            # Forward the JSON to server (localhost:9000)
            connect_to_server(sock, data)
    except json.JSONDecodeError:
        print(f"Invalid JSON received from {addressString}")
        sock.send(json.dumps({}).encode("utf-8"))  # Respond with empty JSON on parse error
        sock.close()
        return  # Close connection on invalid JSON
    finally:
        sock.close()
    

def run_proxy():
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
            m = conn.recv(4096)
            init_message = m.decode('utf-8')
            json_message = json.loads(init_message)
            if json_message.get("message", "") == "server_online":
                id = random.randint(100, 100000)
                lock.acquire()

                serverFullAddr = addr[0] + ":" + str(json_message.get("port", ""))
                servers[id] = serverFullAddr
                
                lock.release()
                
                print(servers)
                
                if(len(servers) == 1):
                    global PRIMARY_SERVER_IP, PRIMARY_SERVER_PORT
                    ip, port = servers[id].split(":")
                    port = int(port)  # Convert port to an integer
                    PRIMARY_SERVER_IP = ip
                    PRIMARY_SERVER_PORT = port
                    print(f"Updated Primary Server:{PRIMARY_SERVER_IP}:{PRIMARY_SERVER_PORT}")
                
                response = json.dumps({"message": "ack", "id": id}).encode("utf-8")
                conn.sendall(response)
                
                conn.close()
            else:
                # Create a client thread
                client_thread = threading.Thread(target=handle_client, args=(addr, conn, json_message))
                client_thread.daemon = True
                client_thread.start()
            pass
    except KeyboardInterrupt:
        print("Exit Main")

if __name__ == "__main__":
    run_proxy()
