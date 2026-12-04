"""End-to-end tests for the command-line interface."""

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_cli(input_path, output_path):
    """Run the application as a separate Python process."""
    command = [
        sys.executable,
        "-m",
        "src.main",
        "--input",
        str(input_path),
        "--output",
        str(output_path),
    ]
    return subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_creates_toml_file(tmp_path):
    """Check conversion of a constant reference."""
    input_path = tmp_path / "input.conf"
    output_path = tmp_path / "output.toml"

    input_path.write_text(
        "port: 80.0; !{port}",
        encoding="utf-8"
    )

    result = run_cli(input_path, output_path)

    assert result.returncode == 0
    assert output_path.read_text(encoding="utf-8") == (
        "item0=80.0\n"
    )


def test_cli_reports_syntax_error(tmp_path):
    """Check syntax errors are reported without output."""
    input_path = tmp_path / "broken.conf"
    output_path = tmp_path / "output.toml"
    input_path.write_text("port: 80;", encoding="utf-8")
    result = run_cli(input_path, output_path)
    assert result.returncode == 1
    assert "Синтаксическая ошибка" in result.stderr
    assert not output_path.exists()


def test_cli_reports_missing_input_file(tmp_path):
    """Check missing source files produce a clean error."""
    input_path = tmp_path / "missing.conf"
    output_path = tmp_path / "output.toml"
    result = run_cli(input_path, output_path)
    assert result.returncode == 1
    assert "Ошибка:" in result.stderr
