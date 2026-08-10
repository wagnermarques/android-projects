"""Tests for AndroidDevice detail collection."""

from src.core.device import AndroidDevice


def test_get_details_maps_properties(make_adb):
    adb = make_adb(
        properties={
            "ro.product.model": "Pixel 7",
            "ro.product.brand": "google",
            "ro.product.manufacturer": "google",
            "ro.build.version.release": "14",
            "ro.build.version.sdk": "34",
            "ro.product.cpu.abi": "arm64-v8a",
            "net.hostname": "pixel7",
        },
        responses={"ip route": (True, "192.168.0.42")},
    )

    details = AndroidDevice("SER123", adb).get_details()

    assert details["serial"] == "SER123"
    assert details["model"] == "Pixel 7"
    assert details["brand"] == "Google"  # capitalized by get_details
    assert details["manufacturer"] == "Google"
    assert details["android_version"] == "14"
    assert details["sdk_level"] == "34"
    assert details["abi"] == "arm64-v8a"
    assert details["device_name"] == "pixel7"
    assert details["ip_address"] == "192.168.0.42"


def test_get_details_falls_back_when_properties_missing(make_adb):
    adb = make_adb(properties={}, default=(False, ""))

    details = AndroidDevice("SER123", adb).get_details()

    assert details["model"] == "Unknown Model"
    assert details["brand"] == "Unknown brand"  # capitalize() lowercases the tail
    assert details["android_version"] == "Unknown"
    assert details["ip_address"] == "N/A"


def test_device_name_falls_back_to_model(make_adb):
    adb = make_adb(properties={"ro.product.model": "Moto G"})

    details = AndroidDevice("SER123", adb).get_details()

    assert details["device_name"] == "Moto G"


def test_serial_is_forwarded_to_every_call(make_adb):
    adb = make_adb(properties={"ro.product.model": "Pixel"})

    AndroidDevice("MYSERIAL", adb).get_details()

    assert all(serial == "MYSERIAL" for _, serial in adb.calls)
