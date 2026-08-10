"""
Storage breakdown and temp/cache cleaning module using df and pm commands.
"""

from typing import Dict, List, Optional, Tuple
from src.core.adb_client import ADBManager


class StorageModule:
    """Manages storage monitoring, disk breakdown, and temp file cleaning."""

    def __init__(self, adb_manager: ADBManager, serial: Optional[str] = None):
        self.adb = adb_manager
        self.serial = serial

    def get_storage_info(self) -> List[Dict[str, str]]:
        """Parses `df -h` output to show disk space across system and user partitions."""
        success, output = self.adb.execute_shell("df -h", serial=self.serial)
        if not success:
            return []

        partitions = []
        lines = output.strip().split("\n")
        header_found = False

        for line in lines:
            parts = line.split()
            if not parts:
                continue
            if "Filesystem" in parts[0] or "Size" in line:
                header_found = True
                continue
            if len(parts) >= 5:
                # Normalizing df output columns: Filesystem, Size, Used, Free, Blksize, Mounted on (or similar)
                filesystem = parts[0]
                size = parts[1]
                used = parts[2]
                free = parts[3]
                use_pct = parts[4] if "%" in parts[4] else (parts[5] if len(parts) > 5 and "%" in parts[5] else "N/A")
                mounted = parts[-1]

                # Filter key partitions for clarity
                if any(p in mounted for p in ["/data", "/sdcard", "/system", "/storage/emulated", "/vendor"]):
                    partitions.append({
                        "filesystem": filesystem,
                        "size": size,
                        "used": used,
                        "free": free,
                        "use_pct": use_pct,
                        "mounted": mounted
                    })

        return partitions

    def clear_package_cache(self, package_name: str) -> Tuple[bool, str]:
        """Clear cache for a specific package."""
        return self.adb.execute_shell(f"pm trim-caches 100G || pm clear {package_name}", serial=self.serial)
