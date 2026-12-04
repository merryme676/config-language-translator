"""Evaluate constants and serialize values to TOML."""

import json
from decimal import Decimal

from .errors import ConfigSemanticError


TOML_ASSIGNMENT = "{} = {}"
ARRAY_OPEN = "["
ARRAY_CLOSE = "]"
ARRAY_SEPARATOR = ", "


def convert_declarations(declarations):
    """Evaluate declarations and return a complete TOML document."""
    constants = {}
    output_lines = []
    for name, expression in declarations:
        if name in constants:
            raise ConfigSemanticError(
                f"Константа '{name}' объявлена повторно."
            )
        value = evaluate_value(expression, constants)
        constants[name] = value
        output_lines.append(format_assignment(name, value))
    if not output_lines:
        return ""
    return "\n".join(output_lines) + "\n"


def evaluate_value(expression, constants):
    """Evaluate one expression using constants declared earlier."""
    value_type, payload = expression
    if value_type == "number":
        return Decimal(payload)
    if value_type == "string":
        return payload
    if value_type == "array":
        return [evaluate_value(item, constants) for item in payload]
    if value_type == "reference":
        return resolve_reference(payload, constants)
    raise ConfigSemanticError("Неизвестный тип значения.")


def resolve_reference(name, constants):
    """Return a constant value or report an unknown name."""
    if name not in constants:
        raise ConfigSemanticError(
            f"Константа '{name}' не объявлена до использования."
        )
    return constants[name]


def format_assignment(name, value):
    """Format one TOML key-value assignment."""
    return TOML_ASSIGNMENT.format(name, format_value(value))


def format_value(value):
    """Serialize a supported value using TOML-compatible syntax."""
    if isinstance(value, Decimal):
        return format_decimal(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, list):
        return format_array(value)
    raise ConfigSemanticError("Невозможно записать значение в TOML.")


def format_decimal(value):
    """Format a decimal and add a leading zero when needed."""
    result = format(value, "f")
    if result.startswith("."):
        return f"0{result}"
    return result


def format_array(values):
    """Format an array, including nested arrays."""
    parts = [format_value(item) for item in values]
    return ARRAY_OPEN + ARRAY_SEPARATOR.join(parts) + ARRAY_CLOSE
