"""
Battery monitoring and diagnostics module using dumpsys battery.
"""

from typing import Dict, Optional
from src.core.adb_client import ADBManager


class BatteryModule:
    """Retrieves detailed battery status, health, temperature, and charging state."""

    def __init__(self, adb_manager: ADBManager, serial: Optional[str] = None):
        self.adb = adb_manager
        self.serial = serial

    def get_battery_info(self) -> Dict[str, str]:
        """Parses `dumpsys battery` output into structured dictionary."""
        success, output = self.adb.execute_shell("dumpsys battery", serial=self.serial)
        if not success:
            return {"error": output}

        data = {}
        for line in output.split("\n"):
            if ":" in line:
                key, value = line.split(":", 1)
                data[key.strip()] = value.strip()

        # Format temperature (usually given in tenths of degree Celsius, e.g. 340 = 34.0°C)
        raw_temp = data.get("temperature", "0")
        try:
            temp_c = float(raw_temp) / 10.0
            data["temperature_celsius"] = f"{temp_c:.1f}°C"
        except ValueError:
            data["temperature_celsius"] = "N/A"

        # Format voltage (usually in mV)
        raw_volt = data.get("voltage", "0")
        try:
            volt_v = float(raw_volt) / 1000.0
            data["voltage_volts"] = f"{volt_v:.2f}V"
        except ValueError:
            data["voltage_volts"] = "N/A"

        # Battery health mapping
        health_codes = {
            "1": "Unknown",
            "2": "Good",
            "3": "Overheat",
            "4": "Dead",
            "5": "Over Voltage",
            "6": "Unspecified Failure",
            "7": "Cold"
        }
        data["health_status"] = health_codes.get(data.get("health", ""), "Unknown")

        return data
