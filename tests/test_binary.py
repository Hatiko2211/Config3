"""Тесты ассемблера варианта 11."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.assembler import encode, parse

ROOT = Path(__file__).resolve().parents[1]
HEX_LINES = (
    "F1 20 54 04 00 00",
    "E6 52 40 4B 9E 03",
    "05 3E 82 03 00 00",
    "99 27 CA 06 00 00",
)


class BinaryTests(unittest.TestCase):
    """Проверки машинного кода."""
    def test_cli(self):
        """Сверяет файл и вывод с четырьмя эталонными командами."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "program.bin"
            run = subprocess.run(
                [sys.executable, ROOT / "src/assembler.py",
                 ROOT / "examples/spec.asm", output, "--test"],
                capture_output=True, text=True, check=True,
            )
            self.assertEqual(output.read_bytes(), bytes.fromhex(
                " ".join(HEX_LINES)
            ))
            lines = [", ".join("0x" + b for b in row.split())
                     for row in HEX_LINES]
            self.assertEqual(run.stdout.splitlines(),
                             lines + ["Ассемблировано команд: 4"])

    def test_high_bits(self):
        """Проверяет упаковку старших битов."""
        fields, = parse("LOAD 4095, 536870911")
        self.assertEqual(encode(fields), bytes.fromhex("F1 FF FF FF FF 3F"))
        fields, = parse("READ 65535, 4095, 4095")
        self.assertEqual(encode(fields), bytes.fromhex("E6 FF FF FF FF 1F"))
