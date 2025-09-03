import kivy

import configparser
from kivy.logger import Logger,LOG_LEVELS
# import os
import datetime as dt
from datetime import datetime,timedelta
# from kivy.app import App
# from kivy.uix.label import Label
# from kivy.uix.gridlayout import GridLayout
# from kivy.uix.boxlayout import BoxLayout
# from kivy.uix.textinput import TextInput
# from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.graphics import Color, Rectangle,Line
from kivy.uix.screenmanager import ScreenManager, Screen
from functions import *
from kivy.uix.behaviors import FocusBehavior
from kivymd.app import MDApp
from kivymd.uix.floatlayout import MDFloatLayout
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.label import MDLabel
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.selectioncontrol import MDSwitch
from kivymd.theming import ThemeManager,ThemableBehavior
import configparser
import pyotp
import time 
from kivy.clock import Clock
from kivymd.uix.spinner import MDSpinner
from threading import Thread
from kivy.uix.checkbox import CheckBox
import os,sys

from kivy.resources import resource_add_path
is_login = False
user = ''
access = ''
Logger.setLevel(LOG_LEVELS['debug'])
Logger.info('App started')
Logger.debug('App started debug')

config=configparser.ConfigParser()

config.read('batches.ini')




class CustomMDTextField(MDTextField):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.text_color_normal = (0, 0, 0, 1)  # White text color
        self.text_color_focus = (1, 1, 1, 1)

class LoginScreen(FocusBehavior,Screen):
   
        def __init__(self, **kwargs):
            
            super(LoginScreen, self).__init__(**kwargs)
            Logger.info('Login screen initialized')
            layout = MDGridLayout(cols=2, row_force_default=True, row_default_height=50, spacing=20, padding=20)
            with layout.canvas.before:
                Color(0.1, 0.1, 0.1, 0.2)  # Dark gray color
                self.rect = Rectangle(size=self.size, pos=self.pos)
            layout.bind(size=self._update_rect, pos=self._update_rect)
          
            layout.add_widget(MDLabel(text='User Name',
                # size_hint=(.25, .10), 
                halign="center",
                theme_text_color='Primary',
                font_size='20sp'
                ))
            self.username = CustomMDTextField(multiline=False,input_filter='int',mode="fill",
                line_color_focus=(0, 1, 0, 1),  # Green line when focused
                line_color_normal=(0, 0, 1, 1),  # Blue line when not focused
                )
            
            self.username.fill_color=(0.9, 0.9, 0.9, 1)
            self.username.fill_color_focus=(0,0,1,1) 
            self.username.fill_color_normal=(0.9, 0.9, 0.9, 1)# Light gray background color
            self.username.bind(on_text_validate=self.on_enter_username)
            layout.add_widget(self.username)
            self.username.focus = True

            layout.add_widget(MDLabel(text='Password',
                
                halign="center",
                
                font_size='20sp'
                ))
            
            self.password = CustomMDTextField(password=True, multiline=False,input_filter='int', mode="fill",
                line_color_focus=(0, 1, 0, 1),  # Green line when focused
                line_color_normal=(0, 0, 1, 1),  # Blue line when not focused
                # size_hint=(.10, .5),
                # pos_hint={"center_x": 0.5, "center_y": 0.35},
                )
            self.password.fill_color=(0.9, 0.9, 0.9, 1)  # Light gray background color
           
            self.password.fill_color_focus=(0,0,1,1) 
            self.password.fill_color_normal=(0.9, 0.9, 0.9, 1)# Light gray background color
            self.password.bind(on_text_validate=self.on_enter_password)
            layout.add_widget(self.password)

            btn1 = MDRaisedButton(text='Login',
                size_hint=(0.5,None),
                
                height=50)
            btn1.bind(on_press=self.btn_pressed)
            layout.add_widget(btn1)
            self.add_widget(layout)
            
        
            

        def btn_pressed(self, instance):
            global is_login, user
            print('Username:', self.username.text, 'Password:', self.password.text)
            is_login = Login(self.username.text, self.password.text)
            user = self.username.text
            print(is_login)
            now=dt.datetime.now()
            if is_login:
                
                global access
                access = get_access(self.username.text)
                print('access:', access)

                Logger.info(f'User {self.username.text} logged in @ {now}')
                self.username.text = ''
                self.password.text = ''
                self.manager.current = 'menu'
                
            else:
                
                print('Login failed')
                Logger.error(f'Login failed for user {self.username.text} @ {now}')
                self.username.text = ''
                self.password.text = ''
                self.add_widget(MDLabel(text='Username or Password is incorrect',color=(1,0,0,1)))
                self.username.focus = True

        def on_enter_username(self, instance):
            self.password.focus = True
        def on_enter_password(self, instance):
            self.btn_pressed(self)
        def _update_rect(self, instance, value):
            self.rect.size = instance.size
            self.rect.pos = instance.pos

class StoreOffline(Screen):
    def __init__(self, **kwargs):
        super(StoreOffline, self).__init__(**kwargs)
        self.add_widget(MDLabel(text='Store database is offline Please restart App and try again if Problem presists call Support!!',color=(1,0,0,1),font_size='20sp'))

    
        
            
            

class MainScreen(Screen):
    now = datetime.now().date()

    def __init__(self, **kwargs):
        super(MainScreen, self).__init__(**kwargs)
        self.layout = MDFloatLayout(size=(600, 600))
        with self.layout.canvas.before:
            Color(0.1, 0.1, 0.1, 0.2)  # Dark gray color
            self.rect = Rectangle(size=self.size, pos=self.pos)
        self.layout.bind(size=self._update_rect, pos=self._update_rect)
        self.top_label= MDLabel(
                text='Please Choose a Batch Type {}'.format(self.now),
                theme_text_color="Custom",
                text_color=(0, 0, 1, 1),
                font_size='20sp',
                size_hint=(1, None),
                height=40,
                halign="center",
                pos_hint={'center_x': 0.5, 'top': 1}
            )
    
        self.layout.add_widget(self.top_label)   
        self.welcome_label = MDLabel(
            text='LOC Quick Batch Builder !',
            size_hint=(.6, .1),
            pos_hint={'center_x': 0.68, 'y': 0.0},
            font_size='20sp'
        )
        self.layout.add_widget(self.welcome_label)
        self.add_widget(self.layout)
        
       

        

        self.logoutBtn = MDRaisedButton(
            text='Logout',
            size_hint=(.25, .10),
            pos_hint={'center_x': 0.5, 'y': 0.2}
        )
        self.logoutBtn.bind(on_press=self.logoutBtn_pressed)
        self.layout.add_widget(self.logoutBtn)

        self.salePrice = MDRaisedButton(
            text='Sale Price',
            size_hint=(.25, .10),
            pos_hint={'center_x': 0.5, 'y': 0.8}
        )
        self.salePrice.bind(on_press=self.saleprice_pressed)
        self.layout.add_widget(self.salePrice)
        self.tprPrice = MDRaisedButton(
            text='TPR Price',
            size_hint=(.25, .10),
            pos_hint={'center_x': 0.5, 'y': 0.65}
        )
        self.tprPrice.bind(on_press=self.tprprice_pressed)
        self.layout.add_widget(self.tprPrice)
        self.storePrice = MDRaisedButton(
            text='Store Price',
            size_hint=(.25, .10),
            pos_hint={'center_x': 0.5, 'y': 0.5}
        )
        self.storePrice.bind(on_press=self.storeprice_pressed)
        self.layout.add_widget(self.storePrice)
        self.regPrice = MDRaisedButton(
            text='Reg Price',
            size_hint=(.25, .10),
            pos_hint={'center_x': 0.5, 'y':.35}
        )
        self.regPrice.bind(on_press=self.regprice_pressed)
        self.layout.add_widget(self.regPrice)
       
        
       

       
        self.spinner = MDSpinner(
            size_hint=(None, None),
            size=(46, 46),
            pos_hint={'center_x': 0.5, 'center_y': .5},
            active=False
        )

    def reset(self):
        """Reset logic and variables for MainScreen."""
        global access
        self.layout.clear_widgets()
        self.layout.add_widget(self.top_label)
        self.layout.add_widget(self.welcome_label)
        self.layout.add_widget(self.salePrice)
        self.layout.add_widget(self.tprPrice)
        self.layout.add_widget(self.storePrice)
        self.layout.add_widget(self.regPrice)
        self.layout.add_widget(self.logoutBtn)
       
       
        self.layout.add_widget(self.spinner)
    def on_pre_enter(self):
        """Reinitialize logic when the screen is about to be displayed."""
        self.reset()

    def logoutBtn_pressed(self, instance):
        self.manager.current = 'login'

  


    # def syncToHost_pressed(self, instance):
    #     Logger.debug('starting Spiner')
    #     self.spinner.active = True

    #     # Run the sync task asynchronously
    #     Thread(target=self.run_sync_task).start()

    # def run_sync_task(self, *args):
    #     sync = UpdateSmokes(store)
    #     message = sync.SyncToHost()

    #     # Remove the spinner after the task completes
        
    #     Clock.schedule_once(lambda dt: setattr(self.spinner, 'active', False), 0)

    #     Clock.schedule_once(lambda dt: self.display_sync_message(message), 0)

  
    def saleprice_pressed(self, instance):
            self.manager.current = 'salePrice'
    def tprprice_pressed(self, instance):
            self.manager.current = 'tprPrice'   
    def storeprice_pressed(self, instance):
            self.manager.current = 'storePrice'
    def regprice_pressed(self, instance):
            self.manager.current = 'regPrice'
            
    
    

           

    def _update_rect(self, instance, value):
        self.rect.size = instance.size
        self.rect.pos = instance.pos

# class CustomCheckBox(CheckBox):
#     def __init__(self, **kwargs):   
#         super().__init__(**kwargs)
#         with self.canvas.before:
#             Color(0.1, 0.1, 0.1, 0.2)  # Dark gray color
#             self.rect = Rectangle(
#                 size=(self.size[0] * 0.8, self.size[1] * 0.8),  # 80% of the layout size
#                 pos=(self.pos[0] + self.size[0] * 0.1, self.pos[1] + self.size[1] * 0.1)  # Centered with padding
#             )
#         self.bind(size=self._update_rect, pos=self._update_rect)
#     def update_outline(self, *args):
#         # Update the outline rectangle to match the checkbox's position and size
#         self.outline.rectangle = (self.x, self.y, self.width, self.height)      

#     def _update_rect(self, instance, value):
#         self.rect.size = instance.size
#         self.rect.pos = instance.pos    
class SalePrice(Screen):
    def __init__(self, **kwargs):
        super(SalePrice, self).__init__(**kwargs)
        self.businessDay = None
        self.layout = MDGridLayout(cols=2, row_force_default=True, row_default_height=50, spacing=20, padding=20)
        with self.layout.canvas.before:
            Color(0.1, 0.1, 0.1, 0.2)  # Dark gray color
            self.rect = Rectangle(size=self.size, pos=self.pos)
        self.layout.bind(size=self._update_rect, pos=self._update_rect)
        
        

    def reset(self):
        
        self.layout.clear_widgets()
        
        #  def shift_filter(self, value, from_undo):
        # if value.isdigit():
        #     value=int(value)
        #     print(value)
        #     print(type(value))
            
        # if value in (1, 2,3,4):
        #     return str(value)
            
    
    def enforce_character_limit(self, instance, value):
        print(instance,value)
        if instance == self.comments:
            # Limit the number of characters to 150
            if len(value) > 150:
                instance.text = value[:150]
        elif instance == self.counts:
            # Limit the number of characters to 4
            if len(value) > 4:
                instance.text = value[:4]
        elif instance == self.shift:
            # Limit the number of characters to 1
            if len(value) > 1:
                instance.text = value[:1]
        

    # def on_enter_counts(self, instance):
    #     self.shift.focus = True
    # def on_enter_shift(self, instance):
    #    self.comments.focus = True
    # def on_enter_comments(self, instance):  
    #     self.btn_pressed(self)
    # def btn_pressed(self, instance):
        


    def btn2_pressed(self, instance):
        self.manager.current = 'menu'

    
    def on_pre_enter(self):
        
        self.reset()
        Clock.schedule_once(self.set_focus, 0.1)  # Delay to ensure the screen is fully loaded

    def _update_rect(self, instance, value):
        self.rect.size = instance.size
        self.rect.pos = instance.pos

    def set_focus(self, *args):
        pass
        # self.counts.focus = True

    
                    
    

class BatchBuilder(MDApp):


    def build(self):
        Logger.info('Building app')
        sm = ScreenManager()
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(MainScreen(name='menu'))
        sm.add_widget(StoreOffline(name='storeoffline'))
        sm.add_widget(SalePrice(name='salePrice'))
        
        sm.username=''
        sm.is_login = False
        print(is_login)
        storedbcheck=checkStoreDb()
        print(storedbcheck)
        
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Red"
        md_bg_color=(0.1, 0.1, 0.1, 1)  # Dark gray
        if not self.is_log_in():
            if storedbcheck is False:
                sm.current = 'storeoffline'
            else:
                sm.current = 'login'
        else:
            sm.current = 'menu'
        return sm
        
    def is_log_in(self):
        print('login yes or no',is_login)
        return is_login
    
    @staticmethod
    def resource_path(relative_path):
        """ Get absolute path to resource, works for dev and for PyInstaller """
        try:
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)

if __name__ == '__main__':
    if hasattr(sys, '_MEIPASS'):
        resource_add_path((os.path.join(sys._MEIPASS, )))
   
    BatchBuilder().run()