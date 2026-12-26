"""
Tests for the enable-dualbank command.

The command is destructive, so these run its code.py against fake
CircuitPython modules to check exactly when it erases the filesystem.
"""

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

pytestmark = pytest.mark.integration

CODE_FILE = (
    Path(__file__).parent.parent.parent
    / "circremote"
    / "commands"
    / "enable-dualbank"
    / "code.py"
)


def run_command(monkeypatch, erase, flash_error):
    """Run code.py; return the storage.erase_filesystem mock.

    flash_error is what the argument-less dualbank.flash() raises, or None
    for a board without the dualbank module.
    """
    storage = SimpleNamespace(erase_filesystem=Mock())
    # A None entry in sys.modules makes the import raise ImportError
    dualbank = flash_error and SimpleNamespace(flash=Mock(side_effect=flash_error))
    monkeypatch.setitem(sys.modules, "storage", storage)
    monkeypatch.setitem(sys.modules, "dualbank", dualbank)
    monkeypatch.setattr("time.sleep", lambda seconds: None)

    code = CODE_FILE.read_text().replace("{{ erase }}", erase)
    exec(compile(code, str(CODE_FILE), "exec"), {"__name__": "__main__"})

    if dualbank:
        dualbank.flash.assert_called_once_with()
    return storage.erase_filesystem


EXTENDED = RuntimeError("storage is extended")
READY = TypeError("'buffer' argument required")


def test_erases_when_confirmed_and_extended(monkeypatch):
    erase = run_command(monkeypatch, "yes", EXTENDED)
    erase.assert_called_once_with(extended=False)


@pytest.mark.parametrize("answer", ["no", "", "YES", "y"])
def test_does_not_erase_without_yes(monkeypatch, capsys, answer):
    run_command(monkeypatch, answer, EXTENDED).assert_not_called()
    assert "Not erasing" in capsys.readouterr().out


def test_does_not_erase_when_already_ready(monkeypatch, capsys):
    run_command(monkeypatch, "yes", READY).assert_not_called()
    assert "already set up" in capsys.readouterr().out


def test_does_not_erase_when_unsupported(monkeypatch, capsys):
    run_command(monkeypatch, "yes", None).assert_not_called()
    assert "does not support dualbank" in capsys.readouterr().out
