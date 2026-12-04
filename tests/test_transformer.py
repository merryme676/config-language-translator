"""Tests for constant evaluation and TOML serialization."""

from decimal import Decimal

import pytest

from src.errors import ConfigSemanticError
from src.parser import parse_source
from src.transformer import convert_declarations, evaluate_value


def test_converts_declarations_to_toml():
    """Check basic TOML output."""
    source = "port: 8080.0; title: [[Web server]];"
    result = convert_declarations(parse_source(source))
    assert result == 'port = 8080.0\ntitle = "Web server"\n'


def test_resolves_constants_inside_nested_arrays():
    """Check references are evaluated recursively."""
    source = "base: 2.5; values: #( !{base}, #( 1.0, !{base} ) );"
    result = convert_declarations(parse_source(source))
    expected = "base = 2.5\nvalues = [2.5, [1.0, 2.5]]\n"
    assert result == expected


def test_supports_empty_arrays_and_decimal_without_leading_zero():
    """Check empty arrays and leading-zero normalization."""
    source = "empty: #(); fraction: .75;"
    result = convert_declarations(parse_source(source))
    assert result == "empty = []\nfraction = 0.75\n"


def test_escapes_string_content():
    """Check backslashes are escaped in TOML strings."""
    source = 'message: [[line one\\nline two]];'
    result = convert_declarations(parse_source(source))
    assert result == 'message = "line one\\\\nline two"\n'


def test_rejects_unknown_constant():
    """Reject references to names not declared earlier."""
    declarations = parse_source("value: !{missing};")
    with pytest.raises(ConfigSemanticError, match="не объявлена"):
        convert_declarations(declarations)


def test_rejects_duplicate_constant():
    """Reject repeated constant declarations."""
    declarations = parse_source("value: 1.0; value: 2.0;")
    with pytest.raises(ConfigSemanticError, match="повторно"):
        convert_declarations(declarations)


def test_evaluates_decimal_values():
    """Preserve decimal precision during evaluation."""
    expression = ("number", "3.25")
    assert evaluate_value(expression, {}) == Decimal("3.25")


def test_resolves_string_and_array_constants():
    """Check constants can store strings and arrays."""
    source = (
        "title: [[backend]]; tags: #( [[api]], [[v1]] ); "
        "copytitle: !{title}; copytags: !{tags};"
    )
    result = convert_declarations(parse_source(source))
    expected = (
        'title = "backend"\n'
        'tags = ["api", "v1"]\n'
        'copytitle = "backend"\n'
        'copytags = ["api", "v1"]\n'
    )
    assert result == expected
