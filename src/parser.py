
"""Syntax analysis for variant 1, implemented with the Lark parser."""

from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput

from .errors import ConfigSyntaxError

GRAMMAR = r"""
start: (declaration | value)*

declaration: NAME ":" value ";"

?value: NUMBER          -> number
      | STRING          -> string
      | array
      | reference

array: "#(" [value ("," value)*] ")"
reference: "!{" NAME "}"

NAME: /[a-z]+/
NUMBER: /\d*\.\d+/
STRING: /\[\[(?s:.*?)\]\]/

MULTI_COMMENT: /(?s:=begin.*?=cut)/
LINE_COMMENT: /C[^\r\n]*/

%ignore MULTI_COMMENT
%ignore LINE_COMMENT
%ignore /[ \t\f\r\n]+/
"""


_PARSER = Lark(GRAMMAR, parser="lalr", start="start")


class AstBuilder(Transformer):
    """Convert the Lark syntax tree into an expression tree."""

    def start(self, items):
        """Return all declarations and standalone values."""
        return list(items)

    def declaration(self, items):
        """Build a named constant declaration."""
        return "declaration", str(items[0]), items[1]

    def number(self, items):
        """Keep the original decimal representation."""
        return "number", str(items[0])

    def string(self, items):
        """Remove the language's string delimiters."""
        return "string", str(items[0])[2:-2]

    def array(self, items):
        """Build an array from its nested expressions."""
        return (
            "array",
            [item for item in items if item is not None]
        )

    def reference(self, items):
        """Build a reference to an earlier constant."""
        return "reference", str(items[0])


def parse_source(source):
    """Parse source text and return its syntax tree."""
    try:
        tree = _PARSER.parse(source)
    except UnexpectedInput as error:
        line = error.line or 1
        column = error.column or 1
        context = error.get_context(source).strip()
        message = (
            f"Синтаксическая ошибка: строка {line}, "
            f"столбец {column}."
        )
        if context:
            message = f"{message}\n{context}"
        raise ConfigSyntaxError(message) from error

    return AstBuilder().transform(tree)
