#!/usr/bin/env str python3
"""
Android Device Admin CLI & Interactive Dashboard
Automate Android administration tasks via ADB.
"""

import sys

import click
from rich.prompt import Prompt
from rich.table import Table

from src.core.adb_client import ADBManager
from src.core.device import AndroidDevice
from src.modules.app_manager import AppManagerModule
from src.modules.backup import BackupModule
from src.modules.battery import BatteryModule
from src.modules.permissions import PermissionsModule
from src.modules.screen_mirror import ScreenMirrorModule
from src.modules.security import SecurityModule
from src.modules.storage import StorageModule
from src.modules.ui_control import UIControlModule
from src.utils.logger import console, print_header

adb_mgr = ADBManager()


def select_device(serial: str = None) -> str:
    """Ensure an active device is selected."""
    devices = adb_mgr.list_devices()
    if not devices:
        console.print("[bold red]No connected Android devices detected![/bold red]")
        console.print(
            "Please check:\n 1. USB cable connection or Wi-Fi debugging IP\n 2. Developer Options -> USB Debugging is ON\n 3. Accept 'Allow USB Debugging' prompt on device screen."
        )
        sys.exit(1)

    if serial:
        found = [d for d in devices if d["serial"] == serial]
        if not found:
            console.print(f"[bold red]Device with serial '{serial}' not found.[/bold red]")
            sys.exit(1)
        return serial

    if len(devices) == 1:
        return devices[0]["serial"]

    console.print("[bold cyan]Multiple devices found. Please select one:[/bold cyan]")
    for idx, d in enumerate(devices):
        console.print(f" [{idx + 1}] {d['serial']} ({d['state']})")
    choice = Prompt.ask("Device number", choices=[str(i + 1) for i in range(len(devices))])
    return devices[int(choice) - 1]["serial"]


@click.group(invoke_without_command=True)
@click.option("--serial", "-s", help="Target device serial number.")
@click.pass_context
def cli(ctx, serial):
    """Android Administration Tool - Automate device control, security, permissions, notifications, screen mirror & diagnostics."""
    if ctx.invoked_subcommand is None:
        interactive_dashboard(serial)


def interactive_dashboard(serial_arg: str = None):
    """Interactive CLI menu and system overview."""
    print_header(
        "🤖 Android Device Administration Suite",
        "Automated device management, screen mirror, notifications & permission policies",
    )

    serial = select_device(serial_arg)
    dev = AndroidDevice(serial, adb_mgr)
    details = dev.get_details()

    # Display Device Summary Card
    info_table = Table(title=f"Connected Device: {details['model']} ({details['serial']})", border_style="cyan")
    info_table.add_column("Property", style="bold yellow")
    info_table.add_column("Value", style="green")

    for k, v in details.items():
        info_table.add_row(k.replace("_", " ").title(), str(v))
    console.print(info_table)

    while True:
        console.print("\n[bold cyan]Select Administrative Task:[/bold cyan]")
        console.print(" 1. 🖥️  Open Screen Mirror (scrcpy Classroom & Presentation)")
        console.print(" 2. 🔕 Notification Control (Block Minha Claro, YouTube, etc.)")
        console.print(" 3. 🔑 App Permissions & AppOps")
        console.print(" 4. 🔋 Battery Health & Diagnostics")
        console.print(" 5. 💾 Storage Breakdown & Cleaning")
        console.print(" 6. 📦 App Inventory & Management")
        console.print(" 7. 🛡️  Security & Policy Audit")
        console.print(" 8. 📸 Take Screenshot")
        console.print(" 9. 📁 Backup Files & System Logs")
        console.print(" 10.🎮 Remote Key / Touch Control")
        console.print(" 0. 🚪 Exit")

        choice = Prompt.ask("Action", choices=["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"])

        if choice == "0":
            console.print("[bold green]Goodbye![/bold green]")
            break
        elif choice == "1":
            show_mirror_menu(serial)
        elif choice == "2":
            show_notification_menu(serial)
        elif choice == "3":
            show_permission_menu(serial)
        elif choice == "4":
            show_battery_info(serial)
        elif choice == "5":
            show_storage_info(serial)
        elif choice == "6":
            show_app_menu(serial)
        elif choice == "7":
            show_security_audit(serial)
        elif choice == "8":
            take_screenshot_cmd(serial)
        elif choice == "9":
            show_backup_menu(serial)
        elif choice == "10":
            show_ui_menu(serial)


@cli.command("mirror")
@click.option("--serial", "-s")
@click.option("--web", is_flag=True, help="Launch built-in web browser mirror fallback.")
@click.option("--fullscreen", "-f", is_flag=True, help="Launch in fullscreen mode for presentations.")
@click.option(
    "--touches/--no-touches", "-t", default=True, help="Show physical touch indicators (Great for tutorials)."
)
@click.option("--stay-awake/--no-stay-awake", default=True, help="Keep device screen awake while mirroring.")
@click.option("--always-on-top", "-a", is_flag=True, help="Keep scrcpy window always on top.")
@click.option("--turn-off-screen", is_flag=True, help="Turn off phone physical display while mirroring to PC.")
@click.option("--record", "-r", help="Record session video to MP4 file path.")
def mirror_cmd(serial, web, fullscreen, touches, stay_awake, always_on_top, turn_off_screen, record):
    """Open screen mirror (scrcpy or web browser fallback) for tutorials & desktop control."""
    target_serial = select_device(serial)
    sm = ScreenMirrorModule(adb_mgr, target_serial)
    if web or not sm.is_scrcpy_installed():
        if not web:
            console.print("[bold red]scrcpy binary is not found in your system PATH.[/bold red]")
            console.print(sm.get_install_instructions())
            console.print("[cyan]Falling back to Built-in Web Mirror...[/cyan]")
        ok, msg = sm.launch_web_mirror()
    else:
        ok, msg = sm.launch_mirror(
            fullscreen=fullscreen,
            show_touches=touches,
            stay_awake=stay_awake,
            always_on_top=always_on_top,
            turn_screen_off=turn_off_screen,
            record_file=record,
        )
    if ok:
        console.print(f"[bold green]✓ {msg}[/bold green]")
    else:
        console.print(f"[bold red]✗ {msg}[/bold red]")


def show_mirror_menu(serial: str):
    sm = ScreenMirrorModule(adb_mgr, serial)
    if not sm.is_scrcpy_installed():
        console.print("\n[bold red]⚠️ scrcpy binary is not found in your system PATH.[/bold red]")
        console.print(Panel(sm.get_install_instructions(), title="Installation Guide (Fedora Linux)", border_style="yellow"))
        console.print("\n[bold cyan]Screen Mirror Options:[/bold cyan]")
        console.print(" 1. 🌐 Launch Built-in Web Browser Screen Mirror (Interactive HTML Viewer)")
        console.print(" 0. 🔙 Back to Main Menu")

        choice = Prompt.ask("Choice", choices=["0", "1"])
        if choice == "1":
            ok, msg = sm.launch_web_mirror()
            if ok:
                console.print(f"[bold green]✓ {msg}[/bold green]")
            else:
                console.print(f"[bold red]✗ {msg}[/bold red]")
        return

    console.print("\n[bold cyan]Screen Mirroring Options:[/bold cyan]")
    console.print(" 1. Standard Tutorial Mode (scrcpy: Show Touches + Stay Awake)")
    console.print(" 2. Classroom Presentation Mode (scrcpy: Fullscreen + Show Touches)")
    console.print(" 3. Desktop Docked Mode (scrcpy: Always-On-Top Window)")
    console.print(" 4. Record Classroom Tutorial Session to File (scrcpy)")
    console.print(" 5. 🌐 Built-in Web Browser Screen Mirror (Interactive HTML Viewer)")
    console.print(" 0. 🔙 Back to Main Menu")

    choice = Prompt.ask("Choice", choices=["0", "1", "2", "3", "4", "5"])

    if choice == "0":
        return
    elif choice == "1":
        ok, msg = sm.launch_mirror(show_touches=True, stay_awake=True)
    elif choice == "2":
        ok, msg = sm.launch_mirror(fullscreen=True, show_touches=True, stay_awake=True)
    elif choice == "3":
        ok, msg = sm.launch_mirror(always_on_top=True, show_touches=True)
    elif choice == "4":
        rec_path = Prompt.ask("Enter output video filename", default="./backups/tutorial_recording.mp4")
        ok, msg = sm.launch_mirror(show_touches=True, stay_awake=True, record_file=rec_path)
    elif choice == "5":
        ok, msg = sm.launch_web_mirror()

    if ok:
        console.print(f"[bold green]✓ {msg}[/bold green]")
    else:
        console.print(f"[bold red]✗ {msg}[/bold red]")


@cli.command("info")
@click.option("--serial", "-s")
def info_cmd(serial):
    """Display connected device details."""
    target_serial = select_device(serial)
    dev = AndroidDevice(target_serial, adb_mgr)
    details = dev.get_details()

    table = Table(title="Device Information", border_style="blue")
    table.add_column("Property", style="bold yellow")
    table.add_column("Value", style="green")
    for k, v in details.items():
        table.add_row(k.replace("_", " ").title(), str(v))
    console.print(table)


@cli.command("battery")
@click.option("--serial", "-s")
def battery_cmd(serial):
    """Show battery statistics and health diagnostics."""
    target_serial = select_device(serial)
    show_battery_info(target_serial)


def show_battery_info(serial: str):
    bat = BatteryModule(adb_mgr, serial)
    info = bat.get_battery_info()

    table = Table(title="Battery Status & Diagnostics", border_style="magenta")
    table.add_column("Metric", style="bold yellow")
    table.add_column("Value", style="cyan")

    for k, v in info.items():
        table.add_row(k.replace("_", " ").title(), str(v))
    console.print(table)


@cli.command("storage")
@click.option("--serial", "-s")
def storage_cmd(serial):
    """Show storage usage across device partitions."""
    target_serial = select_device(serial)
    show_storage_info(target_serial)


def show_storage_info(serial: str):
    st = StorageModule(adb_mgr, serial)
    partitions = st.get_storage_info()

    table = Table(title="Storage Breakdown", border_style="green")
    table.add_column("Partition / Mount", style="bold yellow")
    table.add_column("Size", style="cyan")
    table.add_column("Used", style="red")
    table.add_column("Free", style="green")
    table.add_column("Usage %", style="bold magenta")

    for p in partitions:
        table.add_row(p["mounted"], p["size"], p["used"], p["free"], p["use_pct"])
    console.print(table)


@cli.command("audit")
@click.option("--serial", "-s")
def audit_cmd(serial):
    """Perform security and policy audit on the device."""
    target_serial = select_device(serial)
    show_security_audit(target_serial)


def show_security_audit(serial: str):
    sec = SecurityModule(adb_mgr, serial)
    audit = sec.run_security_audit()

    table = Table(title="Security & Administration Audit", border_style="red")
    table.add_column("Check Point", style="bold yellow")
    table.add_column("Status / Setting", style="bold white")

    for k, v in audit.items():
        table.add_row(k.replace("_", " ").title(), str(v))
    console.print(table)


@cli.command("notifications")
@click.argument("action", type=click.Choice(["block", "enable", "status"], case_sensitive=False))
@click.argument("app_query")
@click.option("--serial", "-s")
def notifications_cmd(action, app_query, serial):
    """Block, enable, or check notification status for an app (e.g. claro, youtube)."""
    target_serial = select_device(serial)
    pm = PermissionsModule(adb_mgr, target_serial)

    packages = pm.search_package(app_query) if "." not in app_query else [app_query]
    if not packages:
        console.print(f"[bold red]No installed apps found matching '{app_query}'.[/bold red]")
        sys.exit(1)

    target_package = packages[0]
    if len(packages) > 1:
        console.print(f"[yellow]Multiple matches found for '{app_query}'. Using: {target_package}[/yellow]")

    if action == "block":
        ok, msg = pm.block_notifications(target_package)
        console.print(f"[bold green]✓ {msg}[/bold green]")
    elif action == "enable":
        ok, msg = pm.enable_notifications(target_package)
        console.print(f"[bold green]✓ {msg}[/bold green]")
    elif action == "status":
        status = pm.get_notification_status(target_package)
        console.print(
            f"[bold cyan]Notification Status for '{target_package}':[/bold cyan] [bold yellow]{status}[/bold yellow]"
        )


def show_notification_menu(serial: str):
    pm = PermissionsModule(adb_mgr, serial)
    console.print("\n[bold cyan]Notification Control Center:[/bold cyan]")
    console.print(" 1. Block Notifications (e.g., Minha Claro, YouTube)")
    console.print(" 2. Enable Notifications")
    console.print(" 3. Check Notification Status")

    choice = Prompt.ask("Action", choices=["1", "2", "3"])
    query = Prompt.ask("Enter app name or keyword (e.g., claro, youtube, whatsapp)")

    matches = pm.search_package(query)
    if not matches:
        console.print(f"[bold red]No packages found matching '{query}'.[/bold red]")
        return

    if len(matches) > 1:
        console.print("[cyan]Select target package:[/cyan]")
        for idx, pkg in enumerate(matches):
            console.print(f" [{idx + 1}] {pkg}")
        pkg_choice = Prompt.ask("Number", choices=[str(i + 1) for i in range(len(matches))])
        selected_pkg = matches[int(pkg_choice) - 1]
    else:
        selected_pkg = matches[0]

    if choice == "1":
        ok, msg = pm.block_notifications(selected_pkg)
        console.print(f"[bold green]✓ {msg}[/bold green]")
    elif choice == "2":
        ok, msg = pm.enable_notifications(selected_pkg)
        console.print(f"[bold green]✓ {msg}[/bold green]")
    elif choice == "3":
        status = pm.get_notification_status(selected_pkg)
        console.print(
            f"[bold cyan]Notification Status for '{selected_pkg}':[/bold cyan] [bold yellow]{status}[/bold yellow]"
        )


@cli.command("permissions")
@click.argument("action", type=click.Choice(["grant", "revoke", "list", "appop"], case_sensitive=False))
@click.argument("app_query")
@click.argument("permission", required=False)
@click.option("--serial", "-s")
def permissions_cmd(action, app_query, permission, serial):
    """Manage app permissions and AppOps (camera, location, notifications, background)."""
    target_serial = select_device(serial)
    pm = PermissionsModule(adb_mgr, target_serial)

    packages = pm.search_package(app_query) if "." not in app_query else [app_query]
    if not packages:
        console.print(f"[bold red]No installed apps found matching '{app_query}'.[/bold red]")
        sys.exit(1)
    target_package = packages[0]

    if action == "list":
        perms = pm.list_granted_permissions(target_package)
        table = Table(title=f"Granted Permissions for {target_package}", border_style="cyan")
        table.add_column("Permission Name", style="bold green")
        for p in perms:
            table.add_row(p)
        console.print(table)
    elif action == "grant":
        if not permission:
            console.print(
                "[bold red]Please specify permission name (e.g. camera, location_fine, notifications).[/bold red]"
            )
            sys.exit(1)
        ok, msg = pm.grant_permission(target_package, permission)
        console.print(f"[{'green' if ok else 'red'}]{msg or 'Permission granted.'}[/]")
    elif action == "revoke":
        if not permission:
            console.print(
                "[bold red]Please specify permission name (e.g. camera, location_fine, notifications).[/bold red]"
            )
            sys.exit(1)
        ok, msg = pm.revoke_permission(target_package, permission)
        console.print(f"[{'green' if ok else 'red'}]{msg or 'Permission revoked.'}[/]")
    elif action == "appop":
        if not permission:
            console.print("[bold red]Please specify appop name (e.g. draw_overlay, background_execution).[/bold red]")
            sys.exit(1)
        ok, msg = pm.set_appop(target_package, permission, "ignore")
        console.print(f"[{'green' if ok else 'red'}]{msg or 'AppOp set to ignore.'}[/]")


def show_permission_menu(serial: str):
    pm = PermissionsModule(adb_mgr, serial)
    console.print("\n[bold cyan]App Permission Manager:[/bold cyan]")
    console.print(" 1. List Granted Permissions of an App")
    console.print(" 2. Grant Permission (Camera, Microphone, Location, etc.)")
    console.print(" 3. Revoke Permission")
    console.print(" 4. Restrict Draw Overlay (System Alert Window)")
    console.print(" 5. Restrict Background Execution")

    choice = Prompt.ask("Action", choices=["1", "2", "3", "4", "5"])
    query = Prompt.ask("Enter app name or keyword (e.g., claro, youtube, instagram)")

    matches = pm.search_package(query)
    if not matches:
        console.print(f"[bold red]No packages found matching '{query}'.[/bold red]")
        return

    if len(matches) > 1:
        console.print("[cyan]Select target package:[/cyan]")
        for idx, pkg in enumerate(matches):
            console.print(f" [{idx + 1}] {pkg}")
        pkg_choice = Prompt.ask("Number", choices=[str(i + 1) for i in range(len(matches))])
        selected_pkg = matches[int(pkg_choice) - 1]
    else:
        selected_pkg = matches[0]

    if choice == "1":
        perms = pm.list_granted_permissions(selected_pkg)
        console.print(f"\n[bold green]Granted Permissions for '{selected_pkg}':[/bold green]")
        for p in perms:
            console.print(f" - {p}")
    elif choice in ["2", "3"]:
        console.print("Common permissions: notifications, camera, microphone, location_fine, contacts, storage")
        perm_input = Prompt.ask("Enter permission name")
        if choice == "2":
            ok, msg = pm.grant_permission(selected_pkg, perm_input)
        else:
            ok, msg = pm.revoke_permission(selected_pkg, perm_input)
        console.print(f"[{'green' if ok else 'red'}]{msg or 'Action completed.'}[/]")
    elif choice == "4":
        ok, msg = pm.set_appop(selected_pkg, "draw_overlay", "ignore")
        console.print(f"[{'green' if ok else 'red'}]{msg or 'Draw overlay restricted.'}[/]")
    elif choice == "5":
        ok, msg = pm.set_appop(selected_pkg, "background_execution", "ignore")
        console.print(f"[{'green' if ok else 'red'}]{msg or 'Background execution restricted.'}[/]")


@cli.command("apps")
@click.option("--serial", "-s")
@click.option("--type", "app_type", default="third-party", help="App type: third-party, system, disabled, all")
def apps_cmd(serial, app_type):
    """List installed applications."""
    target_serial = select_device(serial)
    app_mgr = AppManagerModule(adb_mgr, target_serial)
    packages = app_mgr.list_packages(filter_type=app_type)

    table = Table(title=f"Installed Applications ({app_type.title()}) - Total: {len(packages)}", border_style="blue")
    table.add_column("#", style="dim")
    table.add_column("Package Name", style="bold cyan")

    for idx, pkg in enumerate(packages):
        table.add_row(str(idx + 1), pkg)
    console.print(table)


def show_app_menu(serial: str):
    app_mgr = AppManagerModule(adb_mgr, serial)
    console.print("\n[bold cyan]App Management Options:[/bold cyan]")
    console.print(" 1. List Third-Party Apps")
    console.print(" 2. List System Apps")
    console.print(" 3. Force Stop an App")
    console.print(" 4. Clear App Cache/Data")
    console.print(" 5. Extract App APK to PC")

    sub = Prompt.ask("Choice", choices=["1", "2", "3", "4", "5"])
    if sub in ["1", "2"]:
        pkgs = app_mgr.list_packages("third-party" if sub == "1" else "system")
        for p in pkgs[:30]:
            console.print(f" - {p}")
        if len(pkgs) > 30:
            console.print(f"... and {len(pkgs) - 30} more.")
    elif sub == "3":
        pkg = Prompt.ask("Enter Package Name to force stop")
        ok, msg = app_mgr.force_stop_app(pkg)
        console.print(f"[bold {'green' if ok else 'red'}]{msg or 'Force stop completed.'}[/bold]")
    elif sub == "4":
        pkg = Prompt.ask("Enter Package Name to clear data")
        ok, msg = app_mgr.clear_app_data(pkg)
        console.print(f"[bold {'green' if ok else 'red'}]{msg or 'Data cleared.'}[/bold]")
    elif sub == "5":
        pkg = Prompt.ask("Enter Package Name to extract APK")
        ok, msg = app_mgr.extract_apk(pkg, "./backups/extracted_apks")
        console.print(f"[bold {'green' if ok else 'red'}]{msg}[/bold]")


@cli.command("screenshot")
@click.option("--serial", "-s")
@click.option("--out", default="./backups/screenshots", help="Output folder")
def screenshot_cmd(serial, out):
    """Capture device screenshot."""
    target_serial = select_device(serial)
    take_screenshot_cmd(target_serial, out)


def take_screenshot_cmd(serial: str, output_dir: str = "./backups/screenshots"):
    ui = UIControlModule(adb_mgr, serial)
    ok, msg = ui.take_screenshot(output_dir)
    if ok:
        console.print(f"[bold green]✓ {msg}[/bold green]")
    else:
        console.print(f"[bold red]✗ {msg}[/bold red]")


@cli.command("backup")
@click.option("--serial", "-s")
@click.option("--target", default="all", help="Target: photos, logcat, apks, all")
def backup_cmd(serial, target):
    """Backup photos, logcat logs, or APKs."""
    target_serial = select_device(serial)
    bk = BackupModule(adb_mgr, target_serial)

    base_dir = "./backups"
    if target in ["photos", "all"]:
        console.print("[cyan]Backing up photos...[/cyan]")
        ok, msg = bk.backup_photos(base_dir)
        console.print(f"[{'green' if ok else 'red'}]{msg}[/]")
    if target in ["logcat", "all"]:
        console.print("[cyan]Dumping system logcat...[/cyan]")
        ok, msg = bk.dump_system_logcat(base_dir)
        console.print(f"[{'green' if ok else 'red'}]{msg}[/]")
    if target in ["apks", "all"]:
        console.print("[cyan]Extracting 3rd-party APKs...[/cyan]")
        ok, msg = bk.backup_all_third_party_apks(base_dir)
        console.print(f"[{'green' if ok else 'red'}]{msg}[/]")


def show_backup_menu(serial: str):
    bk = BackupModule(adb_mgr, serial)
    console.print("\n[bold cyan]Backup Options:[/bold cyan]")
    console.print(" 1. Backup Camera Photos")
    console.print(" 2. Dump Logcat System Logs")
    console.print(" 3. Backup All 3rd-Party APKs")
    choice = Prompt.ask("Action", choices=["1", "2", "3"])
    if choice == "1":
        ok, msg = bk.backup_photos("./backups")
        console.print(f"[{'green' if ok else 'red'}]{msg}[/]")
    elif choice == "2":
        ok, msg = bk.dump_system_logcat("./backups")
        console.print(f"[{'green' if ok else 'red'}]{msg}[/]")
    elif choice == "3":
        ok, msg = bk.backup_all_third_party_apks("./backups")
        console.print(f"[{'green' if ok else 'red'}]{msg}[/]")


def show_ui_menu(serial: str):
    ui = UIControlModule(adb_mgr, serial)
    console.print("\n[bold cyan]Remote UI Controls:[/bold cyan]")
    console.print(" 1. Press HOME Button")
    console.print(" 2. Press BACK Button")
    console.print(" 3. Press POWER Button (Screen On/Off)")
    console.print(" 4. Volume Up / Down")
    console.print(" 5. Type Text onto Screen")
    choice = Prompt.ask("Action", choices=["1", "2", "3", "4", "5"])
    if choice == "1":
        ui.send_key_event("HOME")
    elif choice == "2":
        ui.send_key_event("BACK")
    elif choice == "3":
        ui.send_key_event("POWER")
    elif choice == "4":
        v_choice = Prompt.ask("Volume", choices=["UP", "DOWN"])
        ui.send_key_event(f"VOLUME_{v_choice}")
    elif choice == "5":
        text = Prompt.ask("Enter text to send to phone")
        ui.type_text(text)


if __name__ == "__main__":
    cli()
