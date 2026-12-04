
"""Tests for constant evaluation and TOML serialization."""

from decimal import Decimal

import pytest

from src.errors import ConfigSemanticError
from src.parser import parse_source
from src.transformer import convert_declarations, evaluate_value


def test_converts_standalone_values_to_toml():
    """Check automatic item names and value serialization."""
    source = (
        "timeout: 2.5; "
        ".2288 "
        "[[IJK]] "
        "!{timeout}"
    )
    result = convert_declarations(parse_source(source))

    expected = (
        "item0=0.2288\n"
        'item1="IJK"\n'
        "item2=2.5\n"
    )
    assert result == expected


def test_matches_teachers_network_example():
    """Check the complete network example."""
    source = (
        "port: 8080.0;\n"
        "timeout: 2.5;\n"
        "backuptimeout: !{timeout};\n"
        "hosts: #( [[192.0.2.10]], [[192.0.2.11]] );\n"
        "portgroups: #( #( 80.0, 443.0 ), "
        "#( 8080.0, 8443.0 ) );\n"
        ".2288\n"
        "#( 1234.5, [[ABC]], #( [[XYZ]], [[DEF]]) )\n"
        "[[IJK]]\n"
        "!{timeout}\n"
    )

    result = convert_declarations(parse_source(source))

    expected = (
        "item0=0.2288\n"
        'item1=[ 1234.5, "ABC", [ "XYZ", "DEF"]]\n'
        'item2="IJK"\n'
        "item3=2.5\n"
    )
    assert result == expected


def test_resolves_constants_inside_nested_arrays():
    """Check references are evaluated recursively."""
    source = (
        "base: 2.5; "
        "#( !{base}, #( 1.0, !{base} ) )"
    )
    result = convert_declarations(parse_source(source))

    assert result == "item0=[ 2.5, [ 1.0, 2.5]]\n"


def test_named_declarations_are_not_written():
    """Check that declarations only create constants."""
    source = "port: 8080.0; timeout: 2.5;"

    result = convert_declarations(parse_source(source))

    assert result == ""


def test_supports_empty_arrays_and_decimal_without_leading_zero():
    """Check empty arrays and leading-zero normalization."""
    source = "#() .75"
    result = convert_declarations(parse_source(source))

    assert result == "item0=[]\nitem1=0.75\n"


def test_escapes_string_content():
    """Check backslashes are escaped in TOML strings."""
    source = '[[line one\\nline two]]'
    result = convert_declarations(parse_source(source))

    assert result == 'item0="line one\\\\nline two"\n'


def test_rejects_unknown_constant():
    """Reject references to names not declared earlier."""
    declarations = parse_source("!{missing}")

    with pytest.raises(ConfigSemanticError, match="не объявлена"):
        convert_declarations(declarations)


def test_rejects_duplicate_constant():
    """Reject repeated constant declarations."""
    declarations = parse_source(
        "value: 1.0; value: 2.0;"
    )

    with pytest.raises(ConfigSemanticError, match="повторно"):
        convert_declarations(declarations)


def test_evaluates_decimal_values():
    """Preserve decimal precision during evaluation."""
    expression = ("number", "3.25")

    assert evaluate_value(expression, {}) == Decimal("3.25")


def test_resolves_string_and_array_constants():
    """Check string and array constants can be referenced."""
    source = (
        "title: [[backend]]; "
        "tags: #( [[api]], [[v1]] ); "
        "!{title} !{tags}"
    )
    result = convert_declarations(parse_source(source))

    expected = (
        'item0="backend"\n'
        'item1=[ "api", "v1"]\n'
    )
    assert result == expected
