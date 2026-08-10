"""
Application management module for listing, installing, uninstalling, and inspecting packages.
"""

from typing import List, Optional, Tuple
from src.core.adb_client import ADBManager


class AppManagerModule:
    """Handles app inventory, installation, force-stop, data reset, and APK extraction."""

    def __init__(self, adb_manager: ADBManager, serial: Optional[str] = None):
        self.adb = adb_manager
        self.serial = serial

    def list_packages(self, filter_type: str = "third-party") -> List[str]:
        """
        List packages on device.
        filter_type options: 'third-party' (-3), 'system' (-s), 'disabled' (-d), 'all' ()
        """
        flag = ""
        if filter_type == "third-party":
            flag = "-3"
        elif filter_type == "system":
            flag = "-s"
        elif filter_type == "disabled":
            flag = "-d"

        success, output = self.adb.execute_shell(f"pm list packages {flag}", serial=self.serial)
        if not success:
            return []

        packages = []
        for line in output.split("\n"):
            line = line.strip()
            if line.startswith("package:"):
                packages.append(line.replace("package:", "").strip())
        return sorted(packages)

    def install_apk(self, local_apk_path: str, reinstall: bool = True) -> Tuple[bool, str]:
        """Install an APK from host PC onto the Android device."""
        cmd = ["adb"]
        if self.serial:
            cmd.extend(["-s", self.serial])
        cmd.append("install")
        if reinstall:
            cmd.append("-r")
        cmd.append(local_apk_path)

        import subprocess
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            if res.returncode == 0 and "Success" in res.stdout:
                return True, "Successfully installed APK."
            else:
                return False, res.stdout or res.stderr
        except Exception as e:
            return False, str(e)

    def uninstall_app(self, package_name: str, keep_data: bool = False) -> Tuple[bool, str]:
        """Uninstall a package from the device."""
        cmd = f"pm uninstall {'-k' if keep_data else ''} {package_name}"
        return self.adb.execute_shell(cmd, serial=self.serial)

    def force_stop_app(self, package_name: str) -> Tuple[bool, str]:
        """Force stop a running package."""
        return self.adb.execute_shell(f"am force-stop {package_name}", serial=self.serial)

    def clear_app_data(self, package_name: str) -> Tuple[bool, str]:
        """Clear user data and cache of a package."""
        return self.adb.execute_shell(f"pm clear {package_name}", serial=self.serial)

    def extract_apk(self, package_name: str, local_output_dir: str) -> Tuple[bool, str]:
        """Extract installed app APK file to host PC."""
        success, path_out = self.adb.execute_shell(f"pm path {package_name}", serial=self.serial)
        if not success or not path_out:
            return False, f"Could not locate package path for {package_name}"

        remote_apk_path = path_out.split("\n")[0].replace("package:", "").strip()
        import os
        os.makedirs(local_output_dir, exist_ok=True)
        local_apk_file = os.path.join(local_output_dir, f"{package_name}.apk")
        
        return self.adb.pull_file(remote_apk_path, local_apk_file, serial=self.serial)
