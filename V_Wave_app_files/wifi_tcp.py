import socket
from kivy.properties import StringProperty
import sqlite3
import time



class WifiConnection:
    def __init__(self):
        self.port = 80  # Use 23 for raw TCP (as used in your ESP code)
        self.ip = '192.168.4.1'
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.received_message = StringProperty('')
        self.running = True  # Control thread exit 

    def connect_esp(self):
        try:
            self.client_socket.connect((self.ip, self.port))
            print("Connected to ESP8266")
            return True
        except Exception as e:
            print(f"Connection failed: {e}")
            return False

    def send_message(self, message):
        try:
            self.client_socket.sendall((message + "\n").encode())  # Newline to match ESP readStringUntil
            return True
        except Exception as e:
            print(f"Send error: {e}")
            return False
    
    def receive_the_message(self):
        data1 = self.client_socket.recv(1024).decode()
        if data1:
            received_message = data1.strip().replace(' ','')
            return received_message
                    
    def clear_message(self):
        self.received_message = ''

    def disconnect(self):
        try:
            self.running = False
            self.client_socket.close()
            print('Disconnected from ESP8266')
        except Exception as e:
            print(f"Disconnect error: {e}")

'''tcp = WifiConnection()
#tcp.insert_message('That Message')
print(tcp.retrieve_message())'''