"""Custom exceptions raised by the configuration translator."""


class ConfigError(Exception):
    """Base class for expected configuration errors."""


class ConfigSyntaxError(ConfigError):
    """Raised when source text does not match the language grammar."""


class ConfigSemanticError(ConfigError):
    """Raised when a parsed program has invalid meaning."""
