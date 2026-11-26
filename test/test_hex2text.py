"""Tests for num2text's hex2text. Run from the repo root with `python3 -m pytest`."""
import os
import subprocess
import sys

import pytest

SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, SRC)
import hex2text as H  # noqa: E402

SCRIPT = os.path.join(SRC, "hex2text.py")


@pytest.mark.parametrize("text", [
    "48 65 6C 6C 6F",
    "0x48 0x65 0x6C 0x6C 0x6F",
    "48656c6c6f",
    "48,65,6C,6C,6F",
    "  48656C6C6F\n",
])
def test_hex_forms_decode_to_hello(text):
    assert H.hex_to_text(text) == "Hello"


def test_non_utf8_bytes_fall_back_to_latin1():
    assert H.hex_to_text("ff fe") == "\xff\xfe"


def test_odd_length_without_separators_is_rejected():
    with pytest.raises(ValueError):
        H.hex_to_text("48656c6c6")


def test_single_digit_tokens_are_accepted_with_separators():
    # with separators, each token is its own byte: 0x4, 0x8, 0x65
    assert H.hex_to_text("4 8 65") == "\x04\x08e"


def test_cli_odd_length_exits_with_error():
    r = subprocess.run([sys.executable, SCRIPT, "-s", "48656c6c6"], capture_output=True, text=True)
    assert r.returncode == 1
    assert "odd number" in r.stderr and "Traceback" not in r.stderr


def test_cli_file_reads_bytes(tmp_path):
    f = tmp_path / "h.txt"
    f.write_bytes(b"48 65 6C 6C 6F\n")
    r = subprocess.run([sys.executable, SCRIPT, "-f", str(f)], capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.strip() == "Hello"
