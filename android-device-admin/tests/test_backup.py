"""Tests for media/document/APK backups and logcat export."""

from src.modules.backup import BackupModule


def test_backup_photos_creates_dir_and_pulls(make_adb, tmp_path):
    adb = make_adb()

    ok, _ = BackupModule(adb, serial="S1").backup_photos(str(tmp_path))

    assert ok is True
    assert (tmp_path / "DCIM_Camera").is_dir()
    assert adb.pulls == [("/sdcard/DCIM/Camera", str(tmp_path / "DCIM_Camera"), "S1")]


def test_backup_documents_creates_dir_and_pulls(make_adb, tmp_path):
    adb = make_adb()

    BackupModule(adb).backup_documents(str(tmp_path))

    assert (tmp_path / "Documents").is_dir()
    assert adb.pulls[0][0] == "/sdcard/Documents"


def test_dump_logcat_writes_file(make_adb, tmp_path):
    adb = make_adb(responses={"logcat": (True, "01-01 00:00:00.000  1  1 I Test: hello")})

    ok, message = BackupModule(adb).dump_system_logcat(str(tmp_path))

    assert ok is True
    written = list(tmp_path.glob("logcat_*.txt"))
    assert len(written) == 1
    assert "hello" in written[0].read_text(encoding="utf-8")
    assert written[0].name in message


def test_dump_logcat_failure_writes_nothing(make_adb, tmp_path):
    adb = make_adb(default=(False, "device offline"))

    ok, message = BackupModule(adb).dump_system_logcat(str(tmp_path))

    assert ok is False
    assert message == "device offline"
    assert list(tmp_path.glob("logcat_*.txt")) == []


def test_backup_all_apks(make_adb, tmp_path):
    adb = make_adb(
        responses={
            "pm list packages": (True, "package:com.a\npackage:com.b\n"),
            "pm path": (True, "package:/data/app/base.apk"),
        }
    )

    ok, message = BackupModule(adb).backup_all_third_party_apks(str(tmp_path))

    assert ok is True
    assert "Backed up 2 of 2" in message
    assert (tmp_path / "APKs").is_dir()
    assert len(adb.pulls) == 2


def test_backup_all_apks_only_lists_third_party(make_adb, tmp_path):
    adb = make_adb(responses={"pm list packages": (True, "package:com.a\n"), "pm path": (True, "package:/x.apk")})

    BackupModule(adb).backup_all_third_party_apks(str(tmp_path))

    assert adb.ran("pm list packages -3")


def test_backup_all_apks_with_no_packages(make_adb, tmp_path):
    adb = make_adb(responses={"pm list packages": (True, "")})

    ok, message = BackupModule(adb).backup_all_third_party_apks(str(tmp_path))

    assert ok is False
    assert "No third-party packages" in message
