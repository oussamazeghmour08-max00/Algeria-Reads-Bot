from __future__ import annotations


class AlgeriaReadsError(Exception):
    """Base exception for expected application-level failures."""


class ConfigurationError(AlgeriaReadsError):
    """Raised when required project configuration is invalid."""


class DomainRuleViolation(AlgeriaReadsError):
    """Raised when a business rule prevents an operation."""
