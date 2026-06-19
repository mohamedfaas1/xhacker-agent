"""Custom error hierarchy for Sara Cyber Voice Agent."""

from __future__ import annotations


class SaraError(Exception):
    """Base error for the Sara agent."""


class ProviderError(SaraError):
    """Raised when an LLM provider call fails."""


class GuardError(SaraError):
    """Raised when the external guard adapter encounters an error."""


class RoutingError(SaraError):
    """Raised when the router cannot determine a valid provider/model."""
