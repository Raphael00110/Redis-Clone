import json 
import os
import threading
import time


class Store ():
      
      
      def __init__(self, storage=None, expirations=None):
           self.storage = storage if storage is not None else {}
           self.expirations = expirations if expirations is not None else {}
           self.lock = threading.RLock()
           
           

      def save_storage(self):
           with self.lock:
              with open("storage.json", "w") as f:
                    json.dump({"storage": self.storage, "expirations": self.expirations}, f)
            

      def load_storage(self):
                  with self.lock:
                    try:
                        if os.path.exists("storage.json"):
                            with open("storage.json", "r") as f:
                                data = json.load(f)
                                self.storage.update(data.get("storage", {}))
                                self.expirations.update(data.get("expirations", {}))        
                    except FileNotFoundError:
                         pass
      def cleanup_expired(self):
           with self.lock:

               deleted = False

               for key, exp in list(self.expirations.items()):

                    if time.time() > exp:
                         self.expirations.pop(key, None)
                         self.storage.pop(key, None)
                         deleted = True
               if deleted is True:
                    self.save_storage()

      def lazy_expiration(self, key):

           with self.lock:
                if key in self.expirations and time.time() > self.expirations[key]:
                     self.expirations.pop(key)
                     self.storage.pop(key)

      def append_aof(self, command):

           with self.lock:
                
                with open("append.aof", "a", encoding="utf-8") as f:
                     command = command.strip()+"\n"
                     f.write(command)
                     f.flush()
                     os.fsync(f.fileno())




                     
           