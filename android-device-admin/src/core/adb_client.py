"""
ADB Client Wrapper for executing adb commands via subprocess and pure-python-adb.
"""

import os
import subprocess
from typing import Dict, List, Optional, Tuple
from ppadb.client import Client as AdbClient

from src.utils.logger import logger


class ADBManager:
    """Manages ADB connection, device enumeration, and command execution."""

    def __init__(self, host: str = "127.0.0.1", port: int = 5037):
        self.host = host
        self.port = port
        self.client = AdbClient(host=host, port=port)

    def is_adb_installed(self) -> bool:
        """Check if adb binary is accessible in PATH or Android SDK."""
        try:
            res = subprocess.run(["adb", "version"], capture_output=True, text=True, check=False)
            return res.returncode == 0
        except FileNotFoundError:
            return False

    def list_devices(self) -> List[Dict[str, str]]:
        """Return list of connected ADB devices with serial and state."""
        devices = []
        try:
            res = subprocess.run(["adb", "devices", "-l"], capture_output=True, text=True, check=True)
            lines = res.stdout.strip().split("\n")[1:]  # Skip "List of devices attached"
            for line in lines:
                if not line.strip():
                    continue
                parts = line.split()
                serial = parts[0]
                state = parts[1]
                extra_info = " ".join(parts[2:]) if len(parts) > 2 else ""
                devices.append({
                    "serial": serial,
                    "state": state,
                    "info": extra_info
                })
        except Exception as e:
            logger.error(f"Error listing ADB devices: {e}")
        return devices

    def execute_shell(self, command: str, serial: Optional[str] = None) -> Tuple[bool, str]:
        """Execute adb shell command on a specific device or default device."""
        cmd = ["adb"]
        if serial:
            cmd.extend(["-s", serial])
        cmd.extend(["shell", command])

        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if res.returncode == 0:
                return True, res.stdout.strip()
            else:
                return False, res.stderr.strip() or res.stdout.strip()
        except subprocess.TimeoutExpired:
            return False, "Command timed out after 30 seconds."
        except Exception as e:
            return False, str(e)

    def pull_file(self, remote_path: str, local_path: str, serial: Optional[str] = None) -> Tuple[bool, str]:
        """Pull a file/directory from device to host PC."""
        cmd = ["adb"]
        if serial:
            cmd.extend(["-s", serial])
        cmd.extend(["pull", remote_path, local_path])

        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            if res.returncode == 0:
                return True, res.stdout.strip()
            else:
                return False, res.stderr.strip()
        except Exception as e:
            return False, str(e)

    def push_file(self, local_path: str, remote_path: str, serial: Optional[str] = None) -> Tuple[bool, str]:
        """Push a file/directory from host PC to device."""
        cmd = ["adb"]
        if serial:
            cmd.extend(["-s", serial])
        cmd.extend(["push", local_path, remote_path])

        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            if res.returncode == 0:
                return True, res.stdout.strip()
            else:
                return False, res.stderr.strip()
        except Exception as e:
            return False, str(e)

    def get_property(self, prop_name: str, serial: Optional[str] = None) -> str:
        """Get system property using getprop."""
        success, output = self.execute_shell(f"getprop {prop_name}", serial=serial)
        return output if success else ""
