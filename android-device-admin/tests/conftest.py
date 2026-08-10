"""
Shared test fixtures.

Every module in src/ talks to the device exclusively through ADBManager, so a
single fake stand-in for that class is enough to test all of them without a
real device, a real adb server, or any subprocess call.
"""

import pytest


class FakeADB:
    """
    Drop-in replacement for ADBManager.

    `responses` maps a substring of the shell command to the (ok, output) tuple
    that should be returned when the command contains it. The first match wins,
    otherwise `default` is returned. Every call is recorded so tests can assert
    on the exact adb command a module built.
    """

    def __init__(self, responses=None, default=(True, ""), properties=None):
        self.responses = responses or {}
        self.default = default
        self.properties = properties or {}
        self.calls = []
        self.pulls = []
        self.pushes = []

    # --- ADBManager surface -------------------------------------------------

    def execute_shell(self, command, serial=None):
        self.calls.append((command, serial))
        for needle, response in self.responses.items():
            if needle in command:
                return response
        return self.default

    def pull_file(self, remote_path, local_path, serial=None):
        self.pulls.append((remote_path, local_path, serial))
        return True, f"pulled {remote_path}"

    def push_file(self, local_path, remote_path, serial=None):
        self.pushes.append((local_path, remote_path, serial))
        return True, f"pushed {local_path}"

    def get_property(self, prop_name, serial=None):
        self.calls.append((f"getprop {prop_name}", serial))
        return self.properties.get(prop_name, "")

    # --- test helpers -------------------------------------------------------

    @property
    def commands(self):
        """Just the command strings, without the serial."""
        return [command for command, _ in self.calls]

    def ran(self, fragment):
        """True if any executed command contained `fragment`."""
        return any(fragment in command for command in self.commands)


@pytest.fixture
def adb():
    """A FakeADB that succeeds with empty output for every command."""
    return FakeADB()


@pytest.fixture
def make_adb():
    """Factory for a FakeADB with scripted responses."""

    def _make(responses=None, default=(True, ""), properties=None):
        return FakeADB(responses=responses, default=default, properties=properties)

    return _make
