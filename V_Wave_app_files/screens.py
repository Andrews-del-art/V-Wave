from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
#from admin_portal import AdminPortalScreen

Builder.load_file('UI/admin_login.kv')

Builder.load_file('UI/nominee_portal.kv')
Builder.load_file('UI/voting_login.kv')
Builder.load_file('UI/admin_portal.kv')
Builder.load_file('UI/votingInterface.kv')
#Builder.load_file('UI/nominees.kv')

#class BaseScreen(Screen):
#    def switch_tab(self,screen_name):
#        MDApp.get_running_app().root.current = screen_name

class AdminLoginScreen(Screen):
    pass
'''
class NomineeCard(Screen):
    pass'''

class NomineeScreen(Screen):
    pass

class VotingInterfaceScreen(Screen):
    pass

class VotingScreen(Screen):
    pass

class AdminPortalScreen(Screen):
    pass




