"""Tests for dumpsys battery parsing."""

from src.modules.battery import BatteryModule

DUMPSYS_BATTERY = """Current Battery Service state:
  AC powered: false
  USB powered: true
  status: 2
  health: 2
  present: true
  level: 87
  scale: 100
  voltage: 4231
  temperature: 335
  technology: Li-ion
"""


def test_parses_key_values(make_adb):
    adb = make_adb(responses={"dumpsys battery": (True, DUMPSYS_BATTERY)})

    info = BatteryModule(adb).get_battery_info()

    assert info["level"] == "87"
    assert info["technology"] == "Li-ion"
    assert info["USB powered"] == "true"


def test_formats_temperature_and_voltage(make_adb):
    adb = make_adb(responses={"dumpsys battery": (True, DUMPSYS_BATTERY)})

    info = BatteryModule(adb).get_battery_info()

    assert info["temperature_celsius"] == "33.5°C"
    assert info["voltage_volts"] == "4.23V"


def test_maps_health_code_to_label(make_adb):
    adb = make_adb(responses={"dumpsys battery": (True, DUMPSYS_BATTERY)})

    assert BatteryModule(adb).get_battery_info()["health_status"] == "Good"


def test_unknown_health_code_falls_back(make_adb):
    adb = make_adb(responses={"dumpsys battery": (True, "health: 99\n")})

    assert BatteryModule(adb).get_battery_info()["health_status"] == "Unknown"


def test_non_numeric_temperature_is_not_a_crash(make_adb):
    adb = make_adb(responses={"dumpsys battery": (True, "temperature: n/a\nvoltage: none\n")})

    info = BatteryModule(adb).get_battery_info()

    assert info["temperature_celsius"] == "N/A"
    assert info["voltage_volts"] == "N/A"


def test_returns_error_when_command_fails(make_adb):
    adb = make_adb(default=(False, "device offline"))

    assert BatteryModule(adb).get_battery_info() == {"error": "device offline"}


def test_serial_is_forwarded(make_adb):
    adb = make_adb(responses={"dumpsys battery": (True, DUMPSYS_BATTERY)})

    BatteryModule(adb, serial="XYZ").get_battery_info()

    assert adb.calls == [("dumpsys battery", "XYZ")]
