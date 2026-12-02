from kivy.uix.screenmanager import Screen
from kivymd.toast import toast


class AdminLoginScreen(Screen):
    def validate_login(self):
        username = self.ids.username.text
        password = self.ids.password.text
        
        if username == 'AM' and password == '1234':
            print('Access Granted!')
            toast(
                text = 'Access Granted',
                background=[0,1,0,1]
            )
            return True
            
        else:
            toast(
                text = 'Access Denied',
                background=[1,0,0,1]
            )
            return False
    def clear_text(self):
        self.ids.password.text = ''
        self.ids.username.text = ''
