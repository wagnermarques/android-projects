"""Tests for package listing, install/uninstall and APK extraction."""

import pytest

from src.modules.app_manager import AppManagerModule

PM_LIST = "package:com.whatsapp\npackage:com.android.chrome\npackage:br.com.fzlsoft.app\n"


@pytest.mark.parametrize(
    ("filter_type", "expected_flag"),
    [
        ("third-party", "-3"),
        ("system", "-s"),
        ("disabled", "-d"),
        ("all", ""),
    ],
)
def test_list_packages_uses_right_flag(make_adb, filter_type, expected_flag):
    adb = make_adb(responses={"pm list packages": (True, PM_LIST)})

    AppManagerModule(adb).list_packages(filter_type=filter_type)

    assert adb.commands[0].strip() == f"pm list packages {expected_flag}".strip()


def test_list_packages_strips_prefix_and_sorts(make_adb):
    adb = make_adb(responses={"pm list packages": (True, PM_LIST)})

    packages = AppManagerModule(adb).list_packages()

    assert packages == ["br.com.fzlsoft.app", "com.android.chrome", "com.whatsapp"]


def test_list_packages_ignores_noise_lines(make_adb):
    adb = make_adb(responses={"pm list packages": (True, "warning: something\npackage:com.a\n\n")})

    assert AppManagerModule(adb).list_packages() == ["com.a"]


def test_list_packages_empty_on_failure(make_adb):
    adb = make_adb(default=(False, "error"))

    assert AppManagerModule(adb).list_packages() == []


def test_uninstall_keep_data_flag(make_adb):
    adb = make_adb()

    AppManagerModule(adb).uninstall_app("com.example", keep_data=True)

    assert adb.ran("pm uninstall -k com.example")


def test_force_stop_and_clear_data(make_adb):
    adb = make_adb()
    manager = AppManagerModule(adb, serial="S1")

    manager.force_stop_app("com.example")
    manager.clear_app_data("com.example")

    assert adb.calls == [
        ("am force-stop com.example", "S1"),
        ("pm clear com.example", "S1"),
    ]


def test_extract_apk_pulls_resolved_path(make_adb, tmp_path):
    adb = make_adb(responses={"pm path": (True, "package:/data/app/com.example/base.apk")})

    ok, _ = AppManagerModule(adb, serial="S1").extract_apk("com.example", str(tmp_path))

    assert ok is True
    remote, local, serial = adb.pulls[0]
    assert remote == "/data/app/com.example/base.apk"
    assert local == str(tmp_path / "com.example.apk")
    assert serial == "S1"


def test_extract_apk_uses_first_path_for_split_apks(make_adb, tmp_path):
    output = "package:/data/app/com.example/base.apk\npackage:/data/app/com.example/split_config.apk"
    adb = make_adb(responses={"pm path": (True, output)})

    AppManagerModule(adb).extract_apk("com.example", str(tmp_path))

    assert adb.pulls[0][0] == "/data/app/com.example/base.apk"


def test_extract_apk_fails_when_package_not_found(make_adb, tmp_path):
    adb = make_adb(responses={"pm path": (False, "")})

    ok, message = AppManagerModule(adb).extract_apk("com.missing", str(tmp_path))

    assert ok is False
    assert "com.missing" in message
    assert adb.pulls == []


def test_install_apk_success(make_adb, monkeypatch, tmp_path):
    calls = []

    class Result:
        returncode = 0
        stdout = "Performing Streamed Install\nSuccess\n"
        stderr = ""

    def fake_run(cmd, **kwargs):
        calls.append(cmd)
        return Result()

    monkeypatch.setattr("subprocess.run", fake_run)
    apk = tmp_path / "app.apk"
    apk.write_text("not a real apk")

    ok, message = AppManagerModule(make_adb(), serial="S1").install_apk(str(apk))

    assert ok is True
    assert message == "Successfully installed APK."
    assert calls[0] == ["adb", "-s", "S1", "install", "-r", str(apk)]


def test_install_apk_failure_reports_output(make_adb, monkeypatch, tmp_path):
    class Result:
        returncode = 1
        stdout = "Failure [INSTALL_FAILED_INVALID_APK]"
        stderr = ""

    monkeypatch.setattr("subprocess.run", lambda cmd, **kwargs: Result())

    ok, message = AppManagerModule(make_adb()).install_apk(str(tmp_path / "app.apk"))

    assert ok is False
    assert "INSTALL_FAILED_INVALID_APK" in message


def test_install_apk_without_reinstall_flag(make_adb, monkeypatch, tmp_path):
    calls = []

    class Result:
        returncode = 0
        stdout = "Success"
        stderr = ""

    def fake_run(cmd, **kwargs):
        calls.append(cmd)
        return Result()

    monkeypatch.setattr("subprocess.run", fake_run)

    AppManagerModule(make_adb()).install_apk(str(tmp_path / "app.apk"), reinstall=False)

    assert "-r" not in calls[0]
