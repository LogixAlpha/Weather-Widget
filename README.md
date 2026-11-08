# 🌤️ Slide-Out Weather Widget for Linux

A lightweight, frameless floating desktop weather widget built with **Python** and **PyQt6**. It anchors to the bottom-right corner of your screen, remaining tucked away until you hover over it to reveal current weather conditions.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![PyQt6](https://img.shields.io/badge/PyQt6-GUI-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## ✨ Features

- **Hover & Slide Animation**: Smoothly slides into view when hovered and tucks away when you mouse out.
- **Auto Geolocation**: Automatically detects your city and coordinates via IP address (`ip-api.com`).
- **Free Weather API**: Powered by **Open-Meteo** (requires **no API key**).
- **Glassmorphism UI**: Modern translucent dark theme styled with custom QSS.
- **Always on Top**: Floats cleanly above your workspace windows.
- **Permanent Close Button**: Built-in `✕` button in the top right to quit the widget instantly.
- **Auto-Refresh**: Updates weather data automatically every 15 minutes.

---

## 📦 Requirements

- Python 3.9+
- PyQt6

---

## 🚀 Installation & Running

### 1. Install PyQt6
- **Arch Linux / Archcraft**:
  ```bash
  sudo pacman -S python-pyqt6
  ```
- **Ubuntu / Debian / Linux Mint**:
  ```bash
  sudo apt install python3-pyqt6
  ```
- **Fedora**:
  ```bash
  sudo dnf install python3-pyqt6
  ```

### 2. Run the Widget
```bash
python3 weather_widget.py
```

---

## ⚙️ Window Manager Compatibility (Bspwm, i3, Hyprland, etc.)

Since window managers handle floating and stacking differently, here is how to ensure the widget behaves correctly on popular Linux WMs/DEs:

### 🔹 Bspwm (Archcraft)
Add this rule to your `~/.config/bspwm/bspwmrc`:
```bash
bspc rule -a "WeatherWidget" state=floating sticky=on border=off
```
Then restart Bspwm (`Ctrl + Super + R`).

### 🔹 i3 / Sway
Add this line to your `~/.config/i3/config` or `~/.config/sway/config`:
```text
for_window [title="WeatherWidget"] floating enable, sticky enable, border none
```

### 🔹 Hyprland
Add this window rule to your `~/.config/hypr/hyprland.conf`:
```text
windowrulev2 = float, class:^(WeatherWidget)$
windowrulev2 = pin, class:^(WeatherWidget)$
```

### 🔹 GNOME / KDE / XFCE
Most stacking desktop environments respect the `Always on Top` and `Tool` window flags automatically. If needed, you can use system extension settings or window rules to pin it across workspaces.

---

## 🛠️ Customization

You can easily adjust widget settings inside `weather_widget.py`:
- `self.expanded_width` / `self.expanded_height`: Card dimensions.
- `self.peek_width`: Width of the visible handle when collapsed.
- `self.anim.setDuration(...)`: Slide animation speed in milliseconds.

---

## 📄 License

MIT License. Feel free to use, modify, and share!
