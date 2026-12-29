import sys
import os
import json
import threading
import urllib.parse
import urllib.request
from PyQt6.QtCore import Qt, pyqtSignal, QPropertyAnimation, QPoint, QTimer, QRect
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QPushButton, QMenu
)

# Configuration File Path
CONFIG_DIR = os.path.expanduser("~/.config/weather_widget")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

# Theme Presets
THEMES = {
    "Catppuccin Mocha": {
        "bg": "rgba(30, 30, 46, 0.92)",
        "border": "rgba(203, 166, 247, 0.25)",
        "accent": "#cba6f7",
        "temp": "#89b4fa",
        "city": "#b4befe",
        "desc": "#bac2de",
        "sub": "#a6adc8",
        "handle": "#cba6f7",
        "close_hover_bg": "#f38ba8",
        "close_hover_fg": "#11111b"
    },
    "Nord Frost": {
        "bg": "rgba(46, 52, 64, 0.92)",
        "border": "rgba(136, 192, 208, 0.25)",
        "accent": "#88c0d0",
        "temp": "#81a1c1",
        "city": "#e5e9f0",
        "desc": "#d8dee9",
        "sub": "#7b88a1",
        "handle": "#88c0d0",
        "close_hover_bg": "#bf616a",
        "close_hover_fg": "#eceff4"
    },
    "Dracula Night": {
        "bg": "rgba(40, 42, 54, 0.92)",
        "border": "rgba(189, 147, 249, 0.25)",
        "accent": "#bd93f9",
        "temp": "#ff79c6",
        "city": "#f8f8f2",
        "desc": "#f1fa8c",
        "sub": "#6272a4",
        "handle": "#ff79c6",
        "close_hover_bg": "#ff5555",
        "close_hover_fg": "#282a36"
    },
    "Gruvbox Warm": {
        "bg": "rgba(40, 40, 40, 0.92)",
        "border": "rgba(250, 189, 47, 0.25)",
        "accent": "#fabd2f",
        "temp": "#fe8019",
        "city": "#ebdbb2",
        "desc": "#b8bb26",
        "sub": "#928374",
        "handle": "#fabd2f",
        "close_hover_bg": "#fb4934",
        "close_hover_fg": "#282828"
    },
    "Light Glass": {
        "bg": "rgba(240, 243, 246, 0.92)",
        "border": "rgba(0, 0, 0, 0.12)",
        "accent": "#1e88e5",
        "temp": "#1565c0",
        "city": "#212121",
        "desc": "#424242",
        "sub": "#757575",
        "handle": "#1e88e5",
        "close_hover_bg": "#e53935",
        "close_hover_fg": "#ffffff"
    }
}

# Background opacity choices (percent)
OPACITY_LEVELS = [100, 92, 80, 65, 50, 30]
DEFAULT_OPACITY = 92

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=8) as response:
        return json.loads(response.read().decode())


def find_location(city):
    """Returns (lat, lon, label) for the configured city, or from the IP if empty"""
    if city:
        name, _, country = (part.strip() for part in city.partition(","))
        query = urllib.parse.urlencode({"name": name, "count": 10})
        results = fetch_json(f"https://geocoding-api.open-meteo.com/v1/search?{query}").get("results", [])
        if country:
            results = [r for r in results if r.get("country_code", "").lower() == country.lower()]
        if not results:
            raise LookupError("City not found")
        r = results[0]
        return r["latitude"], r["longitude"], f"{r['name']}, {r.get('country_code', '')}"
    data = fetch_json("http://ip-api.com/json/")
    return data["lat"], data["lon"], f"{data['city']}, {data['countryCode']}"


class WeatherWidget(QWidget):
    # Sends results from the background thread back to the interface
    weather_ready = pyqtSignal(object)

    def __init__(self):
        super().__init__()
        
        # Load User Configuration
        self.config = self.load_config()
        self.current_theme_name = self.config.get("theme", "Catppuccin Mocha")
        self.current_opacity = self.config.get("opacity", DEFAULT_OPACITY)
        if not isinstance(self.current_opacity, (int, float)):
            self.current_opacity = DEFAULT_OPACITY
        self.current_opacity = max(0, min(100, self.current_opacity))
        
        # Window identity for Window Managers (Bspwm, Openbox, Sway, Hyprland)
        self.setWindowTitle("WeatherWidget")
        self.setObjectName("WeatherWidget")
        
        # Window configuration: Frameless, Always-on-top, floating tool window
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Dimensions
        self.expanded_width = 260
        self.expanded_height = 180
        self.peek_width = 24  # Handle size when collapsed
        
        self.init_ui()
        self.apply_theme(self.current_theme_name)
        
        # Screen geometry & positions
        screen = QApplication.primaryScreen()
        self.screen_geo = screen.availableGeometry() if screen else QRect(0, 0, 1920, 1080)
        
        self.target_y = self.screen_geo.y() + self.screen_geo.height() - self.expanded_height - 20
        
        # Collapsed position
        self.pos_collapsed = QPoint(
            self.screen_geo.x() + self.screen_geo.width() - self.peek_width,
            self.target_y
        )
        
        # Expanded position (flush right to retain mouse hover)
        self.pos_expanded = QPoint(
            self.screen_geo.x() + self.screen_geo.width() - self.expanded_width,
            self.target_y
        )
        
        self.resize(self.expanded_width, self.expanded_height)
        self.move(self.pos_collapsed)
        
        # Slide animation
        self.anim = QPropertyAnimation(self, b"pos")
        self.anim.setDuration(260)
        
        # Weather data refresh
        self.fetching = False
        self.weather_ready.connect(self.show_weather)
        self.refresh_weather()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_weather)
        self.timer.start(15 * 60 * 1000)

    def load_config(self):
        """Loads config.json or initializes default values"""
        default_cfg = {"theme": "Catppuccin Mocha", "units": "C", "opacity": DEFAULT_OPACITY, "city": ""}
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, "r") as f:
                    return {**default_cfg, **json.load(f)}
        except Exception:
            pass
        return default_cfg

    def save_config(self):
        """Saves current config settings to ~/.config/weather_widget/config.json"""
        try:
            os.makedirs(CONFIG_DIR, exist_ok=True)
            with open(CONFIG_FILE, "w") as f:
                json.dump(self.config, f, indent=4)
        except Exception as e:
            print(f"Error saving config: {e}")

    def init_ui(self):
        self.card = QWidget(self)
        self.card.setObjectName("card")
        self.card.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.card.setGeometry(0, 0, self.expanded_width, self.expanded_height)
        
        main_layout = QHBoxLayout(self.card)
        main_layout.setContentsMargins(6, 12, 14, 12)
        main_layout.setSpacing(10)
        
        # Left edge accent handle indicator
        self.handle = QLabel(self.card)
        self.handle.setObjectName("handle")
        self.handle.setFixedWidth(5)
        main_layout.addWidget(self.handle)
        
        # Main content layout
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(2)
        
        # Header (City + Theme button + Close button)
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        self.city_label = QLabel("Loading...", self.card)
        self.city_label.setObjectName("city")
        
        # Theme Palette Button 🎨
        self.theme_btn = QPushButton("🎨", self.card)
        self.theme_btn.setObjectName("action_btn")
        self.theme_btn.setToolTip("Theme & Opacity")
        self.theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_btn.clicked.connect(self.show_theme_menu)
        
        # Close Button ✕
        self.close_btn = QPushButton("✕", self.card)
        self.close_btn.setObjectName("close_btn")
        self.close_btn.setToolTip("Close Widget")
        self.close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_btn.clicked.connect(QApplication.instance().quit)
        
        header_layout.addWidget(self.city_label)
        header_layout.addStretch()
        header_layout.addWidget(self.theme_btn)
        header_layout.addWidget(self.close_btn)
        
        # Main Temperature Display
        self.temp_label = QLabel("--°C", self.card)
        self.temp_label.setObjectName("temp")
        
        # Weather Condition Description
        self.desc_label = QLabel("Detecting location...", self.card)
        self.desc_label.setObjectName("desc")
        
        # Secondary Stats Row (Wind & Humidity)
        self.stats_label = QLabel("💨 -- km/h   💧 --%", self.card)
        self.stats_label.setObjectName("stats")
        
        content_layout.addLayout(header_layout)
        content_layout.addWidget(self.temp_label)
        content_layout.addWidget(self.desc_label)
        content_layout.addWidget(self.stats_label)
        content_layout.addStretch()
        
        main_layout.addLayout(content_layout)

    def apply_theme(self, theme_name):
        """Applies dynamic QSS theme styling"""
        if theme_name not in THEMES:
            theme_name = "Catppuccin Mocha"
            
        t = THEMES[theme_name]
        self.current_theme_name = theme_name
        self.config["theme"] = theme_name
        self.save_config()
        
        # Swap the theme's alpha for the user's opacity (background only)
        rgb = t['bg'].rsplit(",", 1)[0]
        bg = f"{rgb}, {self.current_opacity / 100:.2f})"
        
        self.card.setStyleSheet(f"""
            QWidget {{
                color: {t['city']};
                font-family: 'Noto Sans', 'Segoe UI', sans-serif;
            }}
            QWidget#card {{
                background-color: {bg};
                border: 1px solid {t['border']};
                border-radius: 16px;
            }}
            QLabel {{
                background: transparent;
                border: none;
            }}
            QLabel#handle {{
                background-color: {t['handle']};
                border-top-left-radius: 16px;
                border-bottom-left-radius: 16px;
            }}
            QLabel#city {{
                font-size: 14px;
                font-weight: 600;
                color: {t['accent']};
            }}
            QLabel#temp {{
                font-size: 36px;
                font-weight: bold;
                color: {t['temp']};
            }}
            QLabel#desc {{
                font-size: 16px;
                font-weight: 500;
                color: {t['desc']};
            }}
            QLabel#stats {{
                font-size: 12px;
                color: {t['sub']};
                margin-top: 4px;
            }}
            QPushButton#action_btn {{
                background: transparent;
                color: {t['sub']};
                border: none;
                font-size: 13px;
                border-radius: 8px;
                min-width: 22px;
                max-width: 22px;
                min-height: 22px;
                max-height: 22px;
            }}
            QPushButton#action_btn:hover {{
                background-color: {t['border']};
                color: {t['accent']};
            }}
            QPushButton#close_btn {{
                background: transparent;
                color: {t['sub']};
                border: none;
                font-size: 13px;
                font-weight: bold;
                border-radius: 8px;
                min-width: 22px;
                max-width: 22px;
                min-height: 22px;
                max-height: 22px;
            }}
            QPushButton#close_btn:hover {{
                background-color: {t['close_hover_bg']};
                color: {t['close_hover_fg']};
            }}
            QMenu {{
                background-color: {t['bg']};
                color: {t['city']};
                border: 1px solid {t['border']};
                border-radius: 10px;
                padding: 4px;
            }}
            QMenu::item {{
                padding: 6px 16px;
                border-radius: 6px;
            }}
            QMenu::item:selected {{
                background-color: {t['border']};
                color: {t['accent']};
            }}
        """)

    def show_theme_menu(self):
        """Displays popup theme menu"""
        menu = QMenu(self)
        for name in THEMES.keys():
            action = menu.addAction(f"✓ {name}" if name == self.current_theme_name else name)
            action.triggered.connect(lambda checked, n=name: self.apply_theme(n))
        
        menu.addSeparator()
        opacity_menu = menu.addMenu("Opacity")
        for level in OPACITY_LEVELS:
            label = f"{level}%"
            action = opacity_menu.addAction(f"✓ {label}" if level == self.current_opacity else label)
            action.triggered.connect(lambda checked, v=level: self.set_opacity(v))
        menu.exec(QCursor.pos())

    def set_opacity(self, level):
        """Changes background opacity and saves it"""
        self.current_opacity = level
        self.config["opacity"] = level
        self.apply_theme(self.current_theme_name)

    def enterEvent(self, event):
        """Slide out into view when mouse hovers"""
        self.anim.stop()
        self.anim.setStartValue(self.pos())
        self.anim.setEndValue(self.pos_expanded)
        self.anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        """Slide back out of view when mouse leaves widget bounds"""
        cursor_pos = QCursor.pos()
        expanded_rect = QRect(self.pos_expanded, self.size())
        
        if expanded_rect.contains(cursor_pos):
            return
            
        self.anim.stop()
        self.anim.setStartValue(self.pos())
        self.anim.setEndValue(self.pos_collapsed)
        self.anim.start()
        super().leaveEvent(event)

    def refresh_weather(self):
        """Starts a weather update without blocking the interface"""
        if self.fetching:
            return
        self.fetching = True
        city = str(self.config.get("city", "")).strip()
        threading.Thread(target=self.fetch_weather, args=(city,), daemon=True).start()

    def fetch_weather(self, city):
        """Runs in the background: no widget changes here"""
        try:
            lat, lon, label = find_location(city)
            url = (f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
                   "&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m")
            current = fetch_json(url)["current"]
            result = {
                "city": label,
                "temp": round(current["temperature_2m"]),
                "humidity": round(current["relative_humidity_2m"]),
                "wind": round(current["wind_speed_10m"]),
                "code": current["weather_code"],
            }
        except LookupError as e:
            result = {"error": "City not found" if str(e) == "City not found" else "Offline / Retry"}
        except Exception:
            result = {"error": "Offline / Retry"}
        self.weather_ready.emit(result)

    def show_weather(self, data):
        """Updates the labels (runs on the interface thread)"""
        self.fetching = False
        if "error" in data:
            self.city_label.setText("Weather Widget")
            self.temp_label.setText("--°C")
            self.desc_label.setText(data["error"])
            self.stats_label.setText("💨 -- km/h   💧 --%")
            return
        self.city_label.setText(data["city"])
        self.temp_label.setText(f"{data['temp']}°C")
        self.desc_label.setText(self.get_weather_description(data["code"]))
        self.stats_label.setText(f"💨 {data['wind']} km/h   💧 {data['humidity']}%")

    @staticmethod
    def get_weather_description(code):
        codes = {
            0: "☀️ Clear sky", 1: "🌤️ Mainly clear", 2: "⛅ Partly cloudy", 3: "☁️ Overcast",
            45: "🌫️ Foggy", 48: "🌫️ Rime fog",
            51: "🌧️ Light drizzle", 53: "🌧️ Drizzle", 55: "🌧️ Heavy drizzle",
            56: "🌧️ Freezing drizzle", 57: "🌧️ Freezing drizzle",
            61: "🌧️ Light rain", 63: "🌧️ Rain", 65: "🌧️ Heavy rain",
            66: "🌧️ Freezing rain", 67: "🌧️ Freezing rain",
            71: "❄️ Light snow", 73: "❄️ Snow", 75: "❄️ Heavy snow", 77: "❄️ Snow grains",
            80: "🌦️ Light showers", 81: "🌦️ Rain showers", 82: "🌦️ Heavy showers",
            85: "🌨️ Snow showers", 86: "🌨️ Heavy snow showers",
            95: "🌩️ Thunderstorm", 96: "⛈️ Storm with hail", 99: "⛈️ Storm with hail"
        }
        return codes.get(code, "🌡️ Variable")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    widget = WeatherWidget()
    widget.show()
    sys.exit(app.exec())
