"""Tests for the ADBManager subprocess wrapper."""

import subprocess

import pytest

from src.core.adb_client import ADBManager


class FakeCompleted:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


@pytest.fixture
def manager():
    return ADBManager()


def patch_run(monkeypatch, result, recorder=None):
    """Replace subprocess.run inside adb_client with a canned result."""

    def fake_run(cmd, **kwargs):
        if recorder is not None:
            recorder.append(cmd)
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr("src.core.adb_client.subprocess.run", fake_run)


def test_is_adb_installed_true(manager, monkeypatch):
    patch_run(monkeypatch, FakeCompleted(returncode=0, stdout="Android Debug Bridge version 1.0.41"))
    assert manager.is_adb_installed() is True


def test_is_adb_installed_false_when_binary_missing(manager, monkeypatch):
    patch_run(monkeypatch, FileNotFoundError("adb"))
    assert manager.is_adb_installed() is False


def test_is_adb_installed_false_on_nonzero_exit(manager, monkeypatch):
    patch_run(monkeypatch, FakeCompleted(returncode=1))
    assert manager.is_adb_installed() is False


def test_list_devices_parses_output(manager, monkeypatch):
    stdout = (
        "List of devices attached\n"
        "emulator-5554\tdevice product:sdk_gphone64_x86_64 model:sdk_gphone64\n"
        "R58M12ABCDE\tunauthorized\n"
    )
    patch_run(monkeypatch, FakeCompleted(stdout=stdout))

    devices = manager.list_devices()

    assert len(devices) == 2
    assert devices[0]["serial"] == "emulator-5554"
    assert devices[0]["state"] == "device"
    assert "model:sdk_gphone64" in devices[0]["info"]
    assert devices[1] == {"serial": "R58M12ABCDE", "state": "unauthorized", "info": ""}


def test_list_devices_empty_when_none_attached(manager, monkeypatch):
    patch_run(monkeypatch, FakeCompleted(stdout="List of devices attached\n\n"))
    assert manager.list_devices() == []


def test_list_devices_returns_empty_on_error(manager, monkeypatch):
    patch_run(monkeypatch, OSError("adb server died"))
    assert manager.list_devices() == []


def test_execute_shell_success(manager, monkeypatch):
    calls = []
    patch_run(monkeypatch, FakeCompleted(stdout="  hello  \n"), recorder=calls)

    ok, out = manager.execute_shell("echo hello")

    assert (ok, out) == (True, "hello")
    assert calls[0] == ["adb", "shell", "echo hello"]


def test_execute_shell_includes_serial(manager, monkeypatch):
    calls = []
    patch_run(monkeypatch, FakeCompleted(stdout="ok"), recorder=calls)

    manager.execute_shell("getprop ro.product.model", serial="emulator-5554")

    assert calls[0] == ["adb", "-s", "emulator-5554", "shell", "getprop ro.product.model"]


def test_execute_shell_failure_prefers_stderr(manager, monkeypatch):
    patch_run(monkeypatch, FakeCompleted(returncode=1, stdout="partial", stderr="permission denied"))

    ok, out = manager.execute_shell("pm uninstall com.example")

    assert ok is False
    assert out == "permission denied"


def test_execute_shell_failure_falls_back_to_stdout(manager, monkeypatch):
    patch_run(monkeypatch, FakeCompleted(returncode=1, stdout="Failure [NOT_INSTALLED]", stderr=""))

    ok, out = manager.execute_shell("pm uninstall com.example")

    assert ok is False
    assert out == "Failure [NOT_INSTALLED]"


def test_execute_shell_timeout(manager, monkeypatch):
    patch_run(monkeypatch, subprocess.TimeoutExpired(cmd="adb", timeout=30))

    ok, out = manager.execute_shell("sleep 999")

    assert ok is False
    assert "timed out" in out.lower()


def test_pull_file_builds_command(manager, monkeypatch):
    calls = []
    patch_run(monkeypatch, FakeCompleted(stdout="1 file pulled"), recorder=calls)

    ok, out = manager.pull_file("/sdcard/a.txt", "/tmp/a.txt", serial="abc")

    assert ok is True
    assert calls[0] == ["adb", "-s", "abc", "pull", "/sdcard/a.txt", "/tmp/a.txt"]


def test_push_file_builds_command(manager, monkeypatch):
    calls = []
    patch_run(monkeypatch, FakeCompleted(stdout="1 file pushed"), recorder=calls)

    ok, _ = manager.push_file("/tmp/a.txt", "/sdcard/a.txt")

    assert ok is True
    assert calls[0] == ["adb", "push", "/tmp/a.txt", "/sdcard/a.txt"]


def test_get_property_returns_value(manager, monkeypatch):
    patch_run(monkeypatch, FakeCompleted(stdout="Pixel 7\n"))
    assert manager.get_property("ro.product.model") == "Pixel 7"


def test_get_property_returns_empty_on_failure(manager, monkeypatch):
    patch_run(monkeypatch, FakeCompleted(returncode=1, stderr="error"))
    assert manager.get_property("ro.product.model") == ""
