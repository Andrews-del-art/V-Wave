import kivy
from kivy.lang import Builder
from kivymd.app import MDApp
from kivy.uix.screenmanager import ScreenManager,FadeTransition,SlideTransition,CardTransition,SwapTransition,ShaderTransition
from screens import AdminLoginScreen, NomineeScreen, VotingScreen
from kivy.core.window import Window
from admin_login import AdminLoginScreen
from admin_portal import AdminPortalScreen,NomineeCard
from voting_portal_test import VotingInterfaceScreen,VotingLoginScreen
from admin_results import ResultsScreen
import sqlite3
from launch_manager import LaunchUtilities as launchU
import os
import threading
from wifi_tcp import WifiConnection

connection = sqlite3.connect('database/Vote_launched.db')
cursor = connection.cursor()
launched_instance = None

if os.path.exists('database/Vote_launched.db'):
    launched_instance = launchU().check_launched_path()
else:
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS launch(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        path TEXT,
        launch_state INTEGER
    )
    ''')
    connection.commit()
    connection.close()

Builder.load_file('UI/admin_results.kv')

class MyScreenManager(ScreenManager):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        self.add_widget(AdminLoginScreen(name='admin'))
        self.add_widget(NomineeScreen(name='nominee'))
        #self.add_widget(VotingScreen(name='voting'))
        self.add_widget(AdminPortalScreen(name = 'portal')) 
        self.add_widget(VotingInterfaceScreen(name = 'vote_interface'))
        self.add_widget(VotingLoginScreen(name = 'voting_login'))
        self.add_widget(ResultsScreen(name = 'results'))

        self.current = 'voting_login' if launched_instance else 'admin'
    

class MainApp(MDApp):
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.wifi_connection = WifiConnection() 
        if self.wifi_connection.connect_esp():
            self.wifi_connection.send_message('TRUE')
            print("WiFi connection established and listening for RFID data")
        else:
            print("Failed to establish WiFi connection with ESP8266")
        
    def build(self):
        self.sm = MyScreenManager()
        self.title = 'V-WAVE'
        self.icon = 'asserts/logo.png'
        # Initialize WiFi connection
        self.wifi_connection = WifiConnection()        
        return self.sm
            
    def switch_tab(self,screen_name,dir):
        self.sm.transition = SwapTransition()
        self.sm.current = screen_name
        
    def return_connection(self):
        return self.wifi_connection if self.wifi_connection else None
        
        
    def btn_click(self):
        admin_screen = self.sm.get_screen('admin')
        admin_screen.validate_login()
        if admin_screen.validate_login():
            self.sm.current = 'portal' if not launched_instance else 'results'
            admin_screen.clear_text()
            
    def on_stop(self):
        """Called when the app is closing"""
        if hasattr(self, 'wifi_connection'):
            self.wifi_connection.disconnect()
            print("WiFi connection closed")

if __name__ == '__main__':
    MainApp().run()