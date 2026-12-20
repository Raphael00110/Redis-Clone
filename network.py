import socket
import time
import threading
from storage import Store
from handler import handle_client, load_aof



HOST = "127.0.0.1"
PORT = 6370

store = Store()



with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s: # af_inet is for ipv4, sock_stream is for tcp
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # reuseaddr allows the socket to work constantly without waiting for the timeout to finish

    s.bind((HOST, PORT)) # bind the socket to the host and port
    load_aof(store)
    s.listen()
    
    
    print("Server is listening on {}:{}".format(HOST, PORT))

    def expiration_worker():

          while True:
                time.sleep(1.5)
                store.cleanup_expired()

    threading.Thread(target=expiration_worker, daemon=True).start()


    while True:
            conn, addr = s.accept() # accept the connection 
            print("Connected to client: {}".format(addr))
            threading.Thread(target=handle_client, args=(conn, addr, store), daemon=True).start() # start a new thread for each client connection

