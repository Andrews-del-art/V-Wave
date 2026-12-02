from kivy.uix.screenmanager import Screen,ScreenManager

from kivy.lang import Builder

from database.admin_db import manage_database

from kivymd.app import MDApp

from kivymd.uix.dialog import MDDialog

from kivymd.uix.menu import MDDropdownMenu

from kivy.metrics import dp

from kivymd.uix.snackbar import MDSnackbar

from kivymd.uix.label import MDLabel

from kivy.uix.boxlayout import BoxLayout

from kivy.properties import StringProperty, ObjectProperty, NumericProperty

from kivy.core.window import Window

from kivymd.uix.filemanager import MDFileManager

import os

from kivymd.uix.button import MDRaisedButton,MDFlatButton

import shutil

from kivymd.toast import toast

from kivy.uix.popup import Popup

from voting_database import ManageVoting as mv

import sqlite3

from process_csv import CSV_management

from launch_manager import LaunchUtilities as lu

from kivy.clock import Clock

import sys



 

Builder.load_file('UI/edit_cat_popup.kv')

Builder.load_file('UI/nominees.kv')

Builder.load_file('UI/expansionview.kv')

Builder.load_file('UI/db_name.kv')

global db_available

db_available = False



main_path = os.path.expanduser('~')#'/storage/emulated/0/'

class GetDatabaseName(BoxLayout):

    error_text = StringProperty()

    db_name = StringProperty('')



    def __init__(self, **kwargs):

        super().__init__(**kwargs)




class DeleteCatMenu(BoxLayout):

    def __init__(self, portal,**kw):

        super().__init__(**kw)

        self.portal = portal

        self.cond = False

        

    def editing_cat(self):

        self.portal = AdminPortalScreen()

        text_new = self.ids.edit_textfield.text

        print(f'{text_new} is typed')

        self.portal.edit_it(text_new)

        

    def deleting_cat(self):

        self.portal.delete_category()

        



class NomineeView(BoxLayout):

    def __init__(self, portal = None,**kw):

        super().__init__(**kw)

        self.portal_link = portal

        self.files = ObjectProperty(MDFileManager)   

        

        

        

    def click_pic(self):

        print('pic will be selected') 

        self.files = MDFileManager(

            preview = True,

            ext = ['.jpg','.png'],

            select_path = self.select_image,            

            exit_manager = self.close_manager

        )

        self.files.show(main_path)

    def register_nominee(self):

        name,age,grade,residence,hometown,aim,motto,rfid,img = self.ids.nominee_name.text,self.ids.nominee_age.text,self.ids.nominee_grade.text,self.ids.nominee_residence.text,self.ids.nominee_hometown.text,self.ids.nominee_aim.text,self.ids.nominee_motto.text,self.ids.nominee_rfid.text,self.ids.nominee_pic.source

        check_list = [name,age,grade,residence,hometown,aim,motto,rfid,img]

        count = 0

        for i in check_list:

            if i != '':

                count += 1

        print(f'count is {count}')



        if count ==9:

            if img != 'asserts/select_image.jpg':

                if not self.portal_link.db.check_cand_existence('cand_name',name):

                    try :

                        self.copied_path = shutil.copy(self.path,self.file_path)                    

                        os.rename(self.copied_path,f'asserts/included_images/{name}.jpg')

                        self.new_path = f'asserts/included_images/{name}.jpg'    
                        print(self.portal_link)                

                        db_response = self.portal_link.db.add_candidate(name,age,grade,hometown,residence,aim,motto,self.new_path,rfid,self.portal_link.category)

                        self.portal_link.bottomize_text(str(db_response))

                        self.portal_link.show_nominee_popup(0)
                        self.portal_link.load_nominees(self.portal_link.category)

                    except FileExistsError:

                        print('file will be replaced...')

                        os.replace(self.copied_path,self.copied_path)

                else:

                    self.portal_link.bottomize_text(f'{name} already exists...')

                    

                                            

                print('accurate')

                print(name,age,grade,residence,hometown,aim,motto,rfid,img)

            else:

                self.portal_link.bottomize_text('Select candidate image...')

        else:

            self.portal_link.bottomize_text('Complete all fields')

        '''self.portal_link.show_nominee_popup(0)

        self.portal_link.bottomize_text('Success!')'''

        #self.portal_link.show_nominee_popup(0)

    def select_image(self,path:str):

        toast(path)

        self.path = path

        try:

            file_name = os.path.basename(path)

            self.file_path = f'asserts/included_images/{file_name}'

            self.ids.image_icon_button.icon = 'image-check-outline'

            self.ids.nominee_pic.source = path

        except MemoryError:

            self.portal_link.bottomize_text('Free up space...')

        except os.error as e:

            self.portal_link.bottomize_text(e)

        except shutil.Error as s_e:

            self.portal_link.bottomize_text(s_e)

        self.close_manager()

        '''try:

            shutil.copy(path,'asserts/user_pics')

        except FileExistsError:

            os.replace(f'asserts/user_pics/{}/','new_name')

        if os.path.exists(renamed_path)

            self.ids.nominee_pic.source = renamed_path

        else:

            self.portal_link.bottomize_text('rename_unsuccessful..')

        self.ids.image_icon_button.icon = 'image-check-outline'

        self.close_manager()'''

        pass

    def close_manager(self):

        self.files.close()













class AdminPortalScreen(Screen):

    card = ObjectProperty()

    category = StringProperty('Select Category')

    election_name = StringProperty('N/A')

    def __init__(self, **kw):

        super().__init__(**kw)

        self.cat_list = []

        self.voteDb = None

        launchedDB = lu().check_launched_path()

        self.db = launchedDB if launchedDB else None

        self.nominees_card = NomineeCard()

        self.csv_file = None

        self.running_app = None



    def on_enter(self, *args):

        self.menu_ui = GetDatabaseName()

        self.running_app = MDApp.get_running_app()

        self.lu = lu()

        self.db_menu = MDDialog(

            title = 'Welcome to V-WAVE election management portal',

            type = 'custom',

            buttons = [

                MDRaisedButton(

                    text = 'Done',

                    on_release = self.election_menu

                )

            ],

            content_cls = self.menu_ui,

            size_hint = (.7,.5),

            auto_dismiss = False,

        )

        self.db_menu.open()

        

    def election_menu(self,instance):

        if hasattr(self,'db_menu'):

            self.db_menu.dismiss()

            self.db = manage_database(self.menu_ui.ids.database_name.text)

            if hasattr(self,'lu'):

                self.lu.register_path(self.db.db_path,0)

                self.election_name = self.menu_ui.ids.database_name.text.upper()

                self.bottomize_text('Success')

        else:

            print('attribute not exist')



    def return_db_name(self,instance,value):

        return value

    def showclass(self,state):

        self.opacity = state

        

    def load_nominees(self,category):

        cats = self.db.categorize_candidates(category) #a single list of tuples

        self.nominees_card.clear_widgets()

        self.ids.person.clear_widgets()

        for cat in cats:

            self.card = NomineeCard(

                name = cat[1],

                age = cat[2],

                nominee_image = cat[8]

            )

            self.card.bind(on_edit = lambda inst, x = cat : self.edit_nominee(x),

                      on_delete = lambda inst, x = cat :self.delete_nominee(x),

                      on_view = lambda inst, x = cat : self.nominee_info_view(x)

            )

            self.ids.person.add_widget(self.card)



    def edit_nominee(self,data):

        edit = CandidateEdit(

            cand_name  = data[1],

            cand_age = str(data[2]),

            cand_grade = data[3],

            cand_hometown = data[4],

            cand_residence = data[5],

            cand_motto = data[6],

            cand_aim = data[7],

            edit_image = data[8],

            cand_rfid_number = data[9],

            cand_category = data[10],

            category_text = data[10],

            portal = self

            

        )

        edit.bind(on_edit_info = lambda inst, y = data : self.edit_info(y,inst))



        self.popup = Popup(

            title = f"Edit {data[1]}'s details",

            title_color = (0.129, 0.588, 0.953, 1),

            size_hint = (.7,.97),

            content = edit,

            background_color = (1,1,1,1),

            background = '',



        )

        self.popup.open()

        self.bottomize_text(f'{data[1]} is gonna be edited')



    def edit_info(self,info,instance):

        self.popup.dismiss()

    

    def delete_nominee(self,data):

        self.del_dropdown = MDDialog(

            text = f"Delete {data[1]}'s info?",

            title = "Confirm delete",

            size_hint_max_x = .3,

            elevation = .15,

            widget_style = 'ios',

            type = 'alert',

            buttons = [

                MDFlatButton(

                    text = 'Delete',

                    on_release = lambda x :(self.handle_delete(data[1],1)),

                    theme_text_color = 'Custom',

                    text_color = [1,0,0,1]

                ),

            ]

        )

        self.del_dropdown.open()

    def handle_delete(self,person,state):

        if hasattr(self,'del_dropdown'):        

            self.del_dropdown.dismiss()

            if state == 1:

                self.bottomize_text(f'{person} deleted successfully')

                self.db.delete_candidate(person)

                self.select_cat(self.category)

                self.bottomize_text(f'{person} deleted successfully')

            elif state == 0:

                pass



    def nominee_info_view(self,data):

        nominee = ExpansionView(

            image = data[8],

            name = data[1],

            age = str(data[2]),

            grade = data[3],

            hometown = data[4],

            residence = data[5],

            motto = data[6],

            aim = data[7],

            rfid = data[9],

        )

        self.view_nominee = MDDialog(

            title = 'Candidate Information',

            type = 'custom',

            content_cls = nominee,

            background = data[8],

            opacity = 0

        )

        self.view_nominee.open()

    def tabulate(self):

        database_address = self.ids.vote_address.text.strip()

        category_name = self.ids.category_input.text.strip()

        db = manage_database(database_address)

        db.add_category(category_name)





    def bottomize_text(self,bottom_text,dur = 1):

        MDSnackbar(

            MDLabel(

                text= bottom_text,

                theme_text_color = 'Custom',

                text_color = [0,1,0,1],

                halign = 'center',

                valign = 'center',

            ),

            md_bg_color = [1,1,1,1],

            duration = dur,

            pos_hint = {'center_x' : 0.5},



            ).open()



    

    def clear_all_data(self):

        try:

            if os.path.exists(self.db.db_path):

                self.clear_data_menu = MDDialog(

                    title = 'Clear election database??',

                    text = f'The database file for your {self.db.db_name} will be deleted',

                    buttons = [

                        MDRaisedButton(

                            text = 'Confirm',

                            on_release = self.clear_the_data

                            )

                    ]

                )

                self.clear_data_menu.open()

                self.bottomize_text('data cleared..')

        except NameError as n:

            self.bottomize_text(n)



    def clear_the_data(self,instance):

        if hasattr(self,'clear_data_menu'):

            self.clear_data_menu.dismiss()

            self.bottomize_text('Election data deleted..')

            if self.parent:

                self.parent.current = 'admin'

                self.db.con.close()

                shutil.move(self.db.db_path,f'trash/{os.path.basename(self.db.db_path)}')

            

            



        

    def hide_smth(self,widget_id):

        widget_id = 0

        print(widget_id)

    

    def show_smth(self,widget_id):

        widget_id = 1

        print(widget_id)

    def save_category(self,category_input_name):

        cat_input = self.ids.category_input

        if cat_input.text:

            if not self.db.check_cat_existence(cat_input.text):

                self.db.add_category(category_input_name)

                print(f'{category_input_name} saved successfully...')

                self.cat_list.append(self.ids.category_input.text)

                cat_input.error = False

                cat_input.text = ''

                self.bottomize_text(f'{category_input_name} saved')

            else:

                cat_input.error = True

                cat_input.helper_text = 'Duplicate detected...'

                print('duplicate detected...')

        else:

            cat_input.error = True

            cat_input.helper_text = 'No data to save'

            print('Please enter a category name...')



    def deleting_category(self):

        global cat_dialog

        cat_dialog = MDDialog(

            type = 'custom',

            content_cls = DeleteCatMenu(portal = self),    

            size_hint = (None,None), 

            size = (dp(400),dp(900)),

            elevation = 6,

            opacity = 0.6,           

        )

        cat_dialog.open()           

    



    def delete_category(self):

        self.db.delete_category(self.category)

        print(f'{self.category}, will be deleted')

        self.bottomize_text(f'{self.category} deleted successfully...')  

        cat_dialog.dismiss()





    def select_cat(self, text):

        print(f'{text} has been selected')

        '''global cattxtfield

        cattxtfield = text

        self.ids.dropdown_widget.text = cattxtfield'''

        self.category = text

        print(self.ids.dropdown_widget.text)

        if self.category_menu:        

            self.category_menu.dismiss()

        if self.ids.dropdown_widget.text:

            self.ids.delete_button.opacity = 1

            self.ids.add_nominee_button.opacity = 1

            self.load_nominees(self.category)

        else:

            self.ids.delete_button = 0

            self.ids.add_nominee_button.opacity = 0

            

    def get_item(self):

        return self.ids.dropdown_widget.text

    def edit_it(self,text):

        text_old = self.category

        print(f'{text_old} is being changed...')

        if text:

            if not self.db.check_cat_existence(text):

                self.db.edit_category_name(text_old,text)

                self.bottomize_text(f'Categories swapped, pls reselect a category')

                setattr(self.ids.dropdown_widget,'text',text)

                print(f'{text} is supposed to be on the textfield..')

                print(f'{self.ids.dropdown_widget.text} is supposed to be on terminal')

                self.ids.delete_button.opacity = 0

                

            else:

                self.bottomize_text('duplicate detected')

        else:

            self.bottomize_text('yo type smth erh...')

        



    def update_dropdown(self):

        self.cat_list = self.db.fetch_all_categories()

        if self.cat_list:

            menu_items = []

            for cat in self.cat_list:

                item = {

                    'viewclass' :  "OneLineListItem",

                    'text': cat, 

                    'height': dp(48),

                    'on_release' : lambda x=cat: self.select_cat(x),

                }

                menu_items.append(item)

            #print(menu_items)

        else:

            menu_items = [

                {'viewclass' : 'OneLineListItem', 'text' : 'No category','on_release' : lambda : self.bottomize_text('Add a category')}

            ]



        self.category_menu  = MDDropdownMenu(

            caller = self.ids.dropdown_widget,

            items = menu_items,

            width_mult = 4,

            max_height= dp(300),

        )

        self.category_menu.open()

        self.ids.category_input.text = ''

        

    

    def make_csv_menu(self,instance):

        self.csvMenu = MDFileManager(

            ext = ['.csv'],

            select_path = self.process_csv,          

            exit_manager = self.close_csv_menu

        )                

        self.csvMenu.show(main_path)



    def process_csv(self,path):

        name,extension = os.path.splitext(path)

        if extension == '.csv' and hasattr(self,'lu'):

            self.p_csv = CSV_management(path)

            if self.p_csv.validate_csv:

                self.p_csv.read_csv_file()
                
                preparation_output = self.p_csv.prepare_voters(self.db)
                if preparation_output == True:

                    self.lu.toggle_launch_state(self.db.db_path,1)

                    if hasattr(self,'csvMenu') and hasattr(self,'launch_menu'):

                        if hasattr(self,'running_app'):

                            self.bottomize_text('Processing file...',1.8)

                            Clock.schedule_once(lambda dt: (

                                self.csvMenu.close(),

                                self.launch_menu.dismiss(),

                                self.running_app.switch_tab('admin','right'),
                                
                                restart_app()

                            ), 2)
                            self.db = None
                else:
                    self.bottomize_text(preparation_output)
            else:

                self.bottomize_text('Cannot process CSV file, check data')

        else:

            self.bottomize_text('Please pick a csv file')



        





    def close_csv_menu(self,path):

        if hasattr(self,'csvMenu'):

            self.csvMenu.close()

    def launch_vote(self):

        if self.db.prepare_launch():

            self.launch_menu = MDDialog(

            title = 'Pick a CSV file of eligible voters',

            text = f'''Make sure it consists of only two columns, voter ID and password, in the same order.

{self.election_name} will be luanched after selecting the csv file.

The app will close to prepare the launch, please restart it after some seconds...''',

            size_hint_max_x = .3,

            elevation = 1.15,

            widget_style = 'android',

            buttons = [

                MDRaisedButton(

                    text = 'Pick CSV file',

                    on_release = self.make_csv_menu,

                )

            ]

        )

            

            self.launch_menu.open()

            if hasattr(self,'csvMenu'):

                self.csvMenu.show(main_path)



        

        #toggle_launch_state(self.db.db_path,1)

        

    def show_nominee_popup(self,state):

        if state == 1:
            self.nomineepopup = Popup(

                title = 'Candidate Info',

                size_hint = (.8,.97),

                content = NomineeView(portal = self),

                opacity = 0.8,

                padding = 10,

                background = 'asserts/add_cand_background.jpg',

                title_color = (0,0,0,1)

            )        

            self.nomineepopup.open()

        elif state == 0:

            self.nomineepopup.dismiss()



    def logout(self):
        if hasattr(self,'running_app'):
            self.running_app.switch_tab('admin','left')
            if hasattr(self,'db'):
                self.db = None

        

        

class NomineeCard(BoxLayout):

    nominee_image = StringProperty()

    name = StringProperty()

    age = NumericProperty()



    def __init__(self, **kwargs):

        self.register_event_type('on_edit')

        self.register_event_type('on_delete')

        self.register_event_type('on_view')

        super().__init__(**kwargs)



    def on_edit(self):

        self.mainscreen = AdminPortalScreen()

        print('edit candidate still in progress')



    def on_delete(self):

        print('Delete candidate still in progress...')



    def on_view(self):

        print('the view will come dw...')



        

class CandidateEdit(BoxLayout):

    icon = StringProperty('arrow-up')

    edit_image = StringProperty()

    cand_name = StringProperty()

    cand_age = StringProperty()

    cand_grade = StringProperty()

    cand_residence = StringProperty()

    cand_hometown = StringProperty()

    cand_aim = StringProperty()

    cand_motto = StringProperty()

    cand_rfid_number = StringProperty()

    cand_category = StringProperty()

    category_text = StringProperty()

    def __init__(self, portal = None,**kwargs):

        super().__init__(**kwargs)

        self.register_event_type('on_edit_info')

        self.portal = portal



    def change_pic(self):

        print('pic will be selected') 

        self.opened_images = MDFileManager(

            preview = True,

            ext = ['.jpg','.png'],

            select_path = self.image_select,            

            exit_manager = self.manager_close

        )

        self.opened_images.show(main_path)

    

    def image_select(self,path):

        self.ids.candidate_image.source = path

        self.manager_close()



    def manager_close(self):

        self.opened_images.close()

        print('manager closed yorh')



    def delete_image(self,image_path):

        os.remove(image_path)

        print('image removed succesfully...')



    def on_edit_info(self):

        c_name = self.ids.candidate_name.text

        c_age = self.ids.candidate_age.text

        c_grade = self.ids.candidate_grade.text

        c_hometown = self.ids.candidate_hometown.text

        c_residence = self.ids.candidate_residence.text

        c_aim = self.ids.candidate_aim.text

        c_motto = self.ids.candidate_motto.text

        c_image = self.ids.candidate_image.source

        c_rfid = self.ids.candidate_rfid.text

        if os.path.exists(self.edit_image):

            if c_image != self.edit_image:

                c_file = shutil.copy(c_image,f'asserts/included_images/{os.path.basename(c_image)}')

                os.replace(c_file,self.edit_image)

                os.rename(self.edit_image,f'asserts/included_images/{c_name}.jpg')

                                

            else:

                os.rename(self.edit_image,f'asserts/included_images/{c_name}.jpg')

        else:

            if os.path.exists(c_image):

                c_file = shutil.copy(c_image,f'asserts/included_images/{os.path.basename(c_image)}')

                os.rename(c_file,f'asserts/included_images/{c_name}.jpg')



        edited_image = f'asserts/included_images/{c_name}.jpg'

        print(self.cand_name,c_name,c_age,c_grade,c_hometown,c_residence,c_aim,c_motto,edited_image,c_rfid,self.category_text)

        self.portal.db.edit_candidate_all(self.cand_name,c_name,c_age,c_grade,c_hometown,c_residence,c_aim,c_motto,edited_image,c_rfid,self.category_text)

        self.portal.select_cat(self.category_text)

    def open_dropdown(self):

        self.icon = 'arrow-down'

        self.dropdown_widgets = []

        cat_list = self.portal.db.fetch_all_categories()

        for category in cat_list:

            item = {

                'text' : category,

                'height' : dp(40),

                'on_release' : lambda x = category : self.select_item(x),

                'viewclass' : 'OneLineListItem'

            }

            self.dropdown_widgets.append(item)

        self.dropdown = MDDropdownMenu(

            caller = self.ids.dropdown_button,

            width_mult = 3,

            max_height = dp(200),

            items = self.dropdown_widgets

        )

        self.dropdown.open()

 

    def select_item(self,cat):

        self.category_text = cat

        self.dropdown.dismiss()

        self.icon = 'arrow-up'





def restart_app():

    try:

        python = sys.executable

        os.execl(python, python, *sys.argv)

    except Exception as e:

        print(e)





class ExpansionView(BoxLayout):

    image = StringProperty()

    name = StringProperty()

    age = StringProperty()

    grade = StringProperty()

    residence = StringProperty()

    hometown = StringProperty()

    aim = StringProperty()

    motto = StringProperty()

    rfid = StringProperty()

    

    def __init__(self, **kwargs):

        super().__init__(**kwargs)

        # Set a minimum size for the widget

        self.size_hint_y = None

        self.height = dp(300)  # Set a fixed height



#Builder.load_file('UI/admin_portal.kv')

'''class sub_app(MDApp):

    def build(self):

        Builder.load_file('UI/admin_portal.kv')

        self.sf = AdminPortalScreen()

        return self.sf



sub_app().run()'''