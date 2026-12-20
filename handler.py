import time
import os

def recieve(conn, buffer):

      max_buffer = 65536
      
      while True:
                  
                  
                  if b"\n" in buffer: # split, decode, send back
                        
                        decoded_line, remaining_buffer = buffer.split(b"\n", 1)
                        decoded_line = decoded_line.decode().strip()
                        return (decoded_line, remaining_buffer)
                  
                 

                  if len(buffer) > max_buffer: #
                        return (None, b"")
                  
                  chunk = conn.recv(1024)

                  if not chunk:
                         return (None, b"")

                  buffer += chunk


def execute_command(raw_line, store, is_replay=False):
       data = raw_line.strip().split(" ")
       if not data:
              return ""
       cmd = data[0].upper()

       if cmd == "PING":
              print("Recieved PING. Sending PONG.")
              return "PONG\n"

       elif cmd == "SET":
              if len(data) < 3: # check if command valid if not send error
                     return "SET command requires a key and a value.\n"

              # split command into key and value is the name
              key = data[1]
              value = data[2]

              value = " ".join(data[2:]) # to save sentences with spaces

              #if the key is in expirations, remove it cuz we're making a new key of the same thing
              with store.lock:
                     store.expirations.pop(key, None)
                     # store key and value in storage for later retrieval
                     store.storage[key] = value
                     if not is_replay:
                             store.append_aof(f"SET {key} {value}") # append to aof if not replaying
                     print("Stored Key: {}, Value: {}".format(key, value))
              return "OK\n"

              
       elif cmd == "GET":
              # if command not valid send error
              if len(data) < 2:
                     return "GET command requires a key.\n"

              # get the command from key
              key = data[1]

              # check if the key has expired and delete if so (lazy expiration)
              with store.lock:
                                   store.lazy_expiration(key)
                                   # retrieve whatever is in storage and return None if not found
                                   value = store.storage.get(key, None)

                                   print("Retrieved Key: {}, Value: {}".format(key, value))
                                   return ("\n" + str(value)+ "\n")

       elif cmd == "DEL":
              # check if command is valid and the data has a key to delete
              if len(data) < 2 or not data[1]:
                     return "DEL command requires a key.\n"
              
              # separate the command from key
              key = data[1]

              # delete from storange and from expirations if it exists, otherwise send error
              with store.lock:
                     if key in store.storage:
                            del store.storage[key]
                            if key in store.expirations:
                                   store.expirations.pop(key)
                            print("Deleted Key: {}".format(key))
                            if not is_replay:
                                   store.append_aof(f"DEL {key}") # append to aof if not replaying
                            return "OK\n"
                     else:
                            print("Key: {} not found. Cannot delete.".format(key))
                            return "Key not found. Cannot delete.\n"

       elif cmd == "EXPIRE":
                     # check if data has 3 elements and if second and third not empty
                     if len(data) < 3 or not data[1] or not data[2]:
                            return "EXPIRE command requires a key and a time in seconds.\n"
                     
                     # separate the command from key
                     key = data[1]
                     try:
                            # expiration time is in index 2 (in seconds) and we increment it by the current time
                            expiration_time = int(data[2]) + time.time()
                            with store.lock:
                                   if key in store.storage:
                                          store.expirations[key] = expiration_time
                                          print("Set expiration for Key: {} to {} seconds from now.".format(key, data[2]))
                                          if not is_replay:
                                                 store.append_aof(f"EXPIREAT {key} {expiration_time}") # append to aof if not replaying
                                          return "OK\n"
                                   else:
                                          print("\nNo such key found!\n")
                                          return "0"
                     except ValueError:
                                   return "\nEXPIRE command requires a valid integer for time in seconds.\n"
       elif cmd == "TTL":
                     # has to be 2 words
                     if len(data) != 2:
                            print("TTL Requires a key\n")
                            return "TTL command requires a valid key\n"

                     key = data[1] # extract key 

                     
              # with lock (for multiple clients)
                     with store.lock:
                             store.lazy_expiration(key) # check on call if key has expired 

                             if key not in store.storage:
                                   return "-2\n" # -2 if no key

                             elif key not in store.expirations: 
                                   return "-1\n" # -1 if key expired

                             elif key in store.storage and key in store.expirations: # if key present on both
                                   ttl = int(store.expirations[key] - time.time()) # minus expiration time by current time
                                   ttl = str(ttl) # convert to string to send
                                   return f"{ttl}\n"
              
       elif cmd == "INCR":
              # if not two words
                     if len(data) != 2:
                            print("INCR requires a key\n")
                            return "INCR command requires a valid key\n"

                     key = data[1] # extract key

                     
              # lock for multi-client check if expired 
                     with store.lock:
                            
                            store.lazy_expiration(key)

                     # if theres no key let key to 1
                            if key not in store.storage:
                                   store.storage[key] = '1'
                                   if not is_replay:
                                           store.append_aof(f"INCR {key}")
                                   return "1\n"

                     # if its present convert to int and increment by 1
                            elif key in store.storage:

                                          try:
                                                 current_val = store.storage[key] 

                                                 new_val = int(current_val) + 1
                                                 store.storage[key] = str(new_val)
                                                 if not is_replay:
                                                         store.append_aof(f"INCR {key}")
                                                 return f"{new_val}\n"
                                   # except key is not an integer
                                          except (ValueError, TypeError):
                                                 print("ERR value is not an integer\n")
                                                 return "Invalid Key Value\n"
       elif cmd == "EXISTS":
                     # give error if not two words
                     if len(data) != 2:
                            print("EXISTS requires a key\n")
                            return "EXISTS command requires a valid key\n"
                     
                     key = data[1] # extract key 

                     
              # check if expired and check in storage send 1 if it is send 0 if not
                     with store.lock:
                             store.lazy_expiration(key)

                             if key in store.storage:
                                   return '1\n'
                             else:
                                   return'0\n' 


       elif cmd == "LPUSH":
              # if less than 3 or 1 or 2 absent
                     if len(data) < 3 or not data[1] or not data[2]:
                            print("LPUSH requires a key and value.")
                            return "LPUSH command requires a key and value\n"
                     
                     key = data[1] # extract key (list name)

                     value = data[2] # extract value

                     value = " ".join(data[2:]) # for multi word values with a space

                     with store.lock:
                            store.lazy_expiration(key) # check if key expired 

                            if key not in store.storage:
                                   store.storage[key] = [] # make it an empty list
                            
                            elif isinstance(store.storage[key], list) == False:
                                    return "Error key is not a list\n" # if it aint a list give error


                            store.storage[key].insert(0,value) # insert value inside the list then save
                            if not is_replay:
                                    store.append_aof(f"LPUSH {key} {value}")

                            return f"{len(store.storage[key])}\n"
       elif cmd == "RPUSH":
                     # if less than 3 or 1 or 2 empty
                     if len(data) < 3  or not data[1] or not data[2]:
                            print("RPUSH requires a key and value.")
                            return "RPUSH command requires a key and value\n"
                     key = data[1] # extract key (list name)
                     value = data[2] # extract value

                     value = " ".join(data[2:]) # for sentences with spaces

                     with store.lock:
                            store.lazy_expiration(key) # check is the key expired

                            if key not in store.storage:
                                          store.storage[key] = [] # if no such key make a list so its the first

                            elif isinstance(store.storage[key], list) == False:
                                          return"Error! key is not a list\n" # give error if its not a list

                            store.storage[key].append(value) # append the value on the list (so it goes at the end right side "RPUSH")
                            if not is_replay:
                                    store.append_aof(f"RPUSH {key} {value}")

                            return f"{len(store.storage[key])}\n"

       elif cmd == "LPOP":
                     # if not equal to two or index 1 absent
                     if len(data) != 2 or not data[1]:
                            print("LPOP requires a key")
                            return "LPOP command requires a key\n"

                     key = data[1] # extract list name to pop

                     with store.lock:
                            store.lazy_expiration(key) # check if key expired

                            if key not in store.storage:
                                   return "None\n" # if key not found
                            elif isinstance(store.storage[key], list) == False:
                                   return "Error! key is not a list\n" # if key isnt a list
                            popped = store.storage[key].pop(0) # as its LPOP so this pops from left

                            # if there aint any key or we just popped delete key and remove expirations
                            if not store.storage[key]:
                                   del store.storage[key]
                                   store.expirations.pop(key, None)


                            if not is_replay:
                                    store.append_aof(f"LPOP {key}")
                            return f"Popped key: {popped}\n"

                                   
                     
       elif cmd == "RPOP":
                     # if not two or no data in index 11
                     if len(data) !=2 or not data[1]:
                            print("RPOP requires a key")
                            return "RPOP command requires a valid key\n"
                     
                     key = data[1] # extract list

                     with store.lock:
                            store.lazy_expiration(key) # check if its expired

                            if key not in store.storage:
                                          return"None\n"# if there aint any key say None
                            elif isinstance(store.storage[key], list) == False:
                                          return "Error! key is not a list\n" # if key not a list give error
                                   
                            popped = store.storage[key].pop(-1) # pop key but from the end cuz RPOP

                                   # key gone now remove it from storage and pop the expiration
                            if not store.storage[key]:
                                          del store.storage[key] 
                                          store.expirations.pop(key, None)

                            if not is_replay:
                                    store.append_aof(f"RPOP {key}")
                            return f"Popped key: {popped}\n"

       elif cmd == "LRANGE":
                     try:
                            # if not 4 or there aint any values in index 1,2,3
                            if len(data) != 4 or not data[1] or not data[2] or not data[3]:
                                   print("LRANGE requires a key and start stop indexes")
                                   return "LRANGE command requires key, and two indexes\n"

                            # extract key (list) and when to start and when to stop
                            key = data[1]
                            start = int(data[2])
                            stop = int(data[3])

                            with store.lock:

                                   store.lazy_expiration(key) # check if expired

                                   if key not in store.storage:
                                          return 'None\n' # if not found None

                                   elif isinstance(store.storage[key], list) == False:
                                          return "Error! key is not a list\n" # if not list error
                                          
                                   end = None if stop == -1 else stop + 1 # python doesnt take the end in slicing but redis does so increment 1
                                   output = store.storage[key][start:end] # list slicing with list key (name)

                                   return f"{output}\n" # return output
                     except ValueError:
                            return "An unexpected error occured!\n"

       elif cmd == "EXPIREAT":

                     if len(data) != 3 or not data[1] or not data[2]:

                            print("ERR EXPIREAT Requires a key and time\n")
                            return "EXPIREAT commands expects a key and time\n"
                     
                     key = data[1] 
                     raw_time = data[2]
                     try:
                            expiration_time = float(raw_time)
                     except ValueError:
                            print("time is invalid\n")
                            return "Value Error EXPIREAT command requires a valid number\n"

                     with store.lock:
                            store.lazy_expiration(key)

                            if key not in store.storage:
                                   print("0\n")
                                   return "0\n"

                            log = f"EXPIREAT {key} {expiration_time}" 
                            if not is_replay:
                                    
                                   store.append_aof(log)
                                   
                            store.expirations[key] = expiration_time
                            return "1\n"

                            


                                          
       else:
              print("Received Data: {}".format(data)) # decode the data to print
              return "\n-ERR unknown command. \n"


def load_aof(store):
        if os.path.exists("append.aof"):
                with open("append.aof", "r", encoding="utf-8") as f:    
                 
                 for lines in f:
                         
                         if not lines.strip():
                                 continue
                         execute_command(lines, store, is_replay=True) # replay commands from AOF




def handle_client(conn,addr,store):
            try:
                  buffer = b""
                  with conn:

                        while True:
                                    data, buffer = recieve(conn, buffer) # recive data 1024 per bytes

                                    if data is None:
                                           print("No Data Recieved")
                                           break
                                    if not data:
                                           continue

                                    # Handle Commands
                                    response = execute_command(data, store)
                                    conn.sendall(response.encode()) # send responses 

 
            except Exception as e:
                  print("Ran into an unexpected Error: ", e)