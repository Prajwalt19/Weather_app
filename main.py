import sys
import requests
import os 
from dotenv import load_dotenv
from datetime import datetime
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import Qt

class WeatherApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowIcon(QIcon("weather_logo.jpg"))
        self.setGeometry(700, 300, 500, 500)
        self.city_label = QLabel("Enter City Name: ", self)
        self.city_input = QLineEdit(self)
        self.get_weather_button = QPushButton("Get Weather", self)
        self.temperature_label = QLabel(self)
        self.emoji_label = QLabel(self)
        self.description_label = QLabel(self)
        self.day_night_label = QLabel(self)
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle("ForeCast Search")
        
        vbox = QVBoxLayout()
        vbox.addWidget(self.city_label)
        vbox.addWidget(self.city_input)
        vbox.addWidget(self.get_weather_button)
        vbox.addWidget(self.temperature_label)
        vbox.addWidget(self.emoji_label)
        vbox.addWidget(self.description_label)
        vbox.addWidget(self.day_night_label)
        
        self.setLayout(vbox)
        self.city_label.setAlignment(Qt.AlignCenter)
        self.city_input.setAlignment(Qt.AlignCenter)
        self.temperature_label.setAlignment(Qt.AlignCenter)
        self.emoji_label.setAlignment(Qt.AlignCenter)
        self.description_label.setAlignment(Qt.AlignCenter)
        self.day_night_label.setAlignment(Qt.AlignCenter)
        
        self.city_label.setObjectName("city_label")
        self.city_input.setObjectName("city_input")
        self.get_weather_button.setObjectName("get_weather_button")
        self.temperature_label.setObjectName("temperature_label")
        self.emoji_label.setObjectName("emoji_label")
        self.description_label.setObjectName("description_label")
        self.day_night_label.setObjectName("day_night_label")
        
        self.setStyleSheet('''
                           QLabel, QPushButton{
                               font-family: calibri;
                           }
                           QLabel#city_label{
                               font-size:40px;
                               font-style:italic;
                               font-weight:bold;
                           }
                           QLineEdit#city_input{
                               font-size:35px;
                               font-family:Arial;
                           }
                           QPushButton#get_weather_button{
                               font-size:35px;
                               font-weight:bold;
                           }
                           QLabel#temperature_label{
                               font-size:75px;
                           }
                           QLabel#emoji_label{
                               font-size:100px;
                               font-family: Segoe UI emoji;
                           }
                           QLabel#description_label{
                               font-size:50px;
                           }
                           QLabel#day_night_label{
                               font-size: 40px;
                           }
                           ''')
        
        self.get_weather_button.clicked.connect(self.get_weather)

    def get_weather(self):
        load_dotenv() 
        
        api_key = os.getenv("OPENWEATHER_API_KEY")
        city = self.city_input.text()
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}"
        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
        
            if data ['cod'] == 200:
                self.display_weather(data)
        except requests.exceptions.HTTPError as http_error:
            match response.status_code:
                case 400:
                    self.display_error("Bad Request:\nPlease check your input")
                case 401:
                    self.display_error("Unauthorised:\nInvalid API key")
                case 403:
                    self.display_error("Forbidden:\nAccess is Denied")
                case 404:
                    self.display_error("Not Found:\nCity not found")
                case 500:
                    self.display_error("Internal Server Error:\nPlease try again later")
                case 502:
                    self.display_error("Bad Gateway:\nInvalid response from the server")
                case 503:
                    self.display_error("Service Unavailable:\nServer is down")
                case 504:
                    self.display_error("Gateway Timeout:\nNo response from the server")
                case _:
                    self.display_error(f"HTTP error occured:\n{http_error} ")
        except requests.exceptions.ConnectionError:
            self.display_error("Connection Error:\n Check your Internet Connection")
        except requests.exceptions.Timeout:
            self.display_error("Timeout Error:\n the request Timed out")
        except requests.exceptions.TooManyRedirects:
            self.display_error("Too many Redirects:\n Check the URL")
        except requests.exceptions.RequestException as req_error:
            self.display_error(f"Request Error:\n{req_error}")

    def display_error(self, message):
        self.temperature_label.setStyleSheet("font-size:30px;")
        self.temperature_label.setText(message)
        self.emoji_label.clear()
        self.description_label.clear()
        self.day_night_label.clear()
    
    def display_weather(self, data):
        self.temperature_label.setStyleSheet("font-size:90px;")
        temperature_k = data["main"]["temp"]
        temperature_c = temperature_k - 273.15
        weather_id = data["weather"][0]["id"]
        weather_description = data["weather"][0]["description"]
        
        sunrise_time = data["sys"]["sunrise"]
        sunset_time = data["sys"]["sunset"]
        current_time = data["dt"]
        
        is_day = sunrise_time <= current_time < sunset_time
        
        self.temperature_label.setText(f"{temperature_c:.0f}°C")
        self.emoji_label.setText(self.get_weather_emoji(weather_id, is_day))
        self.description_label.setText(weather_description)
        
        
        day_night_info = self.get_day_night(is_day)
        self.day_night_label.setText(day_night_info)
        
    def get_day_night(self, is_day):
        if is_day:
            return "☀️ Day Time"
        else:
            return "🌙 Night Time"
    @staticmethod   
    def get_weather_emoji(weather_id, is_day):
        
        if 200 <= weather_id <= 232:
            return "🌩️"
        elif 300 <= weather_id <= 321:
            return "⛅" if is_day else "🌙"
        elif 500 <= weather_id <= 531:
            return "🌧️"
        elif 600 <= weather_id <= 622:
            return "🌨️"
        elif 701 <= weather_id <= 741:
            return "🌫️"
        elif weather_id == 762:
            return "🌋"
        elif weather_id == 771:
            return "💨"
        elif weather_id == 781:
            return "🌪️"
        elif weather_id == 800:
            return "☀️" if is_day else "🌙"
        elif 801 <= weather_id <= 804:
            return "☁️" if is_day else "🌙"
        else:
            return ""
            
if __name__ == "__main__":
    app = QApplication(sys.argv)
    weather_app = WeatherApp()
    weather_app.show()
    sys.exit(app.exec_())
    