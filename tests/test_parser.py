"""Тесты ассемблера варианта 11."""
import unittest
from pathlib import Path

from src.assembler import format_fields, parse

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "spec.asm"


class ParserTests(unittest.TestCase):
    """Проверки разбора команд."""
    def test_specification(self):
        """Сверяет поля с эталонами методички."""
        actual = parse(EXAMPLE.read_text(encoding="utf-8"))
        self.assertEqual(actual, [
            (17, 263, 554), (6, 663, 602, 463),
            (5, 496, 449), (25, 316, 869),
        ])
        self.assertEqual(format_fields(actual[1]), "A=6, B=663, C=602, D=463")

    def test_syntax(self):
        """Проверяет регистр, пробелы и комментарии."""
        self.assertEqual(parse("; текст\n load 0, 0 ; ещё"), [(17, 0, 0)])

    def test_invalid_lines(self):
        """Проверяет диагностику ошибок во второй строке."""
        for line in ("BAD", "LOAD 1", "WRITE -1, 0", "READ 65536, 0, 0",
                     "SQRT 0, 4096", "LOAD 0, 536870912", "LOAD x, y"):
            with self.subTest(line=line), self.assertRaisesRegex(
                ValueError, "строка 2"
            ):
                parse("\n" + line)
