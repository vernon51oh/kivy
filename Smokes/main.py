import kivy
import configparser
from kivy.logger import Logger,LOG_LEVELS
import datetime as dt
from datetime import timedelta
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
from kivy.core.window import Window
from kivy.config import Config
import os,sys

from kivy.resources import resource_add_path
is_login = False
user = ''
access = ''

# Auto-logout configuration
AUTO_LOGOUT_TIME = 600  # 10 minutes in seconds (10 * 60)
last_activity_time = time.time()

Logger.setLevel(LOG_LEVELS['debug'])
Logger.info('App started')
Logger.debug('App started debug')

config=configparser.ConfigParser()

config.read('smokes.ini')
store=config['store']['storeNumber']

# Ensure database connection is established before getting the key
try:
    otpKey = get_key()
    if otpKey:
        totp=pyotp.TOTP(otpKey)
    else:
        print("Failed to get OTP key from database")
        Logger.error("Failed to get OTP key from database")
        totp = None
except Exception as e:
    print(f"Error getting OTP key: {e}")
    Logger.error(f"Error getting OTP key: {e}")
    totp = None

unlocked = False


class CustomMDTextField(MDTextField):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.text_color_normal = (0, 0, 0, 1)  # White text color
        self.text_color_focus = (1, 1, 1, 1)

class BaseScreen(Screen):
    """Base class for all screens to handle auto-logout functionality"""
    
    def __init__(self, **kwargs):
        super(BaseScreen, self).__init__(**kwargs)
        self.bind(on_touch_down=self.reset_activity_timer)
        self.bind(on_touch_move=self.reset_activity_timer)
        self.bind(on_touch_up=self.reset_activity_timer)
    
    def reset_activity_timer(self, *args):
        """Reset the activity timer whenever user interacts with the screen"""
        global last_activity_time
        last_activity_time = time.time()
        Logger.debug(f'Activity timer reset at {dt.datetime.now()}')
        return False  # Allow event to continue propagating

class LoginScreen(FocusBehavior, BaseScreen):
   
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
        
        # Add empty widget to balance the grid
        layout.add_widget(MDLabel())
        
        # Add version label at bottom center spanning both columns
        version_text = get_version()
        self.version_label = MDLabel(
            text=version_text,
            size_hint=(2, None),  # Span both columns
            height='30dp',
            theme_text_color="Custom",
            text_color=(0, 0, 1, 1),  # Blue text
            font_size='16sp',
            halign="center"
        )
        layout.add_widget(self.version_label)
        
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
        self.add_widget(MDLabel(text='Store database is offline Please restart App and try again if Problem presist call Support!!',color=(1,0,0,1),font_size='20sp'))


class MainScreen(BaseScreen):
    now = dt.datetime.now()

    def __init__(self, **kwargs):
        super(MainScreen, self).__init__(**kwargs)
        # Auto-logout timer setup
        self.auto_logout_event = None
        
        self.layout = MDFloatLayout(size=(600, 600))
        with self.layout.canvas.before:
            Color(0.1, 0.1, 0.1, 0.2)  # Dark gray color
            self.rect = Rectangle(size=self.size, pos=self.pos)
        self.layout.bind(size=self._update_rect, pos=self._update_rect)

        # Countdown timer label (initially hidden, positioned at bottom left)
        self.countdown_label = MDLabel(
            text='',
            theme_text_color="Custom",
            text_color=(1, 0, 0, 1),  # Red text
            font_size='14sp',
            size_hint=(None, None),
            size=(200, 30),
            pos_hint={'x': 0.02, 'y': 0.02},  # Bottom left corner with small margin
            halign="left",
            opacity=0  # Start hidden
        )
        self.layout.add_widget(self.countdown_label)

        self.welcome_label = MDLabel(
            text='Welcome to Smokes!',
            size_hint=(.6, .1),
            pos_hint={'center_x': 0.68, 'y': 0.0},
            font_size='20sp'
        )
        
        # Read version from file and add to main screen
        version_text = get_version()
        self.version_label = MDLabel(
            text=version_text,
            size_hint=(.6, .1),
            pos_hint={'center_x': 0.1, 'y': 0.0},
            font_size='20sp',
            theme_text_color="Custom",
            text_color=(0, 0, 1, 1)  # Blue text
        )
        
        # These labels will be added in reset() method to ensure they persist
        self.persistent_labels = [self.welcome_label, self.version_label, self.countdown_label]

        self.layout.add_widget(self.welcome_label)
        self.layout.add_widget(self.version_label)
        self.add_widget(self.layout)

        self.logoutBtn = MDRaisedButton(
            text='Logout',
            size_hint=(.25, .10),
            pos_hint={'center_x': 0.5, 'y': 0.1}
        )
        self.logoutBtn.bind(on_press=self.logoutBtn_pressed)
        self.layout.add_widget(self.logoutBtn)

        self.enterCounts = MDRaisedButton(
            text='Enter Counts',
            size_hint=(.25, .10),
            pos_hint={'center_x': 0.5, 'y': 0.9}
        )
        self.enterCounts.bind(on_press=self.enterCounts_pressed)
        self.layout.add_widget(self.enterCounts)
        self.auditCounts = MDRaisedButton(
            text='Audit Counts',
            size_hint=(.25, .10),
            pos_hint={'center_x': 0.5, 'y': 0.75}
        )
        self.auditCounts.bind(on_press=self.auditCounts_pressed)
        self.layout.add_widget(self.auditCounts)
        self.syncToHostbtn = MDRaisedButton(
            text='Sync to Host',
            size_hint=(.25, .10),
            pos_hint={'center_x': 0.5, 'y': 0.6}
        )
        self.syncToHostbtn.bind(on_press=self.syncToHost_pressed)
        self.layout.add_widget(self.syncToHostbtn)
        self.otpBtn = MDRaisedButton(
            text='Submit Code',
            size_hint=(.25, .10),
            pos_hint={'center_x': 0.5, 'y':-.5}
        )
        self.otpBtn.bind(on_press=self.otpBtn_pressed)
        self.otpCode = CustomMDTextField(
            multiline=False,
            input_filter='int',
            size_hint=(.25, .10),
            pos_hint={'center_x': 0.5, 'y': 0.9},
            mode="fill",
            line_color_focus=(0, 1, 0, 1),  # Green line when focused
            line_color_normal=(0, 0, 1, 1),  # Blue line when not focused
        )
        self.otpCode.fill_color = (0.9, 0.9, 0.9, 1)  # Light gray background color
        self.otpCode.fill_color_focus = (0, 0, 1, 1)
        self.otpCode.fill_color_normal = (0.9, 0.9, 0.9, 1)
        self.otpCode.bind(on_text_validate=self.on_enter_otp)
        self.layout.add_widget(self.otpBtn)
        self.layout.add_widget(self.otpCode)

        self.auditOtpBtn = MDRaisedButton(
            text='Submit Code',
            size_hint=(.25, .10),
            pos_hint={'center_x': 0.5, 'y': 0.79}
        )
        self.auditOtpBtn.bind(on_press=self.otpBtn_audit_pressed)


        self.auditOtpCode = CustomMDTextField(
            multiline=False,
            input_filter='int',
            size_hint=(.25, .10),
            pos_hint={'center_x': 0.5, 'y': 0.9},
            mode="fill",
            line_color_focus=(0, 1, 0, 1),  # Green line when focused
            line_color_normal=(0, 0, 1, 1),  # Blue line when not focused
        )
        self.auditOtpCode.fill_color = (0.9, 0.9, 0.9, 1)  # Light gray background color
        self.auditOtpCode.fill_color_focus = (0, 0, 1, 1)
        self.auditOtpCode.fill_color_normal = (0.9, 0.9, 0.9, 1)
        self.auditOtpCode.bind(on_text_validate=self.on_enter_audit_otp)
        self.layout.add_widget(self.auditOtpBtn)
        self.layout.add_widget(self.auditOtpCode)
        self.spinner = MDSpinner(
            size_hint=(None, None),
            size=(46, 46),
            pos_hint={'center_x': 0.5, 'center_y': .5},
            active=False
        )

    def reset(self):
        """Reset logic and variables for MainScreen."""
        global access
        accessNumber = int(access)
        print('Access:', accessNumber)
        if accessNumber>= 5:
            self.auditCounts.disabled = False
            self.auditCounts.text = 'Audit Counts'
            self.auditCounts.md_bg_color = (0, 1, 0, 1)
            self.auditCounts.text_color = (0, 0, 0, 1)  # Black text color
            self.syncToHostbtn.disabled = False
            self.syncToHostbtn.text = 'Sync to Host'
            self.syncToHostbtn.md_bg_color = (0, 0, 1, 1)
            self.syncToHostbtn.text_color = (1, 1, 1, 1)
           
           
        else:
            self.auditCounts.disabled = True
            self.auditCounts.text = 'Audit Counts (Access Denied)'
            self.auditCounts.md_bg_color = (1, 0, 0, 1)  # Red background color
            self.syncToHostbtn.disabled = True
            self.syncToHostbtn.text = 'Sync to Host (Access Denied)'
            self.syncToHostbtn.md_bg_color = (0, 0, 1, 1)  # Red background color
        global unlocked
        calculations = Calculations(store)
        self.last_count_date = calculations.get_last_count_date()
        self.current_date = dt.datetime.now().date()
        print('Last count date:', self.last_count_date)
        print('Current date:', self.current_date)
        print('Unlocked:', unlocked)
        self.yesterday = self.current_date - timedelta(days=1)

        # Clear layout but preserve persistent labels
        self.layout.clear_widgets()
        
        # Always add persistent labels first
        for label in self.persistent_labels:
            self.layout.add_widget(label)

        # Reset UI and logic based on the unlocked value
        if self.last_count_date < self.current_date and unlocked is False and self.last_count_date != self.yesterday:
            self.layout.add_widget(MDLabel(text='Last count was on: {}'.format(self.last_count_date), color=(1, 0, 0, 1), font_size='40sp', pos_hint={'center_x': 0.87, 'y': -.1}, theme_text_color="Custom",text_color=(1, 0, 0, 1)))
            self.layout.add_widget(MDLabel(text='Current Business day is {}'.format(self.current_date), color=(0, 1, 0, 1), font_size='40sp', pos_hint={'center_x': 0.85, 'y': -.15}, theme_text_color="Custom",text_color=(0, 0, 1, 1)))
            self.layout.add_widget(MDLabel(
                text='Last count was on: {}'.format(self.last_count_date),
                theme_text_color="Custom",
                text_color=(1, 0, 0, 1),
                font_size='20sp',
                pos_hint={'center_x': 0.5, 'y': 0.8},
            ))
            self.layout.add_widget(MDLabel(text='System has detected that previous days counts are missing and is LOCKED', theme_text_color="Custom",text_color=(1, 0, 0, 1), font_size='20sp', pos_hint={'center_x': 0.7, 'y': 0.16}))
            self.layout.add_widget(MDLabel(text='Contact your DM for  instructions and to unlock system ', theme_text_color="Custom",text_color=(1, 0, 0, 1), font_size='20sp', pos_hint={'center_x': 0.8, 'y': 0.125}))
            self.layout.add_widget(MDLabel(text='Please enter the authorization code to unlock system ', theme_text_color="Custom",text_color=(1, 0, 0, 1), font_size='20sp', pos_hint={'center_x': 0.76, 'y': 0.25}))
            self.otpCode.focus = True
            self.layout.add_widget(self.otpBtn)
            self.layout.add_widget(self.otpCode)
            self.layout.add_widget(self.spinner)
        else:
            self.layout.add_widget(self.enterCounts)
            self.layout.add_widget(self.auditCounts)
            self.layout.add_widget(self.syncToHostbtn)
            self.layout.add_widget(MDLabel(text='Current Business day is {}'.format(self.last_count_date),theme_text_color="Custom", text_color=(0, 0, 1, 1), font_size='20sp', pos_hint={'center_x': 0.85, 'y': -0.1}))
            self.layout.add_widget(MDLabel(text='Last count was on: {}'.format(self.last_count_date), theme_text_color="Custom", text_color=(1, 0, 0, 1), font_size='20sp', pos_hint={'center_x': 0.85, 'y': -0.15}))
            self.enterCounts.focus = True
            self.layout.add_widget(self.spinner)
    def on_pre_enter(self):
        """Start auto-logout timer when entering the main screen"""
        super().on_pre_enter() if hasattr(super(), 'on_pre_enter') else None
        self.reset()
        self.start_auto_logout_timer()
    
    def on_pre_leave(self):
        """Stop auto-logout timer when leaving the main screen"""
        self.stop_auto_logout_timer()
    
    def start_auto_logout_timer(self):
        """Start the auto-logout timer"""
        global last_activity_time
        last_activity_time = time.time()
        self.countdown_label.text = ''
        self.countdown_label.opacity = 0  # Hide the countdown initially
        
        if self.auto_logout_event:
            self.auto_logout_event.cancel()
        
        # Schedule periodic check every second
        self.auto_logout_event = Clock.schedule_interval(self.check_auto_logout, 1.0)
        Logger.info('Auto-logout timer started')
    
    def stop_auto_logout_timer(self):
        """Stop the auto-logout timer"""
        if self.auto_logout_event:
            self.auto_logout_event.cancel()
            self.auto_logout_event = None
        self.countdown_label.text = ''
        self.countdown_label.opacity = 0  # Hide the countdown
        Logger.info('Auto-logout timer stopped')
    
    def check_auto_logout(self, dt):
        """Check if it's time to auto-logout"""
        global last_activity_time, is_login, user, access
        
        current_time = time.time()
        time_since_activity = current_time - last_activity_time
        time_remaining = AUTO_LOGOUT_TIME - time_since_activity
        
        # Show countdown when 60 seconds or less remaining
        if time_remaining <= 60 and time_remaining > 0:
            minutes = int(time_remaining // 60)
            seconds = int(time_remaining % 60)
            self.countdown_label.text = f'Auto-logout: {minutes:02d}:{seconds:02d}'
            self.countdown_label.opacity = 1  # Show the countdown
            
            # Add blinking effect when less than 10 seconds
            if time_remaining <= 10:
                # Blink by changing opacity
                blink_opacity = 1 if int(time_remaining * 2) % 2 else 0.3
                self.countdown_label.opacity = blink_opacity
                
        elif time_remaining <= 0:
            # Time to logout
            Logger.info(f'Auto-logout triggered for user {user} after {AUTO_LOGOUT_TIME} seconds of inactivity')
            self.perform_auto_logout()
            return False  # Stop the timer
        else:
            # Hide countdown when more than 60 seconds remain
            self.countdown_label.text = ''
            self.countdown_label.opacity = 0
        
        return True  # Continue the timer
    
    def perform_auto_logout(self):
        """Perform the auto-logout"""
        global is_login, user, access
        
        Logger.info(f'Auto-logout: User {user} logged out due to inactivity')
        
        # Reset global variables
        is_login = False
        user = ''
        access = ''
        
        # Stop the timer
        self.stop_auto_logout_timer()
        
        # Show logout message
        self.layout.clear_widgets()
        logout_label = MDLabel(
            text='Session expired due to inactivity.\nPlease log in again.',
            theme_text_color="Custom",
            text_color=(1, 0, 0, 1),  # Red text
            font_size='20sp',
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
            halign="center"
        )
        self.layout.add_widget(logout_label)
        
        # Auto-redirect to login after 3 seconds
        Clock.schedule_once(lambda dt: setattr(self.manager, 'current', 'login'), 3.0)

    def logoutBtn_pressed(self, instance):
        """Manual logout - stop timer and go to login"""
        self.stop_auto_logout_timer()
        global is_login, user, access
        is_login = False
        user = ''
        access = ''
        Logger.info('Manual logout performed')
        self.manager.current = 'login'

    def reset_activity_timer(self, *args):
        """Override to also restart the auto-logout timer"""
        result = super().reset_activity_timer(*args)
        # If we're on the main screen and logged in, ensure timer is running
        if hasattr(self, 'auto_logout_event') and self.manager.current == 'menu':
            self.start_auto_logout_timer()
        return result

    def syncToHost_pressed(self, instance):
        Logger.debug('starting Spiner')
        self.spinner.active = True

        # Run the sync task asynchronously
        Thread(target=self.run_sync_task).start()

    def run_sync_task(self, *args):
        sync = UpdateSmokes(store)
        message = sync.SyncToHost()

        # Remove the spinner after the task completes
        
        Clock.schedule_once(lambda dt: setattr(self.spinner, 'active', False), 0)

        Clock.schedule_once(lambda dt: self.display_sync_message(message), 0)

    def display_sync_message(self, message):
        message=''
        if message is True:
            message = 'Sync to Host was successful'
        else:
            message = 'Sync to Host was not successful'

        self.syncMessage = MDLabel(
            text=message,
            theme_text_color="Custom",
            text_color=(1, 0, 0, 1),
            font_size='20sp',
            pos_hint={'center_x': 0.5, 'y': 0.2}
        )
        self.layout.add_widget(self.syncMessage)
    def enterCounts_pressed(self, instance):
            self.manager.current = 'enterCounts'

    def on_enter_otp(self, instance):
        self.otpBtn_pressed(self)

    def on_enter_audit_otp(self, instance):
        self.otpBtn_audit_pressed(self)

    def otpBtn_pressed(self, instance):
        otpValue = self.otpCode.text
        print('OTP:', otpValue)
        if totp.verify(otpValue):
            global unlocked
            unlocked = True
            self.reset()
        else:
            self.layout.add_widget(MDLabel(
                text='Invalid OTP',
                theme_text_color="Custom",
                text_color=(1, 0, 0, 1),
                font_size='20sp',
                pos_hint={'center_x': 0.5, 'y': 0.7}
                ))
    def otpBtn_audit_pressed(self, instance):
        otpValue = self.auditOtpCode.text
        print('OTP:', otpValue)
        
        if totp.verify(otpValue):
            # If OTP is valid, navigate to the 'auditCounts' screen
            self.manager.current = 'auditCounts'
        else:
            # Clear all widgets from the layout
            self.layout.clear_widgets()

            # Add a label to indicate the OTP is invalid
            invalid_label = MDLabel(
                text='Invalid Code Pleaese try again',
                theme_text_color="Custom",
                text_color=(1, 0, 0, 1),  # Red text color
                font_size='20sp',
                pos_hint={'center_x': 0.87, 'y': 0.2}  # Adjust position as needed
            )
            self.layout.add_widget(invalid_label)

            # Re-add the OTP input field and button
            self.auditOtpCode.text = ''  # Clear the OTP input field
            self.auditOtpCode.focus = True  # Set focus to the OTP input field
            self.layout.add_widget(self.auditOtpCode)
            self.layout.add_widget(self.auditOtpBtn)
                    
    def auditCounts_pressed(self, instance):
        self.layout.clear_widgets()
        self.code=(MDLabel(text='Enter Authorization code to access Audit Counts', theme_text_color="Custom", text_color=(1, 0, 0, 1), font_size='20sp', pos_hint={'center_x': 0.8, 'y': 0.2}))
        self.layout.add_widget(self.code)
        self.auditOtpCode.focus = True
        self.layout.add_widget(self.auditOtpBtn)
        self.layout.add_widget(self.auditOtpCode)
        

    def _update_rect(self, instance, value):
        self.rect.size = instance.size
        self.rect.pos = instance.pos

class CustomCheckBox(CheckBox):
    def __init__(self, **kwargs):   
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(0.1, 0.1, 0.1, 0.2)  # Dark gray color
            self.rect = Rectangle(
                size=(self.size[0] * 0.8, self.size[1] * 0.8),  # 80% of the layout size
                pos=(self.pos[0] + self.size[0] * 0.1, self.pos[1] + self.size[1] * 0.1)  # Centered with padding
            )
        self.bind(size=self._update_rect, pos=self._update_rect)
    def update_outline(self, *args):
        # Update the outline rectangle to match the checkbox's position and size
        self.outline.rectangle = (self.x, self.y, self.width, self.height)      

    def _update_rect(self, instance, value):
        self.rect.size = instance.size
        self.rect.pos = instance.pos    
class EnterCounts(BaseScreen):
    def __init__(self, **kwargs):
        super(EnterCounts, self).__init__(**kwargs)
        self.businessDay = None
        self.layout = MDGridLayout(cols=2, row_force_default=True, row_default_height=50, spacing=20, padding=20)
        with self.layout.canvas.before:
            Color(0.1, 0.1, 0.1, 0.2)  # Dark gray color
            self.rect = Rectangle(size=self.size, pos=self.pos)
        self.layout.bind(size=self._update_rect, pos=self._update_rect)
        self.counts =CustomMDTextField(multiline=False,input_filter='int',mode="fill")
        self.counts.bind(on_text_validate=self.on_enter_counts)
        self.counts.fill_color=(0.9, 0.9, 0.9, 1)  # Light gray background color
        self.counts.fill_color_focus=(0,0,1,1)
        self.counts.fill_color_normal=(0.9, 0.9, 0.9, 1)# Light gray background color
        self.counts.bind(on_text_validate=self.on_enter_counts)
        self.counts.bind(text=self.enforce_character_limit)
        self.shift = CustomMDTextField(multiline=False,input_filter=self.shift_filter,mode="fill",max_text_length=1,
            line_color_focus=(0, 1, 0, 1),  # Green line when focused
            line_color_normal=(0, 0, 1, 1),  # Blue line when not focused
            )
        self.shift.fill_color=(0.9, 0.9, 0.9, 1)  # Light gray background color
        self.shift.fill_color_focus=(0,0,1,1)
        self.shift.fill_color_normal=(0.9, 0.9, 0.9, 1)
        self.shift.bind(on_text_validate=self.on_enter_shift)
        self.shift.bind(text=self.enforce_character_limit)
        self.comments = CustomMDTextField(multiline=True,mode="fill",max_text_length=150,
            line_color_focus=(0, 1, 0, 1),  # Green line when focused
            line_color_normal=(0, 0, 1, 1),  # Blue line when not focused
            )
        self.comments.fill_color=(0.9, 0.9, 0.9, 1)  # Light gray background color
        self.comments.fill_color_focus=(0,0,1,1)
        self.comments.fill_color_normal=(0.9, 0.9, 0.9, 1)
        self.comments.bind(on_text_validate=self.on_enter_counts)
        self.comments.bind(text=self.enforce_character_limit) 
        self.btn1 = MDRaisedButton(text='Submit')
        self.btn1.bind(on_press=self.btn_pressed)
        self.btn2 = MDRaisedButton(text='Main Menu')
        self.btn2.bind(on_press=self.btn2_pressed)
        self.add_widget(self.layout)  
        # self.switch = MDSwitch(     ******REMOVED NO LONGER NEEDED CODE LEFT FOR REFRENCE
        #     active=False,
        #     icon_active='check',
        #     icon_inactive='close',
        #     icon_active_color=(0, 0, 1, 1),
        #     icon_inactive_color=(1, 1, 1, 1),
        #     track_color_active=(0, 0, 1, 1),
        #     track_color_inactive=(1, 0, 0, 1),
        #     thumb_color_active=(0, 1, 0, 1),
        #     thumb_color_inactive=(0, 0, 1, 1))
            
      
        
        

    def reset(self):
        
        self.layout.clear_widgets()
        self.layout.add_widget(MDLabel(text='Enter Counts'))
        self.layout.add_widget(self.counts)
        self.layout.add_widget(MDLabel(text='Enter Shift 1 - 4'))
        self.layout.add_widget(self.shift)
        self.layout.add_widget(MDLabel(text='Enter Comments'))
        self.layout.add_widget(self.comments)
        calculations = Calculations(store)
        self.last_count=calculations.get_last_count()
        # if self.last_count[0][3] >= 1:
        #     self.layout.add_widget(MDLabel(text="Include today's Truck In Count? ",))
        #     self.layout.add_widget(self.switch)
        # else:
        #     self.switch.active=False
        self.layout.add_widget(self.btn1)
        self.layout.add_widget(MDLabel())
        self.layout.add_widget(self.btn2, index=0)
      
        self.last_count_date = calculations.get_last_count_date()
        self.current_date = dt.datetime.now().date()
        print('Last count date:', self.last_count_date)
        print('Current date:', self.current_date)
        
        if self.last_count_date < self.current_date:
            self.nextDay = self.last_count_date + timedelta(days=1)
            self.bussinessDay = self.nextDay
            self.countday=(MDLabel(text='Entering Counts for : {}'.format(self.nextDay), theme_text_color="Custom", text_color=(1, 0, 0, 1),halign="center"))
            self.remove_widget(self.countday)
            self.layout.add_widget(self.countday)
        else :
            
            self.countday=(MDLabel(text='Entering Counts for : {}'.format(self.current_date), theme_text_color="Custom", text_color=(0, 0, 1, 1),halign="center"))            
            
            self.remove_widget(self.countday)
            self.layout.add_widget(self.countday)
            self.bussinessDay = self.current_date
        self.counts.focus = True

    def shift_filter(self, value, from_undo):
        if value.isdigit():
            value=int(value)
            print(value)
            print(type(value))
            
        if value in (1, 2,3,4):
            return str(value)
            
        return ''
    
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
        

    def on_enter_counts(self, instance):
        self.shift.focus = True
    def on_enter_shift(self, instance):
       self.comments.focus = True
    def on_enter_comments(self, instance):  
        self.btn_pressed(self)
    def btn_pressed(self, instance):
        
        print('Counts:', self.counts.text)
        print('Shift:', self.shift.text)
        print('BusinessDay:',self.bussinessDay)
        print('Comments:', self.comments.text)
        print('User:', user)
        print('Access:', access)
        now = dt.datetime.now()
        # print('Switch',self.switch.active)
        
        # Create UpdateSmokes instance
        update = UpdateSmokes(store)
        
        # Perform the insert operation and capture the over/short value
        overshort_result = update.InsertCounts(self.counts.text, self.bussinessDay,self.shift.text, self.last_count[0][5],self.comments.text,user)
        print('Over/Short Result:', overshort_result)
        # Check if there's an over/short (non-zero value)
        if overshort_result != 0:
            # Store the over/short information for the next screen
            self.manager.get_screen('overshort').set_overshort_data(
                overshort_result, 
                self.counts.text, 
                self.bussinessDay, 
                self.shift.text
            )
            self.manager.current = 'overshort'
# TODO: Send out alerts if over/short value is over or under set limits will need to set the limits in ini file 

        else:
            # Normal flow - no over/short detected
            Logger.info(f'Counts entered: {self.counts.text} for shift {self.shift.text} by user {user} @ {now}')
            if self.current_date == self.bussinessDay:
                Logger.info(f'Counts entered for {self.current_date}')
                self.manager.current = 'menu'
            else:
                Logger.info(f'Counts entered for {self.bussinessDay}')
                self.manager.current = 'menu'
        
        self.counts.text = ''
        self.shift.text = ''
        self.comments.text = ''

    def btn2_pressed(self, instance):
        self.manager.current = 'menu'

    
    def on_pre_enter(self):
        
        self.reset()
        Clock.schedule_once(self.set_focus, 0.1)  # Delay to ensure the screen is fully loaded

    def _update_rect(self, instance, value):
        self.rect.size = instance.size
        self.rect.pos = instance.pos

    def set_focus(self, *args):
        self.counts.focus = True

    
                    
    
class AuditCounts(BaseScreen):
    def __init__(self, **kwargs):
        super(AuditCounts, self).__init__(**kwargs)
        self.businessDay = None
        self.layout = MDGridLayout(cols=2, row_force_default=True, row_default_height=50, spacing=20, padding=20)
        with self.layout.canvas.before:
            Color(0.1, 0.1, 0.1, 0.2)  # Dark gray color
            self.rect = Rectangle(size=self.size, pos=self.pos)
        self.layout.bind(size=self._update_rect, pos=self._update_rect)
        self.counts =CustomMDTextField(multiline=False,input_filter='int',mode="fill")
        self.counts.bind(on_text_validate=self.on_enter_counts)
        self.counts.fill_color=(0.9, 0.9, 0.9, 1)  # Light gray background color
        self.counts.fill_color_focus=(0,0,1,1)
        self.counts.fill_color_normal=(0.9, 0.9, 0.9, 1)# Light gray background color
        self.counts.bind(on_text_validate=self.on_enter_counts)
        self.counts.bind(text=self.enforce_character_limit)
       
        self.comments = CustomMDTextField(multiline=True,mode="fill",max_text_length=150,
            line_color_focus=(0, 1, 0, 1),  # Green line when focused
            line_color_normal=(0, 0, 1, 1),  # Blue line when not focused
            )
        self.comments.fill_color=(0.9, 0.9, 0.9, 1)  # Light gray background color
        self.comments.fill_color_focus=(0,0,1,1)
        self.comments.fill_color_normal=(0.9, 0.9, 0.9, 1)
        self.comments.bind(on_text_validate=self.on_enter_counts)
        self.comments.bind(text=self.enforce_character_limit) 
        self.btn1 = MDRaisedButton(text='Submit')
        self.btn1.bind(on_press=self.btn_pressed)
        self.btn2 = MDRaisedButton(text='Main Menu')
        self.btn2.bind(on_press=self.btn2_pressed)
        self.add_widget(self.layout)
        
        

    def reset(self):
        
        self.layout.clear_widgets()
        self.layout.add_widget(MDLabel(text='Enter Audit Counts'))
        self.layout.add_widget(self.counts)
        
        self.layout.add_widget(MDLabel(text='Enter Comments'))
        self.layout.add_widget(self.comments)
        self.layout.add_widget(self.btn1)
        self.layout.add_widget(MDLabel())
        self.layout.add_widget(self.btn2, index=0)
        calculations = Calculations(store)
        self.last_count_date = calculations.get_last_count_date()
        self.current_date = dt.datetime.now().date()
        print('Last count date:', self.last_count_date)
        print('Current date:', self.current_date)
        self.last_count=calculations.get_last_count()
        if self.last_count_date < self.current_date:
            self.nextDay = self.last_count_date + timedelta(days=1)
            self.bussinessDay = self.nextDay
            self.add_widget(MDLabel(text='Entering Audit Counts for : {}'.format(self.nextDay), theme_text_color="Custom", text_color=(1, 0, 0, 1),halign="center"))
        else :
            self.add_widget(MDLabel(text='Entering  Audit Counts for : {}'.format(self.current_date), theme_text_color="Custom", text_color=(0, 0, 1, 1),halign="center"))            
            self.bussinessDay = self.current_date
        self.counts.focus = True

    def shift_filter(self, value, from_undo):
        value=int(value)
        print(value)
        print(type(value))
        
        if value in (1, 2,3,4):
            return str(value)
            
        return ''
    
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
        
        

    def on_enter_counts(self, instance):
        self.comments.focus= True
    
    def on_enter_comments(self, instance):  
        self.btn_pressed(self)
    def btn_pressed(self, instance):
        
        print('Counts:', self.counts.text)
       
        print('BusinessDay:',self.bussinessDay)
        print('Comments:', self.comments.text)
        print('User:', user)
        print('Access:', access)
        now = dt.datetime.now()
        update=UpdateSmokes(store)
        update.setAuditCounts(self.counts.text, self.bussinessDay, self.last_count[0][5],self.comments.text,user)
                           
        Logger.info(f'Counts entered: {self.counts.text}  by user {user} @ {now}')
        if self.current_date == self.bussinessDay:
            Logger.info(f'Counts entered for {self.current_date}')
            self.manager.current = 'menu'
        else:
            Logger.info(f'Counts entered for {self.bussinessDay}')
            self.manager.current = 'menu'
        self.counts.text = ''
    
        self.comments.text = ''

    def btn2_pressed(self, instance):
        self.manager.current = 'menu'

    
    def on_pre_enter(self):
        
        self.reset()
        Clock.schedule_once(self.set_focus, 0.1)  # Delay to ensure the screen is fully loaded

    def _update_rect(self, instance, value):
        self.rect.size = instance.size
        self.rect.pos = instance.pos

    def set_focus(self, *args):
        self.counts.focus = True




class OverShortScreen(BaseScreen):
    def __init__(self, **kwargs):
        super(OverShortScreen, self).__init__(**kwargs)
        self.layout = MDFloatLayout()
        
        # Create canvas for background color that can be changed dynamically
        with self.layout.canvas.before:
            self.bg_color = Color(0.1, 0.1, 0.1, 0.2)  # Default dark gray
            self.rect = Rectangle(size=self.size, pos=self.pos)
        self.layout.bind(size=self._update_rect, pos=self._update_rect)
        
        # Title
        self.title_label = MDLabel(
            text='Over/Short Detected',
            theme_text_color="Custom",
            text_color=(1, 1, 1, 1),  # White text for better contrast
            font_size='24sp',
            size_hint=(1, None),
            height='40dp',
            pos_hint={'center_x': 0.5, 'y': 0.8},
            halign="center"
        )
        self.layout.add_widget(self.title_label)
        
        # Over/Short amount
        self.overshort_label = MDLabel(
            text='Processing...',
            theme_text_color="Custom",
            text_color=(1, 1, 1, 1),  # White text for better contrast
            font_size='20sp',
            size_hint=(1, None),
            height='30dp',
            pos_hint={'center_x': 0.5, 'y': 0.65},
            halign="center"
        )
        self.layout.add_widget(self.overshort_label)
        
        # Count entered
        self.count_label = MDLabel(
            text='',
            theme_text_color="Custom",
            text_color=(1, 1, 1, 1),  # White text for better contrast
            font_size='18sp',
            size_hint=(1, None),
            height='30dp',
            pos_hint={'center_x': 0.5, 'y': 0.55},
            halign="center"
        )
        self.layout.add_widget(self.count_label)
        
        # Business day
        self.date_label = MDLabel(
            text='',
            theme_text_color="Custom",
            text_color=(1, 1, 1, 1),  # White text for better contrast
            font_size='18sp',
            size_hint=(1, None),
            height='30dp',
            pos_hint={'center_x': 0.5, 'y': 0.45},
            halign="center"
        )
        self.layout.add_widget(self.date_label)
        
        # Shift
        self.shift_label = MDLabel(
            text='',
            theme_text_color="Custom",
            text_color=(1, 1, 1, 1),  # White text for better contrast
            font_size='18sp',
            size_hint=(1, None),
            height='30dp',
            pos_hint={'center_x': 0.5, 'y': 0.35},
            halign="center"
        )
        self.layout.add_widget(self.shift_label)
        
        # Warning message
        self.warning_label = MDLabel(
            text='Please verify your count and contact your manager if necessary.',
            theme_text_color="Custom",
            text_color=(1, 1, 0, 1),  # Yellow text for warning
            font_size='16sp',
            size_hint=(1, None),
            height='30dp',
            pos_hint={'center_x': 0.5, 'y': 0.2},
            halign="center"
        )
        self.layout.add_widget(self.warning_label)
        
        # Continue button
        self.continue_btn = MDRaisedButton(
            text='Continue to Main Menu',
            size_hint=(0.4, 0.08),
            pos_hint={'center_x': 0.5, 'y': 0.05},
            md_bg_color=(0, 1, 0, 1),  # Green background
            text_color=(0, 0, 0, 1)   # Black text
        )
        self.continue_btn.bind(on_press=self.continue_pressed)
        self.layout.add_widget(self.continue_btn)
        
        self.add_widget(self.layout)
    
    def on_pre_enter(self):
        """Called when the screen is about to be entered"""
        print('OverShortScreen: on_pre_enter called')
        # Force a refresh of all labels
        Clock.schedule_once(self.refresh_display, 0.1)
    
    def refresh_display(self, dt):
        """Force refresh of all display elements"""
        self.layout.canvas.ask_update()
        for widget in self.layout.children:
            if hasattr(widget, 'canvas'):
                widget.canvas.ask_update()
    
    def set_overshort_data(self, overshort_amount, count_entered, business_day, shift):
        """Set the over/short data to display"""
        print('Setting over/short data:', overshort_amount, count_entered, business_day, shift)
        
        # Ensure overshort_amount is treated as an integer
        try:
            overshort_amount = int(overshort_amount)
        except (ValueError, TypeError):
            overshort_amount = 0
        
        # Set background color and display based on overshort_amount
        if overshort_amount > 0:
            # OVERAGE - Blue background
            self.bg_color.rgba = (0, 0, 1, 0.8)  # Blue background with transparency
            self.overshort_label.text = f'OVERAGE: +{overshort_amount} packs'
            self.overshort_label.text_color = (1, 1, 1, 1)  # White text
            self.title_label.text = 'Overage Detected'
            self.title_label.text_color = (1, 1, 1, 1)  # White title
            
        elif overshort_amount < 0:
            # SHORTAGE - Red background
            self.bg_color.rgba = (1, 0, 0, 0.8)  # Red background with transparency
            self.overshort_label.text = f'SHORTAGE: {overshort_amount} packs'  # Already negative
            self.overshort_label.text_color = (1, 1, 1, 1)  # White text
            self.title_label.text = 'Shortage Detected'
            self.title_label.text_color = (1, 1, 1, 1)  # White title
            
        else:
            # NO OVER/SHORT - Green background
            self.bg_color.rgba = (0, 1, 0, 0.8)  # Green background with transparency
            self.overshort_label.text = 'NO OVER/SHORT: Counts match expected'
            self.overshort_label.text_color = (1, 1, 1, 1)  # White text
            self.title_label.text = 'Count Verified'
            self.title_label.text_color = (1, 1, 1, 1)  # White title
        
        # Set other display information with white text for contrast
        self.count_label.text = f'Count Entered: {count_entered} packs'
        self.count_label.text_color = (1, 1, 1, 1)  # White text
        
        self.date_label.text = f'Business Day: {business_day}'
        self.date_label.text_color = (1, 1, 1, 1)  # White text
        
        self.shift_label.text = f'Shift: {shift}'
        self.shift_label.text_color = (1, 1, 1, 1)  # White text
        
        # Update warning message color for better visibility
        self.warning_label.text_color = (1, 1, 0, 1)  # Yellow for warning
        
        # Force a visual update
        self.layout.canvas.ask_update()
        
        # Debug output to verify values are set
        print(f'Background color set to: {self.bg_color.rgba}')
        print(f'Overshort label text: {self.overshort_label.text}')
        print(f'Count label text: {self.count_label.text}')
        print(f'Date label text: {self.date_label.text}')
        print(f'Shift label text: {self.shift_label.text}')
        print(f'Title label text: {self.title_label.text}')
        
        # Schedule a display refresh
        Clock.schedule_once(self.refresh_display, 0)
    
    def continue_pressed(self, instance):
        """Return to main menu"""
        self.manager.current = 'menu'
    
    def _update_rect(self, instance, value):
        self.rect.size = instance.size
        self.rect.pos = instance.pos

class SmokesApp(MDApp):
    def build(self):
        # Set window icon with proper PyInstaller handling
        icon_set = False
        icon_files = [
            'smokes_64X64.png',  # Match the exact filename in your spec
            'smokes_48x48.ico',
            'smokes.png', 
            'icon.png'
        ]
        
        def get_resource_path(relative_path):
            """Get absolute path to resource, works for dev and for PyInstaller"""
            try:
                # PyInstaller creates a temp folder and stores path in _MEIPASS
                base_path = sys._MEIPASS
            except Exception:
                base_path = os.path.abspath(".")
            return os.path.join(base_path, relative_path)
        
        try:
            # Try each icon file with proper path resolution
            for icon_file in icon_files:
                icon_path = get_resource_path(icon_file)
                if os.path.exists(icon_path):
                    Window.set_icon(icon_path)
                    Logger.info(f'Window icon set successfully: {icon_path}')
                    icon_set = True
                    break
                else:
                    Logger.info(f'Icon not found: {icon_path}')
            
            if not icon_set:
                Logger.warning('No icon file found. Searched for: ' + ', '.join(icon_files))
                # Try current directory as absolute fallback
                for icon_file in icon_files:
                    if os.path.exists(icon_file):
                        Window.set_icon(icon_file)
                        Logger.info(f'Window icon set from current dir: {icon_file}')
                        icon_set = True
                        break
                        
        except Exception as e:
            Logger.warning(f'Could not set window icon: {e}')
        
        # Set window title with version
        version = get_version()
        Window.set_title(f'Smokes Inventory System - {version}')
        Logger.info('Building app')
        
        # Rest of your existing build method...
        sm = ScreenManager()
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(MainScreen(name='menu'))
        sm.add_widget(StoreOffline(name='storeoffline'))
        sm.add_widget(EnterCounts(name='enterCounts'))
        sm.add_widget(AuditCounts(name='auditCounts'))
        sm.add_widget(OverShortScreen(name='overshort'))
        sm.username=''
        sm.is_login = False
        print(is_login)
        storedbcheck=checkStoreDb()
        print(storedbcheck)
        print('hostOnline:', hostOnline)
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
    SmokesApp().run()