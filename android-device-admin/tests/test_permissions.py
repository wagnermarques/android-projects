"""Tests for notification blocking, runtime permissions and AppOps."""

from src.modules.permissions import PermissionsModule

PM_LIST = "package:com.whatsapp\npackage:com.android.chrome\npackage:com.example.whatsapp.clone\n"


def test_search_package_is_case_insensitive_and_sorted(make_adb):
    adb = make_adb(responses={"pm list packages": (True, PM_LIST)})

    matches = PermissionsModule(adb).search_package("WhatsApp")

    assert matches == ["com.example.whatsapp.clone", "com.whatsapp"]


def test_search_package_no_match(make_adb):
    adb = make_adb(responses={"pm list packages": (True, PM_LIST)})

    assert PermissionsModule(adb).search_package("telegram") == []


def test_search_package_on_failure(make_adb):
    adb = make_adb(default=(False, ""))

    assert PermissionsModule(adb).search_package("any") == []


def test_block_notifications_hits_all_three_subsystems(make_adb):
    adb = make_adb()

    ok, message = PermissionsModule(adb, serial="S1").block_notifications("com.example")

    assert ok is True
    assert "com.example" in message
    assert adb.ran("cmd notification set_notifications_enabled com.example false")
    assert adb.ran("appops set com.example POST_NOTIFICATION ignore")
    assert adb.ran("pm revoke com.example android.permission.POST_NOTIFICATIONS")


def test_block_notifications_retries_with_numeric_argument(make_adb):
    # Older Android builds reject the boolean form of the command.
    adb = make_adb(responses={"set_notifications_enabled": (False, "Error: unknown argument")})

    PermissionsModule(adb).block_notifications("com.example")

    assert adb.ran("cmd notification set_notifications_enabled com.example 0")


def test_enable_notifications(make_adb):
    adb = make_adb()

    ok, _ = PermissionsModule(adb).enable_notifications("com.example")

    assert ok is True
    assert adb.ran("cmd notification set_notifications_enabled com.example true")
    assert adb.ran("appops set com.example POST_NOTIFICATION allow")
    assert adb.ran("pm grant com.example android.permission.POST_NOTIFICATIONS")


def test_notification_status_enabled(make_adb):
    adb = make_adb(responses={"get_notifications_enabled": (True, "true")})

    assert PermissionsModule(adb).get_notification_status("com.example") == "Enabled"


def test_notification_status_blocked(make_adb):
    adb = make_adb(responses={"get_notifications_enabled": (True, "false")})

    assert PermissionsModule(adb).get_notification_status("com.example") == "Blocked"


def test_notification_status_falls_back_to_appops(make_adb):
    adb = make_adb(
        responses={
            "get_notifications_enabled": (False, ""),
            "appops get": (True, "POST_NOTIFICATION: ignore"),
        }
    )

    assert PermissionsModule(adb).get_notification_status("com.example") == "Blocked (AppOps)"


def test_notification_status_unknown(make_adb):
    adb = make_adb(default=(False, ""))

    assert PermissionsModule(adb).get_notification_status("com.example") == "Unknown / Default"


def test_grant_permission_resolves_friendly_alias(make_adb):
    adb = make_adb()

    PermissionsModule(adb).grant_permission("com.example", "camera")

    assert adb.ran("pm grant com.example android.permission.CAMERA")


def test_grant_permission_accepts_full_permission_name(make_adb):
    adb = make_adb()

    PermissionsModule(adb).grant_permission("com.example", "android.permission.BLUETOOTH")

    assert adb.ran("pm grant com.example android.permission.BLUETOOTH")


def test_revoke_permission_resolves_alias(make_adb):
    adb = make_adb()

    PermissionsModule(adb).revoke_permission("com.example", "location_fine")

    assert adb.ran("pm revoke com.example android.permission.ACCESS_FINE_LOCATION")


def test_set_appop_resolves_alias_and_mode(make_adb):
    adb = make_adb()

    PermissionsModule(adb).set_appop("com.example", "draw_overlay", mode="deny")

    assert adb.ran("appops set com.example SYSTEM_ALERT_WINDOW deny")


def test_list_granted_permissions_dedupes_and_sorts(make_adb):
    dumpsys = """
    android.permission.CAMERA: granted=true
    android.permission.RECORD_AUDIO: granted=false
    android.permission.ACCESS_FINE_LOCATION: granted=true
    android.permission.CAMERA: granted=true
    """
    adb = make_adb(responses={"dumpsys package": (True, dumpsys)})

    granted = PermissionsModule(adb).list_granted_permissions("com.example")

    assert granted == ["ACCESS_FINE_LOCATION", "CAMERA"]


def test_list_granted_permissions_on_failure(make_adb):
    adb = make_adb(default=(False, ""))

    assert PermissionsModule(adb).list_granted_permissions("com.example") == []
