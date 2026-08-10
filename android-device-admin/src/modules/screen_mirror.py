"""
Screen Mirroring & Classroom Tutorial module integrating scrcpy and built-in web mirror fallback.
"""

import json
import os
import shutil
import socket
import subprocess
import threading
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Dict, List, Optional, Tuple

from src.core.adb_client import ADBManager


class WebMirrorHandler(BaseHTTPRequestHandler):
    """HTTP handler serving live screencaps and interactive touch controls over web browser."""
    serial: Optional[str] = None
    adb_manager: Optional[ADBManager] = None

    def log_message(self, format, *args):
        pass

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Android Web Screen Mirror</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
            background: #0f172a;
            color: #f8fafc;
            display: flex;
            flex-direction: column;
            align-items: center;
            min-height: 100vh;
            padding: 20px;
        }
        header {
            margin-bottom: 20px;
            text-align: center;
        }
        h1 { font-size: 1.5rem; color: #38bdf8; font-weight: 600; }
        p { color: #94a3b8; font-size: 0.9rem; margin-top: 4px; }
        .container {
            display: flex;
            gap: 20px;
            background: #1e293b;
            padding: 20px;
            border-radius: 16px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.5);
            border: 1px solid #334155;
            max-width: 900px;
            width: 100%;
            justify-content: center;
            flex-wrap: wrap;
        }
        .screen-wrapper {
            position: relative;
            background: #000;
            border-radius: 12px;
            overflow: hidden;
            border: 2px solid #475569;
            box-shadow: 0 0 15px rgba(56, 189, 248, 0.2);
            cursor: pointer;
            line-height: 0;
        }
        #screen-img {
            max-height: 75vh;
            max-width: 100%;
            height: auto;
            display: block;
            user-select: none;
            -webkit-user-drag: none;
        }
        .controls {
            display: flex;
            flex-direction: column;
            gap: 12px;
            justify-content: center;
            min-width: 180px;
        }
        .btn {
            background: #334155;
            color: #f8fafc;
            border: 1px solid #475569;
            padding: 12px 16px;
            border-radius: 8px;
            font-size: 0.95rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
            display: flex;
            align-items: center;
            gap: 8px;
            justify-content: center;
        }
        .btn:hover {
            background: #0284c7;
            border-color: #38bdf8;
            transform: translateY(-2px);
        }
        .btn:active {
            transform: translateY(0);
        }
        .status-dot {
            width: 8px;
            height: 8px;
            background: #22c55e;
            border-radius: 50%;
            display: inline-block;
            box-shadow: 0 0 8px #22c55e;
        }
    </style>
</head>
<body>
    <header>
        <h1>📱 Android Device Web Screen Mirror</h1>
        <p><span class="status-dot"></span> Live ADB Stream & Interactive Touch Control</p>
    </header>
    <div class="container">
        <div class="screen-wrapper" id="screen-container">
            <img id="screen-img" src="/screen.png" alt="Device Screen Loading...">
        </div>
        <div class="controls">
            <button class="btn" onclick="sendKey('HOME')">🏠 Home</button>
            <button class="btn" onclick="sendKey('BACK')">◀ Back</button>
            <button class="btn" onclick="sendKey('APP_SWITCH')">🔳 Recent Apps</button>
            <button class="btn" onclick="sendKey('POWER')">⚡ Power</button>
            <button class="btn" onclick="sendKey('VOLUME_UP')">🔊 Vol +</button>
            <button class="btn" onclick="sendKey('VOLUME_DOWN')">🔉 Vol -</button>
            <button class="btn" style="background:#0f766e;" onclick="refreshScreen()">🔄 Refresh Screen</button>
        </div>
    </div>
    <script>
        const img = document.getElementById('screen-img');
        let isRefreshing = false;

        function refreshScreen() {
            if (isRefreshing) return;
            isRefreshing = true;
            const tempImg = new Image();
            tempImg.src = '/screen.png?t=' + Date.now();
            tempImg.onload = () => {
                img.src = tempImg.src;
                isRefreshing = false;
            };
            tempImg.onerror = () => { isRefreshing = false; };
        }

        // Auto refresh screen every 400ms
        setInterval(refreshScreen, 400);

        img.addEventListener('click', (e) => {
            const rect = img.getBoundingClientRect();
            const clickX = e.clientX - rect.left;
            const clickY = e.clientY - rect.top;
            
            const pctX = clickX / rect.width;
            const pctY = clickY / rect.height;

            fetch(`/tap?px=${pctX}&py=${pctY}`, { method: 'POST' })
                .then(() => setTimeout(refreshScreen, 150));
        });

        function sendKey(key) {
            fetch(`/key?code=${key}`, { method: 'POST' })
                .then(() => setTimeout(refreshScreen, 150));
        }
    </script>
</body>
</html>"""
            self.wfile.write(html_content.encode("utf-8"))

        elif parsed.path == "/screen.png":
            cmd = ["adb"]
            if self.serial:
                cmd.extend(["-s", self.serial])
            cmd.extend(["exec-out", "screencap", "-p"])
            try:
                res = subprocess.run(cmd, capture_output=True, timeout=5)
                if res.returncode == 0 and res.stdout:
                    self.send_response(200)
                    self.send_header("Content-Type", "image/png")
                    self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
                    self.end_headers()
                    self.wfile.write(res.stdout)
                    return
            except Exception:
                pass

            self.send_error(500, "Failed to capture screen.")

        elif parsed.path in ("/tap", "/key"):
            self.send_response(200)
            self.end_headers()
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/tap":
            qs = urllib.parse.parse_qs(parsed.query)
            px = float(qs.get("px", [0])[0])
            py = float(qs.get("py", [0])[0])

            if self.adb_manager and self.serial:
                ok, out = self.adb_manager.execute_shell("wm size", self.serial)
                if ok and "Physical size:" in out:
                    size_str = out.split("Physical size:")[1].strip().split()[0]
                    w, h = map(int, size_str.split("x"))
                else:
                    w, h = 1080, 2400
                abs_x = int(px * w)
                abs_y = int(py * h)
                self.adb_manager.execute_shell(f"input tap {abs_x} {abs_y}", self.serial)

            self.send_response(200)
            self.end_headers()

        elif parsed.path == "/key":
            qs = urllib.parse.parse_qs(parsed.query)
            code = qs.get("code", ["HOME"])[0]
            if self.adb_manager and self.serial:
                self.adb_manager.execute_shell(f"input keyevent KEYCODE_{code}", self.serial)

            self.send_response(200)
            self.end_headers()
        else:
            self.send_error(404, "Not Found")


class ScreenMirrorModule:
    """Handles scrcpy integration & fallback web screen mirror for device presentations."""

    def __init__(self, adb_manager: ADBManager, serial: Optional[str] = None):
        self.adb = adb_manager
        self.serial = serial
        self.web_server: Optional[HTTPServer] = None
        self.web_thread: Optional[threading.Thread] = None

    def is_scrcpy_installed(self) -> bool:
        """Check if scrcpy executable is installed in PATH."""
        return shutil.which("scrcpy") is not None

    def get_install_instructions(self) -> str:
        """Return installation commands for scrcpy on Fedora Linux and other distros."""
        return (
            "📌 How to install scrcpy on Fedora Linux:\n\n"
            " Option A (via Snap - Recommended):\n"
            "   sudo snap install scrcpy\n\n"
            " Option B (via Fedora COPR Repository):\n"
            "   sudo dnf copr enable ztools/scrcpy -y\n"
            "   sudo dnf install scrcpy -y\n\n"
            " Option C (via Flatpak):\n"
            "   flatpak install flathub fr.romainvigier.scrcpy\n"
        )

    def launch_web_mirror(self, port: int = 8080) -> Tuple[bool, str]:
        """Launch built-in web browser screen mirror fallback."""
        try:
            WebMirrorHandler.serial = self.serial
            WebMirrorHandler.adb_manager = self.adb

            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            if s.connect_ex(("127.0.0.1", port)) == 0:
                s.close()
                port = 8081

            self.web_server = HTTPServer(("127.0.0.1", port), WebMirrorHandler)
            self.web_thread = threading.Thread(target=self.web_server.serve_forever, daemon=True)
            self.web_thread.start()

            url = f"http://127.0.0.1:{port}"
            webbrowser.open(url)
            return True, f"Web Mirror started! Opening browser at: {url}"
        except Exception as e:
            return False, f"Failed to start Web Mirror: {str(e)}"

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
            return False, self.get_install_instructions()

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
            subprocess.Popen(cmd)
            return True, f"Screen mirror launched successfully (Command: {' '.join(cmd)})"
        except Exception as e:
            return False, f"Failed to launch scrcpy: {str(e)}"
