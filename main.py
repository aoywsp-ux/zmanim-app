import requests
from datetime import datetime
from kivy.app import App
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.utils import get_color_from_hex

class ZmanimApp(App):
    def build(self):
        self.title = 'שעון שעות זמניות'
        Window.clearcolor = get_color_from_hex('#121212')
        
        layout = BoxLayout(orientation='vertical', padding=40, spacing=20)
        
        # תצוגת שעה רגילה
        self.time_label = Label(text="00:00:00", font_size='65sp', bold=True)
        
        # תצוגת שעה זמנית
        self.zman_box = BoxLayout(orientation='vertical')
        self.zman_title = Label(text="השעה הזמנית כעת:"[::-1], font_size='20sp', color=get_color_from_hex('#00ADB5'))
        self.zman_hour_label = Label(text="טוען...", font_size='50sp', bold=True, color=get_color_from_hex('#00FFF5'))
        
        self.zman_box.add_widget(self.zman_title)
        self.zman_box.add_widget(self.zman_hour_label)
        
        # מידע על נץ ושקיעה
        self.info_label = Label(text="מחשב נתונים..."[::-1], font_size='14sp', color=(0.7, 0.7, 0.7, 1))

        layout.add_widget(self.time_label)
        layout.add_widget(self.zman_box)
        layout.add_widget(self.info_label)
        
        Clock.schedule_interval(self.update_clock, 1)
        self.fetch_zmanim()
        return layout

    def fetch_zmanim(self):
        try:
            # זיהוי מיקום אוטומטי לפי IP
            geo = requests.get("https://ipapi.co/json/").json()
            lat, lon = geo['latitude'], geo['longitude']
            
            # משיכת זמנים מ-Hebcal
            url = f"https://www.hebcal.com/zmanim?cfg=json&latitude={lat}&longitude={lon}"
            data = requests.get(url).json()
            
            self.sunrise = datetime.fromisoformat(data['times']['sunrise'].replace('Z', '+00:00'))
            self.sunset = datetime.fromisoformat(data['times']['sunset'].replace('Z', '+00:00'))
            
            info = f"מיקום: {geo['city']} | נץ: {self.sunrise.strftime('%H:%M')} | שקיעה: {self.sunset.strftime('%H:%M')}"
            self.info_label.text = info[::-1]
        except:
            self.info_label.text = "שגיאה בחיבור לאינטרנט"[::-1]

    def update_clock(self, dt):
        now = datetime.now()
        self.time_label.text = now.strftime("%H:%M:%S")
        
        if hasattr(self, 'sunrise') and hasattr(self, 'sunset'):
            now_aware = now.replace(tzinfo=self.sunrise.tzinfo)
            if self.sunrise <= now_aware <= self.sunset:
                total_day = (self.sunset - self.sunrise).total_seconds()
                elapsed = (now_aware - self.sunrise).total_seconds()
                hour_len = total_day / 12
                current_hour = int(elapsed / hour_len) + 1
                self.zman_hour_label.text = f"שעה {current_hour}"[::-1]
            else:
                self.zman_hour_label.text = "זמן לילה"[::-1]

if __name__ == '__main__':
    ZmanimApp().run()
