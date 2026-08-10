# 🤖 Android Device Administration Suite (Option 2: ADB Host Automation)

An automated Python-based administration tool for Android devices over **USB** or **Wi-Fi** using ADB (Android Debug Bridge).

Made with Gemini

---

## ⚡ Quick Start

### 1. Enable Developer Options on your Android Device
1. Open **Settings** → **About phone**.
2. Tap **Build number** 7 times until you see `"You are now a developer!"`.
3. Open **Settings** → **System** (or **Additional settings**) → **Developer options**.
4. Turn ON **USB Debugging** (and optionally **Wireless Debugging**).
5. Plug your phone into your computer via USB and accept the **"Allow USB Debugging?"** prompt on your phone's screen.

---

### 2. Setup Project & Dependencies

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

Or, using the Makefile (creates the venv and installs runtime + dev deps):

```bash
make install
```

---

## 🖥️ Usage

### Interactive Dashboard Mode
To launch the interactive terminal dashboard:
```bash
./venv/bin/python main.py
```

### Direct Command Line Interface (CLI)
You can also run specific administrative tasks directly:

```bash
# View connected device details
./venv/bin/python main.py info

# 🖥️ Open Screen Mirror for Classroom Tutorials (scrcpy)
./venv/bin/python main.py mirror                            # Tutorial mode (show touches + stay awake)
./venv/bin/python main.py mirror --fullscreen               # Fullscreen presentation mode
./venv/bin/python main.py mirror --always-on-top            # Docked window on top
./venv/bin/python main.py mirror --record ./backups/class.mp4 # Record tutorial to MP4 file

# Battery health, temperature, and diagnostics
./venv/bin/python main.py battery

# Storage usage across partitions
./venv/bin/python main.py storage

# Security & Admin Policy Audit
./venv/bin/python main.py audit

# 🔕 Notification Control (Block Minha Claro, YouTube, etc.)
./venv/bin/python main.py notifications block claro
./venv/bin/python main.py notifications block youtube
./venv/bin/python main.py notifications enable youtube
./venv/bin/python main.py notifications status claro

# 🔑 Manage Runtime Permissions & AppOps
./venv/bin/python main.py permissions grant com.example.app camera
./venv/bin/python main.py permissions revoke com.example.app location_fine
./venv/bin/python main.py permissions list claro

# List 3rd-party installed apps
./venv/bin/python main.py apps --type third-party

# Capture device screenshot (saved to ./backups/screenshots)
./venv/bin/python main.py screenshot

# Backup photos, system logs, and installed APKs
./venv/bin/python main.py backup --target all
```

---

## 📶 Wireless ADB (Cable-Free Management)

To connect your phone over Wi-Fi without needing a USB cable:

1. Connect phone and PC to the same Wi-Fi network.
2. Plug phone into PC via USB once to enable TCP port:
   ```bash
   adb tcpip 5555
   ```
3. Disconnect USB cable.
4. Get your phone's IP address (from **Settings → About Phone → Status** or `main.py info`).
5. Connect wirelessly:
   ```bash
   adb connect <PHONE_IP_ADDRESS>:5555
   ```
6. Run `main.py` as usual!

---

## 🧪 Development

All development tasks go through the `Makefile`. Run `make` (or `make help`) to
list them:

```bash
make install    # create ./venv and install runtime + dev dependencies
make test       # run the unit test suite (pytest)
make lint       # ruff check + format check, writes nothing
make format     # auto-fix lint findings and format the code
make coverage   # test suite + coverage report for src/
make check      # lint + test — what CI should run
make run        # launch the interactive CLI
make clean      # remove __pycache__ and tool caches
```

The tests never touch a real device: every module talks to the phone only
through `ADBManager`, so `tests/conftest.py` swaps in a `FakeADB` that records
the adb commands each module builds and returns scripted output. That means the
suite runs in well under a second, with no phone plugged in and no adb server.

Lint/format rules live in `pyproject.toml` (ruff: pycodestyle, pyflakes, import
sorting, bugbear, pyupgrade, simplify).

---

## 📁 Project Structure

```
android-device-admin/
├── main.py                  # CLI and interactive dashboard entrypoint
├── Makefile                 # test / lint / format / run tasks
├── pyproject.toml           # pytest, coverage and ruff configuration
├── requirements.txt         # Dependencies (rich, click, pure-python-adb)
├── requirements-dev.txt     # + pytest, pytest-cov, ruff
├── tests/                   # unit tests (no device required)
│   ├── conftest.py          # FakeADB fixture used by every test module
│   └── test_*.py
└── src/
    ├── core/                # ADB wrapper and device abstractions
    │   ├── adb_client.py
    │   └── device.py
    ├── modules/             # Administration modules
    │   ├── app_manager.py   # App listing, APK extraction, force stop
    │   ├── backup.py        # Photos, documents, logcat, APK backups
    │   ├── battery.py       # Battery diagnostics & temperature
    │   ├── permissions.py   # Notifications, runtime permissions, AppOps
    │   ├── screen_mirror.py # scrcpy mirroring & recording
    │   ├── security.py      # Security audit & policy checks
    │   ├── storage.py       # Storage analysis & cache cleaning
    │   └── ui_control.py    # Remote input simulation & screenshots
    └── utils/
        └── logger.py        # Styled terminal output
```
