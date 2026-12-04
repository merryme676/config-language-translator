
"""Evaluate constants and serialize values to TOML."""

import json
from decimal import Decimal

from .errors import ConfigSemanticError

TOML_ASSIGNMENT = "{}={}"
ARRAY_OPEN = "[ "
ARRAY_CLOSE = "]"
ARRAY_SEPARATOR = ", "
ITEM_PREFIX = "item"


def convert_declarations(declarations):
    """Evaluate declarations and serialize standalone values."""
    constants = {}
    output_lines = []
    item_index = 0

    for declaration in declarations:
        if declaration[0] == "declaration":
            _, name, expression = declaration

            if name in constants:
                raise ConfigSemanticError(
                    f"Константа '{name}' объявлена повторно."
                )

            constants[name] = evaluate_value(
                expression,
                constants
            )
            continue

        value = evaluate_value(declaration, constants)
        item_name = f"{ITEM_PREFIX}{item_index}"

        output_lines.append(format_assignment(item_name, value))
        item_index += 1

    if not output_lines:
        return ""

    return "\n".join(output_lines) + "\n"


def evaluate_value(expression, constants):
    """Evaluate a number, string, array or constant reference."""
    value_type, payload = expression

    if value_type == "number":
        return Decimal(payload)

    if value_type == "string":
        return payload

    if value_type == "array":
        return [
            evaluate_value(item, constants)
            for item in payload
        ]

    if value_type == "reference":
        return resolve_reference(payload, constants)

    raise ConfigSemanticError("Неизвестный тип значения.")


def resolve_reference(name, constants):
    """Return a previously declared constant."""
    if name not in constants:
        raise ConfigSemanticError(
            f"Константа '{name}' не объявлена до использования."
        )

    return constants[name]


def format_assignment(name, value):
    """Format one TOML assignment."""
    return TOML_ASSIGNMENT.format(name, format_value(value))


def format_value(value):
    """Serialize a supported value into TOML syntax."""
    if isinstance(value, Decimal):
        return format_decimal(value)

    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)

    if isinstance(value, list):
        return format_array(value)

    raise ConfigSemanticError(
        "Невозможно записать значение в TOML."
    )


def format_decimal(value):
    """Format a decimal with a leading zero when necessary."""
    result = format(value, "f")

    if result.startswith("."):
        return f"0{result}"

    return result


def format_array(values):
    """Format arrays, including nested and empty arrays."""
    if not values:
        return "[]"

    parts = [format_value(item) for item in values]

    return ARRAY_OPEN + ARRAY_SEPARATOR.join(parts) + ARRAY_CLOSE
