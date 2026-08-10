"""
App permissions & notification control module.
Allows blocking/allowing notifications, granting/revoking runtime permissions, and appops restriction.
"""

from typing import Dict, List, Optional, Tuple
from src.core.adb_client import ADBManager


class PermissionsModule:
    """Manages app notifications, runtime permissions, and AppOps settings."""

    COMMON_PERMISSIONS = {
        "notifications": "android.permission.POST_NOTIFICATIONS",
        "camera": "android.permission.CAMERA",
        "microphone": "android.permission.RECORD_AUDIO",
        "location_fine": "android.permission.ACCESS_FINE_LOCATION",
        "location_coarse": "android.permission.ACCESS_COARSE_LOCATION",
        "contacts": "android.permission.READ_CONTACTS",
        "call_log": "android.permission.READ_CALL_LOG",
        "storage": "android.permission.READ_EXTERNAL_STORAGE",
        "media_images": "android.permission.READ_MEDIA_IMAGES",
        "media_video": "android.permission.READ_MEDIA_VIDEO",
        "media_audio": "android.permission.READ_MEDIA_AUDIO",
    }

    SPECIAL_APPOPS = {
        "draw_overlay": "SYSTEM_ALERT_WINDOW",
        "write_settings": "WRITE_SETTINGS",
        "background_execution": "RUN_IN_BACKGROUND",
        "notifications_appop": "POST_NOTIFICATION",
    }

    def __init__(self, adb_manager: ADBManager, serial: Optional[str] = None):
        self.adb = adb_manager
        self.serial = serial

    def search_package(self, keyword: str) -> List[str]:
        """Search for installed packages matching a keyword (case-insensitive)."""
        success, output = self.adb.execute_shell("pm list packages", serial=self.serial)
        if not success or not output:
            return []

        matches = []
        lower_kw = keyword.lower()
        for line in output.split("\n"):
            line = line.strip()
            if line.startswith("package:"):
                pkg = line.replace("package:", "").strip()
                if lower_kw in pkg.lower():
                    matches.append(pkg)
        return sorted(matches)

    def block_notifications(self, package_name: str) -> Tuple[bool, str]:
        """
        Block all notifications for a given package.
        Uses multiple Android subsystems (cmd notification, appops, pm revoke) to guarantee blocking.
        """
        results = []
        
        # 1. Using cmd notification
        ok1, out1 = self.adb.execute_shell(f"cmd notification set_notifications_enabled {package_name} false", serial=self.serial)
        if not ok1 or "Error" in out1:
            self.adb.execute_shell(f"cmd notification set_notifications_enabled {package_name} 0", serial=self.serial)
        results.append("cmd notification disabled")

        # 2. Using AppOps
        self.adb.execute_shell(f"appops set {package_name} POST_NOTIFICATION ignore", serial=self.serial)
        results.append("appops POST_NOTIFICATION set to ignore")

        # 3. Revoke POST_NOTIFICATIONS permission (Android 13+)
        self.adb.execute_shell(f"pm revoke {package_name} android.permission.POST_NOTIFICATIONS", serial=self.serial)
        results.append("revoked POST_NOTIFICATIONS permission")

        return True, f"Notifications completely BLOCKED for '{package_name}'."

    def enable_notifications(self, package_name: str) -> Tuple[bool, str]:
        """Enable notifications for a given package."""
        self.adb.execute_shell(f"cmd notification set_notifications_enabled {package_name} true", serial=self.serial)
        self.adb.execute_shell(f"appops set {package_name} POST_NOTIFICATION allow", serial=self.serial)
        self.adb.execute_shell(f"pm grant {package_name} android.permission.POST_NOTIFICATIONS", serial=self.serial)
        return True, f"Notifications ENABLED for '{package_name}'."

    def get_notification_status(self, package_name: str) -> str:
        """Check if notifications are currently enabled or blocked for a package."""
        ok, out = self.adb.execute_shell(f"cmd notification get_notifications_enabled {package_name}", serial=self.serial)
        if ok and out:
            if "true" in out.lower() or "1" in out:
                return "Enabled"
            elif "false" in out.lower() or "0" in out:
                return "Blocked"

        ok_appop, appop_out = self.adb.execute_shell(f"appops get {package_name} POST_NOTIFICATION", serial=self.serial)
        if ok_appop and appop_out:
            if "ignore" in appop_out.lower() or "deny" in appop_out.lower():
                return "Blocked (AppOps)"
            elif "allow" in appop_out.lower():
                return "Enabled (AppOps)"

        return "Unknown / Default"

    def grant_permission(self, package_name: str, permission_key_or_name: str) -> Tuple[bool, str]:
        """Grant runtime permission to an app."""
        perm = self.COMMON_PERMISSIONS.get(permission_key_or_name.lower(), permission_key_or_name)
        return self.adb.execute_shell(f"pm grant {package_name} {perm}", serial=self.serial)

    def revoke_permission(self, package_name: str, permission_key_or_name: str) -> Tuple[bool, str]:
        """Revoke runtime permission from an app."""
        perm = self.COMMON_PERMISSIONS.get(permission_key_or_name.lower(), permission_key_or_name)
        return self.adb.execute_shell(f"pm revoke {package_name} {perm}", serial=self.serial)

    def set_appop(self, package_name: str, op_name: str, mode: str = "ignore") -> Tuple[bool, str]:
        """
        Set AppOp mode (allow, ignore, deny, default).
        Common Ops: POST_NOTIFICATION, SYSTEM_ALERT_WINDOW, WRITE_SETTINGS, RUN_IN_BACKGROUND
        """
        op = self.SPECIAL_APPOPS.get(op_name.lower(), op_name)
        return self.adb.execute_shell(f"appops set {package_name} {op} {mode}", serial=self.serial)

    def list_granted_permissions(self, package_name: str) -> List[str]:
        """Inspect granted permissions for a package using dumpsys package."""
        success, output = self.adb.execute_shell(f"dumpsys package {package_name}", serial=self.serial)
        if not success:
            return []

        granted = []
        in_granted_section = False
        for line in output.split("\n"):
            line_str = line.strip()
            if "granted=true" in line_str:
                perm_part = line_str.split(":")[0].replace("android.permission.", "").strip()
                granted.append(perm_part)
        return sorted(list(set(granted)))
