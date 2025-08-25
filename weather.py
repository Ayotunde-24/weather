import sys
import requests
import geocoder
from PyQt5.QtGui import QIcon, QPalette, QBrush, QPixmap, QFont
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QLineEdit, QGridLayout
from PyQt5.QtCore import Qt

class WeatherApp(QWidget):
    def __init__(self):
        super().__init__()
        self.city_label = QLabel("Enter city name:", self)
        self.city_input = QLineEdit(self)
        self.get_weather_button = QPushButton("Get Weather", self)
        self.temperature_label = QLabel(self)
        self.emoji_label = QLabel(self)
        self.description_label = QLabel(self)
        self.forecast_layout=QGridLayout()
        

        self.initUI()
       
       
    def initUI(self):

        self.setWindowTitle("Weather App")
        self.setWindowIcon(QIcon("weather_icon.ico")) 
        palette = QPalette()
        background = QPixmap("weather_background.jpg")  
        palette.setBrush(QPalette.Window, QBrush(background.scaled(self.size(), Qt.IgnoreAspectRatio, Qt.SmoothTransformation)))
        self.setPalette(palette) 
        self.setGeometry(100, 100, 800, 600) 
        


        


        vbox = QVBoxLayout()
        vbox.addWidget(self.city_label)
        vbox.addWidget(self.city_input)
        vbox.addWidget(self.get_weather_button)
        vbox.addWidget(self.temperature_label)
        vbox.addWidget(self.emoji_label)
        vbox.addWidget(self.description_label)

        vbox.addLayout(self.forecast_layout)
        




        self.setLayout(vbox)

        self.city_label.setAlignment(Qt.AlignCenter)
        self.city_input.setAlignment(Qt.AlignCenter)
        self.temperature_label.setAlignment(Qt.AlignCenter)
        self.emoji_label.setAlignment(Qt.AlignCenter)
        self.description_label.setAlignment(Qt.AlignCenter)
       
        self.city_label.setObjectName("city_label")
        self.city_input.setObjectName("city_input")
        self.get_weather_button.setObjectName("get_weather_button")
        self.temperature_label.setObjectName("temperature_label")
        self.emoji_label.setObjectName("emoji_label")
        self.description_label.setObjectName("description_label")
        self.city_input.setPlaceholderText("Enter city name")
        
        

        self.setStyleSheet("""
            Qlabel, QpushButton{
                font-family: Arial, sans-serif;
            }
            


            QLabel#city_label {
                font-size: 40px;
                font-style: italic;
            }
            QLineEdit#city_label {
                font-size: 40px;
            }
            QLineEdit#city_input {
                font-size: 40px;
            }
            QPushButton#get_weather_button {
                font-size: 30px;
                font-weight: bold;

            }
            QLabel#temperature_label {
                font-size: 75px;
                font-weight: bold;
            }
            QLabel#emoji_label {
                font-size: 100px;
                font-family: segoe ui emoji;
            }
            QLabel#description_label {
                font-size: 50px;
            }
        """)
        self.auto_detect_city_and_fetch()

        self.get_weather_button.clicked.connect(self.get_weather)


    def auto_detect_city_and_fetch(self):
       try:
          g = geocoder.ip('me')
          if g.city:
            self.city_input.setText(g.city)
            self.get_weather()  # 💥 Auto-fetch weather
          else:
              self.city_input.setPlaceholderText("City not found")
       except Exception:
          self.city_input.setPlaceholderText("Location detection failed")

    def get_weather(self):
        api_key = "7b3b09994698970fe9a8d743f0996225"
        location = geocoder.ip('me')
        try:
            if not location.city:
                self.display_error("Couldn't detect your location.")
                return

            city = self.city_input.text().strip() or location.city
            if not city:
                self.display_error("Please enter a city name.")
                return

            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
            response = requests.get(url)
            response.raise_for_status()  # Raise an error for bad responses
            data = response.json()
            lat = data["coord"]["lat"]
            lon = data["coord"]["lon"]
            print(f"Coordinates for {city}: Latitude: {lat}, Longitude: {lon}")
            data = response.json()

            url_forecast = f"http://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={api_key}&units=metric"
            response_forecast = requests.get(url_forecast)
            response_forecast.raise_for_status()
            forecast_data = response_forecast.json()

            if forecast_data["cod"] == "200":
                self.display_forecast(forecast_data)
            else:
                self.display_error(forecast_data.get("message", "Error fetching forecast data."))


            if data["cod"] == 200:
                self.display_weather(data)
            else:
                self.display_error(data.get("message", "Error fetching weather data."))

        except requests.exceptions.HTTPError as http_error:
            match response.status_code:
                case 400:
                    self.display_error("Bad Request\nPlease check the city name.")
                case 401:
                    self.display_error("Unauthorized\nPlease check your API key.")
                case 403:
                    self.display_error("Forbidden\nAccess denied.")
                case 404:
                    self.display_error("Not Found\nPlease check the city name.")
                case 500:
                    self.display_error("Server Error\nPlease try again later.")
                case 502:
                    self.display_error("Bad Gateway\nPlease try again later.")
                case 503:
                    self.display_error("Service Unavailable\nServer is down.")
                case 504:
                    self.display_error("Gateway Timeout\nNo response from the server.")
                case _:
                    self.display_error(f"HTTP Error occurred\n{http_error}")

        except requests.exceptions.ConnectionError:
            self.display_error("Connection Error\nPlease check your internet connection.")
        except requests.exceptions.Timeout:
            self.display_error("Timeout Error\nThe request timed out.")
        except requests.exceptions.TooManyRedirects:
            self.display_error("Too Many Redirects\nCheck the URL.")
        except requests.exceptions.RequestException as req_error:
            print(f"Request Error\n{req_error}.")

    

    def resizeEvent(self, event):
      background = QPixmap("weather_background.png")  # Same image as above
      palette = QPalette()
      palette.setBrush(QPalette.Window, QBrush(background.scaled(self.size(), Qt.IgnoreAspectRatio, Qt.SmoothTransformation)))
      
      self.setPalette(palette)
      super().resizeEvent(event)
        # Handle the resize event if needed

    def display_error(self, message):
        self.temperature_label.setText(message)
        self.emoji_label.setText("")
        self.description_label.setText(message)
        self.temperature_label.setStyleSheet("font-size: 35px;")
    

        

    def display_weather(self, data):
        self.temperature_label.setText(f"Temperature: {data['main']['temp']} °C")
        self.emoji_label.setText(self.get_emoji(data['weather'][0]['main']))
        self.description_label.setText(data['weather'][0]['description']) 
        self.temperature_label.setStyleSheet("font-size: 35px;")
        
        print(data)
    
    def display_forecast(self, forecast_data):
        for i in reversed(range(self.forecast_layout.count())):
            widget = self.forecast_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)

        filtered = [item for item in forecast_data["list"][6:] if "12:00:00" in item["dt_txt"]]

        columns = 5
        row = 0
        col = 0

        for item in filtered:
            date = item["dt_txt"].split(" ")[0]
            temp = f"{item['main']['temp']} °C"
            desc = item["weather"][0]["description"].capitalize()
            emoji = self.get_emoji(item["weather"][0]["main"])

            forecast_layout = QVBoxLayout()
            forecast_layout.setSpacing(5)

            date_label = QLabel(f"🗓️ {date}")
            emoji_label = QLabel(emoji)
            emoji_label.setStyleSheet("font-size: 32px;")
            temp_label = QLabel(temp)
            temp_label.setStyleSheet("color: #FFA500; font-weight: bold;")
            desc_label = QLabel(desc)
            desc_label.setWordWrap(True)

            forecast_layout.addWidget(date_label)
            forecast_layout.addWidget(emoji_label)
            forecast_layout.addWidget(temp_label)
            forecast_layout.addWidget(desc_label)


            widget = QWidget()
            widget.setLayout(forecast_layout)
            widget.setStyleSheet("""
                QWidget {
                    border: 1px solid #cccccc;
                    border-radius: 15px;
                    padding: 15px;
                    
                    selection-background-color: transparent;
                    selection-color: #ffffff;
                    outline: none;
                }
                QLabel {
                    font-size: 16px;
                    font-weight: bold;
                }
            """)
            widget.setFixedSize(300, 250)

            self.forecast_layout.addWidget(widget, row, col)

            col += 1
            if col >= columns:
             col = 0
             row += 1

          
            
            

           

    def get_emoji(self, weather_condition,):
        emojis = {
            "Clear": "☀️",
            "Clouds": "☁️",
            "Rain": "🌧️",
            "Snow": "❄️",
            "Thunderstorm": "⛈️",
            "Drizzle": "🌦️",
            "Mist": "🌫️",
            "Fog": "🌁",
            "Haze": "🌁",
            "Dust": "🌪️",
            "Smoke": "💨",
            "Overcast": "☁️",
            "Wind": "💨",
            "Volcanic Ash": "🌋"
        }
        return emojis.get(weather_condition, "🌈")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    weather_app = WeatherApp()
    weather_app.show()
    sys.exit(app.exec_())        