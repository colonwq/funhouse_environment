# SPDX-FileCopyrightText: 2025 Adafruit Industries
# SPDX-License-Identifier: MIT
"""
Adafruit FunHouse Environment Display
CircuitPython 9 - WiFi, Adafruit IO Time, Sensors, Display
"""
import time
from adafruit_funhouse import FunHouse

# Configuration
DISPLAY_UPDATE_INTERVAL = 5  # Update display every 5 seconds
LIGHT_SLEEP_SECONDS = 10  # Seconds to light sleep between display updates
TIME_SYNC_ON_HOUR = True  # Re-fetch time at start of each hour
USE_FAHRENHEIT = True
# Compensate for board self-heating (power supply, display backlight).
# ~5.6 C offset corrects for ~10 F. Adjust for your setup.
# See: https://learn.adafruit.com/creating-funhouse-projects-with-circuitpython/temperature-logger-example
TEMPERATURE_OFFSET_C = 5.6

# Initialize FunHouse
funhouse = FunHouse(default_bg=0x0F0F00, scale=2)

# Hide display during label setup to avoid redrawing
funhouse.display.root_group = None

# Create display labels
time_label = funhouse.add_text(
    text="--:--:--",
    text_position=(20, 20),
    text_color=0x00FFFF,
)
temp_aht20_label = funhouse.add_text(
    text="AHT20: --",
    text_position=(20, 55),
    text_color=0xFF8888,
)
temp_dps310_label = funhouse.add_text(
    text="DPS310: --",
    text_position=(20, 70),
    text_color=0xFFAA88,
)
hum_label = funhouse.add_text(
    text="Hum: --%",
    text_position=(20, 85),
    text_color=0x88FF88,
)
pres_label = funhouse.add_text(
    text="Pres: -- hPa",
    text_position=(20, 100),
    text_color=0x8888FF,
)
light_label = funhouse.add_text(
    text="Light: --",
    text_position=(20, 115),
    text_color=0xFFFF88,
)

funhouse.display.root_group = funhouse.splash


def connect_network_and_sync_time():
    """
    Connect to WiFi and sync time using FunHouse network module.
    Pattern from: https://github.com/colonwq/kds_analogclock
    """
    # Connect to WiFi (retry until connected)
    while True:
        try:
            funhouse.network.connect()
            wifi = getattr(funhouse.network, "_wifi", None)
            if wifi is None or wifi.is_connected:
                break
        except ConnectionError as e:
            print(f"Could not connect to AP, retrying: {e}")
            time.sleep(1)

    # Get time from Adafruit IO (retry up to 3 times)
    return sync_time()


def sync_time():
    """Sync time from network (assumes already connected). Returns True on success."""
    for attempt in range(3):
        try:
            funhouse.network.get_local_time()
            print("Time synced from network")
            return True
        except Exception as e:
            print(f"Error updating datetime from network: {e}")
            time.sleep(1)
    return False


def read_sensors():
    """Read temperatures (AHT20, DPS310), humidity, pressure, and light from FunHouse."""
    temp_aht20_c = funhouse.peripherals._aht20.temperature - TEMPERATURE_OFFSET_C
    temp_dps310_c = funhouse.peripherals._dps310.temperature - TEMPERATURE_OFFSET_C

    if USE_FAHRENHEIT:
        temp_aht20 = temp_aht20_c * (9 / 5) + 32
        temp_dps310 = temp_dps310_c * (9 / 5) + 32
        temp_unit = "F"
    else:
        temp_aht20 = temp_aht20_c
        temp_dps310 = temp_dps310_c
        temp_unit = "C"

    humidity = funhouse.peripherals.relative_humidity
    pressure = funhouse.peripherals.pressure
    light = funhouse.peripherals.light

    return temp_aht20, temp_dps310, temp_unit, humidity, pressure, light


def update_display():
    """Update the display with current time and sensor values."""
    try:
        now = time.localtime()
        time_str = f"{now.tm_hour:02d}:{now.tm_min:02d}:{now.tm_sec:02d}"
    except OSError:
        time_str = "--:--:--"

    temp_aht20, temp_dps310, temp_unit, humidity, pressure, light = read_sensors()

    funhouse.set_text(time_str, time_label)
    funhouse.set_text(f"AHT20: {temp_aht20:.1f}{temp_unit}", temp_aht20_label)
    funhouse.set_text(f"DPS310: {temp_dps310:.1f}{temp_unit}", temp_dps310_label)
    funhouse.set_text(f"Hum: {humidity:.1f}%", hum_label)
    funhouse.set_text(f"Pres: {pressure:.0f} hPa", pres_label)
    funhouse.set_text(f"Light: {light}", light_label)


# Main setup
print("FunHouse Environment Display - CircuitPython 9")
print("=" * 40)

# 1) Connect to WiFi and 2) Fetch time on startup
connect_network_and_sync_time()

last_display_update = time.monotonic()
last_synced_hour = -1  # Track which hour we last synced to avoid repeated syncs

# Initial display update
update_display()

# Main loop
while True:
    now_monotonic = time.monotonic()

    # 3) Re-fetch time at start of each hour (sync once when minute is 0)
    if TIME_SYNC_ON_HOUR:
        try:
            now = time.localtime()
            if now.tm_min == 0 and now.tm_hour != last_synced_hour:
                if sync_time():
                    last_synced_hour = now.tm_hour
        except OSError:
            pass

    # 4) Update display every 5 seconds
    if now_monotonic - last_display_update >= DISPLAY_UPDATE_INTERVAL:
        update_display()
        last_display_update = now_monotonic

    funhouse.enter_light_sleep(LIGHT_SLEEP_SECONDS)
