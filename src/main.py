"""Command-line entry point for the configuration translator."""

import argparse
import sys
from pathlib import Path

from .errors import ConfigError
from .parser import parse_source
from .transformer import convert_declarations


def parse_arguments(argv=None):
    """Read the input and output file paths from command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Преобразование учебного языка конфигурации в TOML."
    )
    parser.add_argument(
        "-i", "--input", required=True, help="Путь к исходному файлу."
    )
    parser.add_argument(
        "-o", "--output", required=True, help="Путь к итоговому TOML-файлу."
    )
    return parser.parse_args(argv)


def convert_file(input_path, output_path):
    """Read a source file, translate it and write the TOML result."""
    source = Path(input_path).read_text(encoding="utf-8")
    declarations = parse_source(source)
    result = convert_declarations(declarations)
    Path(output_path).write_text(result, encoding="utf-8")


def main(argv=None):
    """Run the command-line application and return its exit code."""
    arguments = parse_arguments(argv)
    try:
        convert_file(arguments.input, arguments.output)
    except (OSError, ConfigError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
