"""
Android Device class representing an active connected device and its specifications.
"""

from src.core.adb_client import ADBManager


class AndroidDevice:
    """Represents a connected Android device and fetches hardware/software details."""

    def __init__(self, serial: str, adb_manager: ADBManager | None = None):
        self.serial = serial
        self.adb = adb_manager or ADBManager()

    def get_details(self) -> dict[str, str]:
        """Fetch model, brand, Android version, SDK level, architecture, serial."""
        model = self.adb.get_property("ro.product.model", self.serial) or "Unknown Model"
        brand = self.adb.get_property("ro.product.brand", self.serial) or "Unknown Brand"
        manufacturer = self.adb.get_property("ro.product.manufacturer", self.serial) or "Unknown Manufacturer"
        android_ver = self.adb.get_property("ro.build.version.release", self.serial) or "Unknown"
        sdk_level = self.adb.get_property("ro.build.version.sdk", self.serial) or "Unknown"
        abi = self.adb.get_property("ro.product.cpu.abi", self.serial) or "Unknown"
        device_name = self.adb.get_property("net.hostname", self.serial) or model

        # Get IP address
        import re
        ok, ip_out = self.adb.execute_shell("ip route get 1.1.1.1", self.serial)
        ip_addr = "N/A"
        if ok and ip_out:
            match = re.search(r"src\s+([0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)", ip_out)
            if match:
                ip_addr = match.group(1)

        return {
            "serial": self.serial,
            "brand": brand.capitalize(),
            "manufacturer": manufacturer.capitalize(),
            "model": model,
            "android_version": android_ver,
            "sdk_level": sdk_level,
            "abi": abi,
            "ip_address": ip_addr,
            "device_name": device_name,
        }
