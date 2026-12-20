import socket

HOST = "127.0.0.1"
PORT = 6370

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((HOST, PORT))
    print("Connected to Mini-Redis! Type 'quit' to exit.")
    
    while True:
        cmd = input("mini-redis> ")
        cmd = cmd+"\n"
        if not cmd.strip():
            continue
        if cmd.strip().lower() == "quit":
            break
            
        s.sendall(cmd.encode())
        response = s.recv(1024)
        print(response.decode())
