"""Tests for syntax analysis and the supported language constructs."""

import pytest

from src.errors import ConfigSyntaxError
from src.parser import parse_source


def test_parses_number_string_and_array():
    """Check primitive values and a one-level array."""
    source = "rate: 1.25; title: [[hello]]; ports: #( 2.0, 3.5 );"
    result = parse_source(source)
    assert [item[0] for item in result] == ["rate", "title", "ports"]
    assert result[0][1] == ("number", "1.25")
    assert result[1][1] == ("string", "hello")
    assert result[2][1][0] == "array"


def test_parses_nested_arrays_and_references():
    """Check nested arrays and constant-reference syntax."""
    source = "base: 4.0; data: #( !{base}, #( 1.0, 2.0 ) );"
    result = parse_source(source)
    nested = result[1][1]
    assert nested[0] == "array"
    assert nested[1][0] == ("reference", "base")
    assert nested[1][1] == ("array", [("number", "1.0"),
                                      ("number", "2.0")])


def test_ignores_single_and_multiline_comments():
    """Check both comment forms are ignored."""
    source = """C first comment
=begin
several lines
=cut
rate: 1.5;
"""
    assert parse_source(source) == [("rate", ("number", "1.5"))]


@pytest.mark.parametrize(
    "source",
    [
        "Rate: 1.0;",
        "invalid_name: 1.0;",
        "rate: 1;",
        "rate: #(1.0 2.0);",
        "rate: [[unfinished;",
        "rate: 1.0",
    ],
)
def test_rejects_invalid_syntax(source):
    """Reject input that violates the grammar."""
    with pytest.raises(ConfigSyntaxError):
        parse_source(source)
