"""
Remote UI interaction module (Screenshots, Input key events, Taps, Text injection).
"""

import os
from datetime import datetime
from typing import Optional, Tuple
from src.core.adb_client import ADBManager


class UIControlModule:
    """Simulates hardware buttons, touch events, text input, and takes screenshots."""

    KEYCODES = {
        "POWER": 26,
        "WAKEUP": 224,
        "SLEEP": 223,
        "HOME": 3,
        "BACK": 4,
        "APP_SWITCH": 187,
        "VOLUME_UP": 24,
        "VOLUME_DOWN": 25,
        "MUTE": 164,
        "ENTER": 66,
    }

    def __init__(self, adb_manager: ADBManager, serial: Optional[str] = None):
        self.adb = adb_manager
        self.serial = serial

    def take_screenshot(self, destination_dir: str) -> Tuple[bool, str]:
        """Capture screenshot on Android device and pull to PC."""
        os.makedirs(destination_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        remote_path = f"/sdcard/screenshot_{timestamp}.png"
        local_path = os.path.join(destination_dir, f"screenshot_{timestamp}.png")

        ok, out = self.adb.execute_shell(f"screencap -p {remote_path}", serial=self.serial)
        if not ok:
            return False, f"Screencap failed: {out}"

        pull_ok, pull_out = self.adb.pull_file(remote_path, local_path, serial=self.serial)
        # Clean remote file
        self.adb.execute_shell(f"rm {remote_path}", serial=self.serial)

        if pull_ok:
            return True, f"Screenshot saved to {local_path}"
        return False, pull_out

    def send_key_event(self, key_name_or_code: str) -> Tuple[bool, str]:
        """Send key code event (POWER, HOME, BACK, VOLUME_UP, etc.)."""
        keycode = self.KEYCODES.get(key_name_or_code.upper(), key_name_or_code)
        return self.adb.execute_shell(f"input keyevent {keycode}", serial=self.serial)

    def tap_screen(self, x: int, y: int) -> Tuple[bool, str]:
        """Tap at coordinate (X, Y)."""
        return self.adb.execute_shell(f"input tap {x} {y}", serial=self.serial)

    def swipe_screen(self, start_x: int, start_y: int, end_x: int, end_y: int, duration_ms: int = 300) -> Tuple[bool, str]:
        """Perform touch swipe from (start_x, start_y) to (end_x, end_y)."""
        return self.adb.execute_shell(f"input swipe {start_x} {start_y} {end_x} {end_y} {duration_ms}", serial=self.serial)

    def type_text(self, text: str) -> Tuple[bool, str]:
        """Type text string on focused field."""
        escaped_text = text.replace(" ", "%s").replace("'", "\\'")
        return self.adb.execute_shell(f"input text '{escaped_text}'", serial=self.serial)
