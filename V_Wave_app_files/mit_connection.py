import os
import csv
import time

class connection():
    def __init__(self):
        self.connection_path = 'connection/line.csv'
        self.response = None
        pass
    
    def check_bt_connection(self):
        if os.path.exists(self.connection_path):
            return True
        return False
    
    def read_and_store_received_text(self):
        with open(self.connection_path,'r',newline='') as file:
            reader = csv.reader(file)
            rows = list(reader)
            for row in rows:
                if row and row[0] == 'FROM MIT':
                    self.response = row[1]
                    return self.response
    
    def clear_csv(self):
        with open(self.connection_path,'w',newline='') as clear_file:
            clear_file.truncate()
            return True
        
    def send_true(self,text):
        with open(self.connection_path,'w',newline='') as file:
            typer = csv.writer(file)
            typer.writerow(['FROM PY','TRUE'])
            print('true sent')
            
    def send_false(self):
        with open(self.connection_path,'w',newline='') as file:
            typer = csv.writer(file)
            typer.writerow(['FROM PY','FALSE'])
    
    def delay(self):
        time.sleep(5)