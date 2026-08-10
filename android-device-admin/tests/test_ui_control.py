"""Tests for remote input and screenshots."""

import pytest

from src.modules.ui_control import UIControlModule


@pytest.mark.parametrize(
    ("name", "code"),
    [("HOME", 3), ("home", 3), ("BACK", 4), ("POWER", 26), ("VOLUME_UP", 24)],
)
def test_send_key_event_resolves_names(make_adb, name, code):
    adb = make_adb()

    UIControlModule(adb).send_key_event(name)

    assert adb.ran(f"input keyevent {code}")


def test_send_key_event_accepts_raw_code(make_adb):
    adb = make_adb()

    UIControlModule(adb).send_key_event("82")

    assert adb.ran("input keyevent 82")


def test_tap_and_swipe(make_adb):
    adb = make_adb()
    ui = UIControlModule(adb, serial="S1")

    ui.tap_screen(100, 250)
    ui.swipe_screen(10, 20, 30, 40, duration_ms=500)

    assert adb.calls == [
        ("input tap 100 250", "S1"),
        ("input swipe 10 20 30 40 500", "S1"),
    ]


def test_type_text_escapes_spaces(make_adb):
    adb = make_adb()

    UIControlModule(adb).type_text("hello world")

    assert adb.ran("input text 'hello%sworld'")


def test_type_text_escapes_single_quote(make_adb):
    adb = make_adb()

    UIControlModule(adb).type_text("it's")

    assert adb.ran("input text 'it\\'s'")


def test_take_screenshot_captures_pulls_and_cleans_up(make_adb, tmp_path):
    adb = make_adb()

    ok, message = UIControlModule(adb, serial="S1").take_screenshot(str(tmp_path))

    assert ok is True
    assert str(tmp_path) in message
    assert adb.ran("screencap -p /sdcard/screenshot_")
    assert adb.ran("rm /sdcard/screenshot_")
    assert len(adb.pulls) == 1


def test_take_screenshot_creates_destination_dir(make_adb, tmp_path):
    destination = tmp_path / "nested" / "shots"
    adb = make_adb()

    UIControlModule(adb).take_screenshot(str(destination))

    assert destination.is_dir()


def test_take_screenshot_fails_when_screencap_fails(make_adb, tmp_path):
    adb = make_adb(responses={"screencap": (False, "Permission denied")})

    ok, message = UIControlModule(adb).take_screenshot(str(tmp_path))

    assert ok is False
    assert "Permission denied" in message
    assert adb.pulls == []
