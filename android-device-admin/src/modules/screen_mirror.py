"""
Screen Mirroring & Classroom Tutorial module integrating scrcpy.
"""

import shutil
import subprocess
from typing import Dict, List, Optional, Tuple
from src.core.adb_client import ADBManager


class ScreenMirrorModule:
    """Handles scrcpy integration for device screen mirroring, tutorials, and recording."""

    def __init__(self, adb_manager: ADBManager, serial: Optional[str] = None):
        self.adb = adb_manager
        self.serial = serial

    def is_scrcpy_installed(self) -> bool:
        """Check if scrcpy executable is installed in PATH."""
        return shutil.which("scrcpy") is not None

    def launch_mirror(
        self,
        fullscreen: bool = False,
        show_touches: bool = True,
        stay_awake: bool = True,
        always_on_top: bool = False,
        turn_screen_off: bool = False,
        record_file: Optional[str] = None,
        bit_rate_mbps: int = 8,
        max_fps: int = 60,
    ) -> Tuple[bool, str]:
        """
        Launch scrcpy with custom options tailored for classroom presentations and tutorials.
        """
        scrcpy_bin = shutil.which("scrcpy")
        if not scrcpy_bin:
            return (
                False,
                "scrcpy is not installed on your system.\n"
                "To install it on Fedora Linux, run:\n"
                "  sudo dnf install scrcpy\n\n"
                "Or via Flatpak:\n"
                "  flatpak install flathub fr.romainvigier.scrcpy"
            )

        cmd = [scrcpy_bin]
        if self.serial:
            cmd.extend(["-s", self.serial])

        if fullscreen:
            cmd.append("--fullscreen")
        if show_touches:
            cmd.append("--show-touches")
        if stay_awake:
            cmd.append("--stay-awake")
        if always_on_top:
            cmd.append("--always-on-top")
        if turn_screen_off:
            cmd.append("--turn-screen-off")
        if record_file:
            cmd.extend(["--record", record_file])

        if bit_rate_mbps:
            cmd.extend(["--video-bit-rate", f"{bit_rate_mbps}M"])
        if max_fps:
            cmd.extend(["--max-fps", str(max_fps)])

        try:
            # Spawn scrcpy in non-blocking background process
            subprocess.Popen(cmd)
            return True, f"Screen mirror launched successfully (Command: {' '.join(cmd)})"
        except Exception as e:
            return False, f"Failed to launch scrcpy: {str(e)}"
