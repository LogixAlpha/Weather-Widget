import sys
import urllib.request
import json
from PyQt6.QtCore import Qt, QPropertyAnimation, QPoint, QTimer, QRect
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton
)

class WeatherWidget(QWidget):
    def __init__(self):
        super().__init__()
        
        # Window configuration: Frameless, Always-on-top, floating tool window
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Dimensions (in pixels)
        self.expanded_width = 250
        self.expanded_height = 160
        self.peek_width = 25  # Small handle area visible when collapsed
        
        self.init_ui()
        
        # Calculate screen geometry and positions (bottom right)
        screen = QApplication.primaryScreen()
        self.screen_geo = screen.availableGeometry() if screen else self.geometry()
        
        # Anchor Y position (20px off bottom edge)
        self.target_y = self.screen_geo.y() + self.screen_geo.height() - self.expanded_height - 20
        
        # Collapsed position: handle visible at screen right edge
        self.pos_collapsed = QPoint(
            self.screen_geo.x() + self.screen_geo.width() - self.peek_width,
            self.target_y
        )
        
        # Expanded position: flush to screen right edge (so mouse stays inside)
        self.pos_expanded = QPoint(
            self.screen_geo.x() + self.screen_geo.width() - self.expanded_width,
            self.target_y
        )
        
        # Set initial geometry & position
        self.resize(self.expanded_width, self.expanded_height)
        self.move(self.pos_collapsed)
        
        # Smooth sliding animation
        self.anim = QPropertyAnimation(self, b"pos")
        self.anim.setDuration(280)
        
        # Fetch weather data immediately
        self.refresh_weather()
        
        # Auto-refresh every 15 minutes
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_weather)
        self.timer.start(15 * 60 * 1000)

    def init_ui(self):
        # Background card panel
        self.card = QWidget(self)
        self.card.setGeometry(0, 0, self.expanded_width, self.expanded_height)
        self.card.setStyleSheet("""
            QWidget {
                background-color: rgba(24, 25, 38, 0.92);
                color: #cdd6f4;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 14px;
                font-family: 'Noto Sans', 'Segoe UI', sans-serif;
            }
            QLabel#handle {
                background-color: #89b4fa;
                border-top-left-radius: 14px;
                border-bottom-left-radius: 14px;
            }
            QLabel#city {
                font-size: 14px;
                font-weight: 600;
                color: #b4befe;
            }
            QLabel#temp {
                font-size: 34px;
                font-weight: bold;
                color: #89b4fa;
            }
            QLabel#desc {
                font-size: 17px;
                font-weight: 500;
                color: #bac2de;
            }
            QPushButton#close_btn {
                background: transparent;
                color: #6c7086;
                border: none;
                font-size: 14px;
                font-weight: bold;
                border-radius: 10px;
                min-width: 22px;
                max-width: 22px;
                min-height: 22px;
                max-height: 22px;
            }
            QPushButton#close_btn:hover {
                background-color: #f38ba8;
                color: #11111b;
            }
        """)
        
        # Main layout
        main_layout = QHBoxLayout(self.card)
        main_layout.setContentsMargins(6, 12, 16, 12)
        main_layout.setSpacing(10)
        
        # Left edge accent bar (visible indicator when collapsed)
        handle = QLabel(self.card)
        handle.setObjectName("handle")
        handle.setFixedWidth(5)
        main_layout.addWidget(handle)
        
        # Weather info layout
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(2)
        
        # Header row (City + Close button)
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        self.city_label = QLabel("Loading...", self.card)
        self.city_label.setObjectName("city")
        
        close_btn = QPushButton("✕", self.card)
        close_btn.setObjectName("close_btn")
        close_btn.setToolTip("Close widget")
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(QApplication.instance().quit)
        
        header_layout.addWidget(self.city_label)
        header_layout.addStretch()
        header_layout.addWidget(close_btn)
        
        self.temp_label = QLabel("--°C", self.card)
        self.temp_label.setObjectName("temp")
        
        self.desc_label = QLabel("Detecting location...", self.card)
        self.desc_label.setObjectName("desc")
        
        content_layout.addLayout(header_layout)
        content_layout.addWidget(self.temp_label)
        content_layout.addWidget(self.desc_label)
        content_layout.addStretch()
        
        main_layout.addLayout(content_layout)

    def enterEvent(self, event):
        """Slide out into view when mouse hovers"""
        self.anim.stop()
        self.anim.setStartValue(self.pos())
        self.anim.setEndValue(self.pos_expanded)
        self.anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        """Slide back out of view when mouse genuinely leaves the widget bounds"""
        # Check global cursor position to prevent false leave triggers during animation
        cursor_pos = QCursor.pos()
        expanded_rect = QRect(self.pos_expanded, self.size())
        
        if expanded_rect.contains(cursor_pos):
            # Mouse is still inside the expanded widget area, ignore false leave event
            return
            
        self.anim.stop()
        self.anim.setStartValue(self.pos())
        self.anim.setEndValue(self.pos_collapsed)
        self.anim.start()
        super().leaveEvent(event)

    def refresh_weather(self):
        """Fetch location via IP & weather from Open-Meteo"""
        try:
            # 1. Get location coordinates via free IP geolocation
            req = urllib.request.Request(
                "http://ip-api.com/json/",
                headers={"User-Agent": "Mozilla/5.0"}
            )
            with urllib.request.urlopen(req, timeout=4) as response:
                ip_data = json.loads(response.read().decode())
                lat, lon = ip_data["lat"], ip_data["lon"]
                city = f"{ip_data['city']}, {ip_data['countryCode']}"

            # 2. Get current weather from Open-Meteo
            url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
            req_w = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req_w, timeout=4) as response:
                weather_data = json.loads(response.read().decode())
                current = weather_data["current_weather"]
                temp = round(current["temperature"])
                code = current["weathercode"]

            self.city_label.setText(city)
            self.temp_label.setText(f"{temp}°C")
            self.desc_label.setText(self.get_weather_description(code))
        except Exception:
            self.city_label.setText("Weather Widget")
            self.temp_label.setText("--°C")
            self.desc_label.setText("Offline / Connection error")

    @staticmethod
    def get_weather_description(code):
        # Open-Meteo WMO Weather codes mapping
        codes = {
            0: "☀️ Clear sky",
            1: "🌤️ Mainly clear",
            2: "⛅ Partly cloudy",
            3: "☁️ Overcast",
            45: "🌫️ Foggy",
            48: "🌫️ Depositing rime fog",
            51: "🌧️ Light drizzle",
            53: "🌧️ Moderate drizzle",
            55: "🌧️ Dense drizzle",
            61: "🌧️ Slight rain",
            63: "🌧️ Rain",
            65: "🌧️ Heavy rain",
            71: "❄️ Light snow",
            73: "❄️ Snow",
            75: "❄️ Heavy snow",
            80: "🌦️ Rain showers",
            81: "🌦️ Moderate showers",
            82: "⛈️ Violent showers",
            95: "🌩️ Thunderstorm"
        }
        return codes.get(code, "🌡️ Variable")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    widget = WeatherWidget()
    widget.show()
    sys.exit(app.exec())
