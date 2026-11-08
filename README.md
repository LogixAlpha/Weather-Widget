# Floating Sliding Weather Widget for Linux (Arch)

A lightweight, frameless floating desktop weather widget built with **Python** and **PyQt6**. It anchors to the bottom-right corner of your screen, remaining tucked away until you hover over it to reveal current weather conditions.

---

## Features

- **Hover & Slide Animation**: Smoothly slides into view when hovered and tucks away when you mouse out.
- **Auto location**: Automatically detects your city and coordinates via IP address.
- **Always on Top**: Floats cleanly above your workspace windows.
- **Permanent Close Button**: Built-in `✕` button to quit the widget instantly.
- **Auto-Refresh**: Updates weather data automatically every 15 minutes.

---

## Requirements

- Arch Linux (or any Linux distribution)
- Python 3.9+
- PyQt6

---

## Installation & Running

### 1. Install Dependencies
On Arch Linux, install PyQt6 via `pacman`:

```bash
sudo pacman -S python-pyqt6
```
### 2. Running 
On Arch linux :

```bash
python3 weather_widget.py
```



