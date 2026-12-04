
"""Tests for syntax analysis and supported language constructs."""

import pytest

from src.errors import ConfigSyntaxError
from src.parser import parse_source


def test_parses_named_and_standalone_values():
    """Check declarations and standalone values."""
    source = (
        "rate: 1.25; "
        ".75 "
        "[[hello]] "
        "#( 2.0, 3.5 )"
    )
    result = parse_source(source)

    assert result[0] == (
        "declaration", "rate", ("number", "1.25")
    )
    assert result[1] == ("number", ".75")
    assert result[2] == ("string", "hello")
    assert result[3] == (
        "array",
        [("number", "2.0"), ("number", "3.5")]
    )


def test_parses_nested_arrays_and_references():
    """Check nested arrays and constant references."""
    source = "base: 4.0; #( !{base}, #( 1.0, 2.0 ) )"
    result = parse_source(source)

    assert result[0][0] == "declaration"
    assert result[1] == (
        "array",
        [
            ("reference", "base"),
            (
                "array",
                [("number", "1.0"), ("number", "2.0")]
            )
        ]
    )


def test_parses_standalone_reference():
    """Check a reference without a declaration name."""
    result = parse_source("timeout: 2.5; !{timeout}")

    assert result[1] == ("reference", "timeout")


def test_ignores_single_and_multiline_comments():
    """Check both comment forms are ignored."""
    source = """C first comment
=begin
several lines
=cut
rate: 1.5;
"""
    assert parse_source(source) == [
        ("declaration", "rate", ("number", "1.5"))
    ]


@pytest.mark.parametrize(
    "source",
    [
        "Rate: 1.0;",
        "invalid_name: 1.0;",
        "rate: 1;",
        "rate: #(1.0 2.0);",
        "rate: [[unfinished;",
        "rate: 1.0",
        "1.0;",
    ],
)
def test_rejects_invalid_syntax(source):
    """Reject input that violates the grammar."""
    with pytest.raises(ConfigSyntaxError):
        parse_source(source)
