"""
Custom exceptions for BriefCase AI.

A clear exception hierarchy lets every layer handle failures precisely:
API routes catch these and convert them to clean HTTP errors.
"""


class BriefCaseError(Exception):
    """Base exception for all application errors."""


class ConfigurationError(BriefCaseError):
    """Missing or invalid configuration (API keys, DB URL)."""


class AgentError(BriefCaseError):
    """An AI agent failed (API error, bad output after retries)."""


class JsonParseError(AgentError):
    """Agent returned text that could not be parsed as JSON."""


class FileProcessingError(BriefCaseError):
    """A document upload failed (unsupported type, Gemini rejected it)."""


class DatabaseError(BriefCaseError):
    """A database operation failed (connection, query)."""