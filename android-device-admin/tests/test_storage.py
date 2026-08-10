"""Tests for df parsing and cache clearing."""

from src.modules.storage import StorageModule

DF_OUTPUT = """Filesystem      Size  Used Avail Use% Mounted on
tmpfs           3.7G  1.1M  3.7G   1% /dev
/dev/block/dm-0 4.0G  3.9G  100M  98% /system
/dev/block/dm-4 108G   95G   13G  88% /data
/data/media     108G   95G   13G  88% /storage/emulated
tmpfs           3.7G     0  3.7G   0% /apex
"""


def test_keeps_only_interesting_partitions(make_adb):
    adb = make_adb(responses={"df -h": (True, DF_OUTPUT)})

    partitions = StorageModule(adb).get_storage_info()
    mounted = [p["mounted"] for p in partitions]

    assert "/data" in mounted
    assert "/system" in mounted
    assert "/storage/emulated" in mounted
    assert "/dev" not in mounted
    assert "/apex" not in mounted


def test_parses_columns(make_adb):
    adb = make_adb(responses={"df -h": (True, DF_OUTPUT)})

    data = next(p for p in StorageModule(adb).get_storage_info() if p["mounted"] == "/data")

    assert data["filesystem"] == "/dev/block/dm-4"
    assert data["size"] == "108G"
    assert data["used"] == "95G"
    assert data["free"] == "13G"
    assert data["use_pct"] == "88%"


def test_header_row_is_skipped(make_adb):
    adb = make_adb(responses={"df -h": (True, DF_OUTPUT)})

    assert all(p["filesystem"] != "Filesystem" for p in StorageModule(adb).get_storage_info())


def test_blocksize_style_output_reports_na_percentage(make_adb):
    # Some Android builds print a Blksize column instead of Use%.
    output = "Filesystem       1K-blocks  Used Available Blksize Mounted on\n/dev/block/dm-4  113246208 99614720 13631488 4096 /data\n"
    adb = make_adb(responses={"df -h": (True, output)})

    data = StorageModule(adb).get_storage_info()

    assert len(data) == 1
    assert data[0]["use_pct"] == "N/A"
    assert data[0]["mounted"] == "/data"


def test_returns_empty_on_failure(make_adb):
    adb = make_adb(default=(False, "no device"))

    assert StorageModule(adb).get_storage_info() == []


def test_clear_package_cache_command(make_adb):
    adb = make_adb()

    StorageModule(adb, serial="S1").clear_package_cache("com.example.app")

    assert adb.calls == [("pm trim-caches 100G || pm clear com.example.app", "S1")]
