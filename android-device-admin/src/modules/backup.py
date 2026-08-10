"""
Backup and log export module for media, documents, APKs, and system logcat logs.
"""

import os
from datetime import datetime
from typing import Optional, Tuple
from src.core.adb_client import ADBManager
from src.modules.app_manager import AppManagerModule


class BackupModule:
    """Manages file backups, media extraction, and log collection."""

    def __init__(self, adb_manager: ADBManager, serial: Optional[str] = None):
        self.adb = adb_manager
        self.serial = serial

    def backup_photos(self, destination_dir: str) -> Tuple[bool, str]:
        """Pull camera photos from /sdcard/DCIM/Camera to local PC."""
        target_dir = os.path.join(destination_dir, "DCIM_Camera")
        os.makedirs(target_dir, exist_ok=True)
        return self.adb.pull_file("/sdcard/DCIM/Camera", target_dir, serial=self.serial)

    def backup_documents(self, destination_dir: str) -> Tuple[bool, str]:
        """Pull Documents directory from /sdcard/Documents to local PC."""
        target_dir = os.path.join(destination_dir, "Documents")
        os.makedirs(target_dir, exist_ok=True)
        return self.adb.pull_file("/sdcard/Documents", target_dir, serial=self.serial)

    def dump_system_logcat(self, destination_dir: str) -> Tuple[bool, str]:
        """Export current logcat buffer to a timestamped file."""
        os.makedirs(destination_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = os.path.join(destination_dir, f"logcat_{timestamp}.txt")

        success, logs = self.adb.execute_shell("logcat -d -v threadtime", serial=self.serial)
        if success:
            with open(log_file, "w", encoding="utf-8") as f:
                f.write(logs)
            return True, f"Logcat dumped successfully to {log_file}"
        else:
            return False, logs

    def backup_all_third_party_apks(self, destination_dir: str) -> Tuple[bool, str]:
        """Backup all installed 3rd-party applications' APK files."""
        app_mgr = AppManagerModule(self.adb, serial=self.serial)
        packages = app_mgr.list_packages(filter_type="third-party")
        if not packages:
            return False, "No third-party packages found to backup."

        apks_dir = os.path.join(destination_dir, "APKs")
        os.makedirs(apks_dir, exist_ok=True)
        backed_up = 0

        for pkg in packages:
            ok, _ = app_mgr.extract_apk(pkg, apks_dir)
            if ok:
                backed_up += 1

        return True, f"Backed up {backed_up} of {len(packages)} third-party APKs to {apks_dir}"
