# FunHouse Environment Display

A CircuitPython 9 program for the **Adafruit FunHouse** that displays the current time and environmental sensor readings (temperature, pressure, brightness) on the built-in display.

## Features

- **WiFi connection** – Connects to your local network on startup
- **Adafruit IO time sync** – Uses FunHouse `network.get_local_time()` on startup and at the start of each hour
- **Built-in sensors** – Reads temperatures (AHT20, DPS310), humidity, pressure, and light (photoresistor)
- **Display updates** – Shows time and sensor values every 5 seconds
- **Light sleep** – Enters light sleep between updates to reduce power

## Hardware

- [Adafruit FunHouse](https://www.adafruit.com/product/4985) – WiFi Home Automation Development Board

## Requirements

- **CircuitPython 9.x** – [Download for FunHouse](https://circuitpython.org/board/adafruit_funhouse/)
- **Libraries** – Install the [CircuitPython Library Bundle](https://circuitpython.org/libraries) (9.x) and copy these to your `lib` folder:
  - `adafruit_funhouse` (includes network time via Adafruit IO)
  - Plus dependencies: `adafruit_ahtx0`, `adafruit_dps310`, `adafruit_portalbase`, etc. (or use the full bundle)

## Setup

### 1. Install CircuitPython 9

1. Download CircuitPython 9 for the FunHouse from [circuitpython.org](https://circuitpython.org/board/adafruit_funhouse/)
2. Put the FunHouse in bootloader mode and copy the `.uf2` file to the board

### 2. Install libraries

1. Download the [CircuitPython 9.x Library Bundle](https://circuitpython.org/libraries)
2. Extract and copy the `lib` folder contents to the `lib` folder on your CIRCUITPY drive

### 3. Configure settings.toml

1. Copy `settings.toml` to the **root** of your CIRCUITPY drive (same level as `code.py`)
2. Edit `settings.toml` and add your credentials:

```toml
CIRCUITPY_WIFI_SSID = "YourNetworkName"
CIRCUITPY_WIFI_PASSWORD = "YourPassword"
AIO_USERNAME = "your_adafruit_username"
AIO_PASSWORD = "your_adafruit_io_key"
TIMEZONE = "America/New_York"
```

**Getting Adafruit IO credentials:**

- Create a free account at [accounts.adafruit.com](https://accounts.adafruit.com)
- Sign in at [io.adafruit.com](https://io.adafruit.com)
- Click the key icon in the top bar to view your Username and Key

**Timezone:** Use values from [worldtimeapi.org/timezones](http://worldtimeapi.org/timezones), e.g. `America/Los_Angeles`, `Europe/London`, `Asia/Tokyo`.

### 4. Upload code.py

Copy `code.py` to the root of your CIRCUITPY drive. The board will run it automatically on boot.

## File layout on CIRCUITPY

```
CIRCUITPY/
├── code.py          # This program
├── settings.toml    # Your credentials (create from template)
└── lib/
    ├── adafruit_funhouse/
    ├── adafruit_requests.mpy
    └── ... (other dependencies)
```

## Behavior

| Event              | Action                                                                 |
|--------------------|------------------------------------------------------------------------|
| Startup            | Connect WiFi → Fetch time from Adafruit IO → Display sensors          |
| Every 5 seconds    | Update display with time, temps (AHT20/DPS310), humidity, pressure, light |
| Between updates    | Enter light sleep to reduce power                                      |
| Start of each hour | Re-fetch time from Adafruit IO (when `TIME_SYNC_ON_HOUR` is True)      |

## Configuration (in code.py)

- `DISPLAY_UPDATE_INTERVAL` – Seconds between display updates (default: 5)
- `LIGHT_SLEEP_SECONDS` – Seconds to light sleep between display updates (default: 10)
- `TIME_SYNC_ON_HOUR` – Re-fetch time from Adafruit IO at the start of each hour (default: True)
- `USE_FAHRENHEIT` – `True` for °F, `False` for °C
- `TEMPERATURE_OFFSET_C` – Offset to compensate for board self-heating (default: 5.6)

## Troubleshooting

- **WiFi fails** – Check SSID and password in `settings.toml`
- **Time not syncing** – Verify `AIO_USERNAME` and `AIO_PASSWORD`
- **Sensor readings off** – Temperature can be affected by the display backlight and power supply. Adjust `TEMPERATURE_OFFSET_C` in code.py (default 5.6 compensates for ~10°F self-heating)
- **Serial output** – Connect via USB and open a serial terminal (115200 baud) to see debug messages

## License

MIT
