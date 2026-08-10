"""
Security audit and device owner policy status module.
"""

from typing import Dict, Optional
from src.core.adb_client import ADBManager


class SecurityModule:
    """Performs security audits, verifies lock screen state, developer options, and admin policies."""

    def __init__(self, adb_manager: ADBManager, serial: Optional[str] = None):
        self.adb = adb_manager
        self.serial = serial

    def run_security_audit(self) -> Dict[str, str]:
        """Audit security settings across system properties, settings db, and dpm."""
        audit_results = {}

        # Check screen lock / display state
        ok, screen_out = self.adb.execute_shell("dumpsys display | grep -E 'mScreenState|mPowerState'", serial=self.serial)
        audit_results["screen_state"] = screen_out.strip() if ok else "Unknown"

        # Check ADB debugging state
        ok, adb_enabled = self.adb.execute_shell("settings get global adb_enabled", serial=self.serial)
        audit_results["usb_debugging"] = "Enabled" if adb_enabled.strip() == "1" else "Disabled"

        # Check Development settings state
        ok, dev_enabled = self.adb.execute_shell("settings get global development_settings_enabled", serial=self.serial)
        audit_results["developer_options"] = "Enabled" if dev_enabled.strip() == "1" else "Disabled"

        # Check SELinux status
        ok, selinux = self.adb.execute_shell("getenv enforce || getenforce", serial=self.serial)
        audit_results["selinux_mode"] = selinux.strip() if ok else "Unknown"

        # Check root access (su)
        ok, su_check = self.adb.execute_shell("which su || which magisk", serial=self.serial)
        audit_results["root_access"] = "Detected (Rooted)" if ok and su_check.strip() else "Not Rooted / Standard"

        # Check Device Owners / Device Admins
        ok, dpm_out = self.adb.execute_shell("dumpsys device_policy", serial=self.serial)
        if ok and "Device Owner:" in dpm_out:
            owner_line = [line for line in dpm_out.split("\n") if "Device Owner:" in line]
            audit_results["device_owner"] = owner_line[0].strip()
        else:
            audit_results["device_owner"] = "None configured"

        return audit_results
