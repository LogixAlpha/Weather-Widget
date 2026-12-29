# Slide-Out Desktop Weather Widget

A lightweight, frameless floating desktop weather widget built with **Python** and **PyQt6**. It anchors to the bottom-right corner of your screen, remaining tucked away until you hover over it to reveal current weather conditions.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![PyQt6](https://img.shields.io/badge/PyQt6-GUI-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Features

- **Multi-Theme Engine**: Includes 5 built-in color schemes (Catppuccin Mocha, Nord Frost, Dracula Night, Gruvbox Warm, and Light Glass).
- **Adjustable Transparency**: Choose the background opacity (30% to 100%) from the palette menu. On X11 window managers (bspwm, i3, Openbox), a compositor such as `picom` must be running.
- **Persistent Settings**: Saves your theme and opacity preferences automatically to `~/.config/weather_widget/config.json`.
- **Hover Slide Animation**: Smoothly expands into view on mouse hover and collapses when the cursor leaves.
- **Auto Geolocation**: Resolves location coordinates automatically via IP address (`ip-api.com`).
- **Open-Meteo Integration**: Fetches real-time weather and wind data with no API key required.
- **Window Manager Friendly**: Includes explicit window titles and class properties for easy rule matching on Bspwm, i3, Hyprland, and Openbox.
<img width="1920" height="1043" alt="Tested on ArchCraft bspwm" src="https://github.com/user-attachments/assets/1e5339f7-090c-4278-b55c-726e7ff38176" />   ***Tested on ArchCraft bspwm (Location is Not Accurate!)***
  
## Requirements
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
- Python 3.9 or newer
- PyQt6

## Installation

### 1. Install PyQt6
![Arch Linux](https://img.shields.io/badge/Arch_Linux-1793D1?style=for-the-badge&logo=archlinux&logoColor=white)

On Arch Linux :
```bash
sudo pacman -S python-pyqt6
```

![Ubuntu](https://img.shields.io/badge/Ubuntu-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)  ![Debian](https://img.shields.io/badge/Debian-A81D33?style=for-the-badge&logo=debian&logoColor=white)

On Ubuntu / Debian:
```bash
sudo apt install python3-pyqt6
```

![Fedora](https://img.shields.io/badge/Fedora-51A2DA?style=for-the-badge&logo=fedora&logoColor=white)

On Fedora:  
```bash
sudo dnf install python3-pyqt6
```

### 2. Run the Widget

```bash
python3 weather_widget.py
```

## Changing Themes

Click the palette icon in the header bar to open the theme menu and switch color profiles. Your selected theme will persist across restarts.

## Window Manager Configuration <img src="https://cdn.simpleicons.org/kdeplasma" alt="KDE Plasma" width="50" height="50"/> <img src="https://cdn.simpleicons.org/bspwm/808080" alt="bspwm" width="50" height="50"/>  <img src="https://cdn.simpleicons.org/i3" alt="i3" width="50" height="50"/>  <img src="https://cdn.simpleicons.org/sway" alt="Sway" width="50" height="50"/>  <img src="https://cdn.simpleicons.org/hyprland" alt="Hyprland" width="50" height="50"/>

To ensure the widget stays floating, borderless, and pinned across all workspaces:

### KDE Plasma (KWin) ![KDE Plasma](https://img.shields.io/badge/KDE_Plasma-1D99F3?style=for-the-badge&logo=kdeplasma&logoColor=white)
PyQt's native flags handle floating and always-on-top behavior automatically under KWin. To pin the widget across all virtual desktops:
1. Focus the widget window and press `Alt + F3`.
2. Navigate to **More Actions** > **On All Desktops**.
*(Alternatively, create a rule in `System Settings > Window Management > Window Rules` matching Window Class `WeatherWidget`).*

### Bspwm ![bspwm](https://img.shields.io/badge/bspwm-2E2E2E?style=for-the-badge&logo=bspwm&logoColor=white)

Add the following rule to `~/.config/bspwm/bspwmrc`:
```bash
bspc rule -a "WeatherWidget" state=floating sticky=on border=off
```
Then reload Bspwm (`bspc wm -r`).

### i3 / Sway ![i3](https://img.shields.io/badge/i3-52C0FF?style=for-the-badge&logo=i3&logoColor=white) ![Sway](https://img.shields.io/badge/Sway-68751C?style=for-the-badge&logo=sway&logoColor=white)


Add this line to your i3 or Sway configuration file:
```text
for_window [title="WeatherWidget"] floating enable, sticky enable, border none
```

### Hyprland ![Hyprland](https://img.shields.io/badge/Hyprland-58E1FF?style=for-the-badge&logo=hyprland&logoColor=black)

Add these rules to `~/.config/hypr/hyprland.conf`:
```text
windowrulev2 = float, class:^(WeatherWidget)$
windowrulev2 = pin, class:^(WeatherWidget)$
```

## License

MIT
