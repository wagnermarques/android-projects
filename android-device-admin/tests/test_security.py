"""Tests for the security audit."""

from src.modules.security import SecurityModule


def test_audit_reports_enabled_flags(make_adb):
    adb = make_adb(
        responses={
            "dumpsys display": (True, "mScreenState=ON"),
            "settings get global adb_enabled": (True, "1"),
            "settings get global development_settings_enabled": (True, "1"),
            "getenforce": (True, "Enforcing"),
            "which su": (True, "/system/bin/su"),
            "dumpsys device_policy": (True, "Device Owner: com.mdm.agent\nother stuff"),
        }
    )

    audit = SecurityModule(adb).run_security_audit()

    assert audit["screen_state"] == "mScreenState=ON"
    assert audit["usb_debugging"] == "Enabled"
    assert audit["developer_options"] == "Enabled"
    assert audit["selinux_mode"] == "Enforcing"
    assert audit["root_access"] == "Detected (Rooted)"
    assert audit["device_owner"] == "Device Owner: com.mdm.agent"


def test_audit_reports_disabled_flags(make_adb):
    adb = make_adb(
        responses={
            "settings get global adb_enabled": (True, "0"),
            "settings get global development_settings_enabled": (True, "null"),
            "which su": (True, ""),
            "dumpsys device_policy": (True, "no owners here"),
        },
        default=(True, ""),
    )

    audit = SecurityModule(adb).run_security_audit()

    assert audit["usb_debugging"] == "Disabled"
    assert audit["developer_options"] == "Disabled"
    assert audit["root_access"] == "Not Rooted / Standard"
    assert audit["device_owner"] == "None configured"


def test_audit_handles_failed_commands(make_adb):
    adb = make_adb(default=(False, ""))

    audit = SecurityModule(adb).run_security_audit()

    assert audit["screen_state"] == "Unknown"
    assert audit["selinux_mode"] == "Unknown"
    assert audit["device_owner"] == "None configured"


def test_audit_returns_all_expected_keys(make_adb):
    audit = SecurityModule(make_adb()).run_security_audit()

    assert set(audit) == {
        "screen_state",
        "usb_debugging",
        "developer_options",
        "selinux_mode",
        "root_access",
        "device_owner",
    }
