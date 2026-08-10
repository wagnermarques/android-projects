"""Tests for the scrcpy integration."""

from src.modules.screen_mirror import ScreenMirrorModule


def fake_scrcpy(monkeypatch, path="/usr/bin/scrcpy"):
    monkeypatch.setattr("src.modules.screen_mirror.shutil.which", lambda name: path)


def capture_popen(monkeypatch):
    calls = []
    monkeypatch.setattr("src.modules.screen_mirror.subprocess.Popen", lambda cmd, **kw: calls.append(cmd))
    return calls


def test_is_scrcpy_installed(make_adb, monkeypatch):
    fake_scrcpy(monkeypatch)
    assert ScreenMirrorModule(make_adb()).is_scrcpy_installed() is True


def test_is_scrcpy_installed_false(make_adb, monkeypatch):
    fake_scrcpy(monkeypatch, path=None)
    assert ScreenMirrorModule(make_adb()).is_scrcpy_installed() is False


def test_launch_without_scrcpy_explains_how_to_install(make_adb, monkeypatch):
    fake_scrcpy(monkeypatch, path=None)

    ok, message = ScreenMirrorModule(make_adb()).launch_mirror()

    assert ok is False
    assert "dnf install scrcpy" in message


def test_launch_default_options(make_adb, monkeypatch):
    fake_scrcpy(monkeypatch)
    calls = capture_popen(monkeypatch)

    ok, _ = ScreenMirrorModule(make_adb(), serial="S1").launch_mirror()

    assert ok is True
    cmd = calls[0]
    assert cmd[:3] == ["/usr/bin/scrcpy", "-s", "S1"]
    assert "--show-touches" in cmd
    assert "--stay-awake" in cmd
    assert "--fullscreen" not in cmd
    assert "--video-bit-rate" in cmd and "8M" in cmd
    assert "--max-fps" in cmd and "60" in cmd


def test_launch_all_flags(make_adb, monkeypatch, tmp_path):
    fake_scrcpy(monkeypatch)
    calls = capture_popen(monkeypatch)
    record = str(tmp_path / "aula.mp4")

    ScreenMirrorModule(make_adb()).launch_mirror(
        fullscreen=True,
        always_on_top=True,
        turn_screen_off=True,
        record_file=record,
        bit_rate_mbps=16,
        max_fps=30,
    )

    cmd = calls[0]
    assert "--fullscreen" in cmd
    assert "--always-on-top" in cmd
    assert "--turn-screen-off" in cmd
    assert cmd[cmd.index("--record") + 1] == record
    assert cmd[cmd.index("--video-bit-rate") + 1] == "16M"
    assert cmd[cmd.index("--max-fps") + 1] == "30"


def test_launch_without_serial_omits_s_flag(make_adb, monkeypatch):
    fake_scrcpy(monkeypatch)
    calls = capture_popen(monkeypatch)

    ScreenMirrorModule(make_adb()).launch_mirror()

    assert "-s" not in calls[0]


def test_launch_reports_spawn_failure(make_adb, monkeypatch):
    fake_scrcpy(monkeypatch)

    def boom(cmd, **kwargs):
        raise OSError("no display")

    monkeypatch.setattr("src.modules.screen_mirror.subprocess.Popen", boom)

    ok, message = ScreenMirrorModule(make_adb()).launch_mirror()

    assert ok is False
    assert "no display" in message
