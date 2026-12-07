"""Ассемблер учебной виртуальной машины, вариант 11."""
import argparse
import sys
from pathlib import Path

MIN_OPERAND = 0
FORMATS = {
    "LOAD": (17, (12, 29)),
    "READ": (6, (16, 12, 12)),
    "WRITE": (5, (12, 12)),
    "SQRT": (25, (12, 12)),
}


def parse_line(line):
    """Преобразует команду в кортеж полей в порядке A, B, C, D."""
    name, *arguments = line.split(maxsplit=1)
    name = name.upper()
    if name not in FORMATS:
        raise ValueError(f"неизвестная команда {name}")
    opcode, widths = FORMATS[name]
    operands = arguments[0].split(",") if arguments else []
    if len(operands) != len(widths):
        raise ValueError(f"{name} ожидает операндов: {len(widths)}")
    fields = [opcode]
    for token, width in zip(operands, widths):
        try:
            value = int(token.strip(), 10)
        except ValueError:
            raise ValueError(f"ожидалось десятичное число: {token}") from None
        maximum = (1 << width) - 1
        if not MIN_OPERAND <= value <= maximum:
            message = f"{value} вне диапазона {MIN_OPERAND}..{maximum}"
            raise ValueError(message)
        fields.append(value)
    return tuple(fields)


def parse(source):
    """Разбирает программу, добавляя номер строки к диагностике."""
    program = []
    for number, line in enumerate(source.splitlines(), start=1):
        command = line.partition(";")[0].strip()
        if command:
            try:
                program.append(parse_line(command))
            except ValueError as error:
                raise ValueError(f"строка {number}: {error}") from None
    return program


def format_fields(fields):
    """Форматирует поля для демонстрации первого этапа."""
    return ", ".join(f"{key}={value}" for key, value in zip("ABCD", fields))


OPCODE_WIDTH = 5
COMMAND_BYTES = 6
WIDTHS_BY_OPCODE = {code: widths for code, widths in FORMATS.values()}


def encode(fields):
    """Упаковывает поля команды от младших битов к старшим."""
    word = fields[0]
    offset = OPCODE_WIDTH
    for value, width in zip(fields[1:], WIDTHS_BY_OPCODE[fields[0]]):
        word |= value << offset
        offset += width
    return word.to_bytes(COMMAND_BYTES, "little")


def main():
    """Запускает ассемблер из командной строки."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="исходный файл")
    parser.add_argument("output", type=Path, help="путь к двоичному файлу")
    parser.add_argument("--test", action="store_true", help="показать байты")
    parser.add_argument("--ir", action="store_true", help="показать поля")
    args = parser.parse_args()
    try:
        program = parse(args.source.read_text(encoding="utf-8-sig"))
        if args.source.resolve() == args.output.resolve():
            raise ValueError("пути исходного и выходного файлов совпадают")
        commands = [encode(fields) for fields in program]
        args.output.write_bytes(b"".join(commands))
        if args.ir:
            for fields in program:
                print(format_fields(fields))
        if args.test:
            for command in commands:
                print(", ".join(f"0x{byte:02X}" for byte in command))
        print(f"Ассемблировано команд: {len(program)}")
    except (ValueError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
