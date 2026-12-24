"""Genebank data-quality validation utilities."""

from .join_safety import JoinRiskReport, analyze_key_join, analyze_record_join
from .mcpd import validate_mcpd_record, validate_mcpd_records
from .profiles import ProfileError, ValidationProfile, load_profile, validate_profile_record
from .rules import RuleMetadata, get_rule, rule_catalogue
from .streaming import StreamValidationSummary, validate_csv_stream
from .validators import ValidationIssue, validate_record, validate_records

__version__ = "0.4.0"

__all__ = [
    "ValidationIssue",
    "validate_record",
    "validate_records",
    "validate_mcpd_record",
    "validate_mcpd_records",
    "JoinRiskReport",
    "analyze_key_join",
    "analyze_record_join",
    "ValidationProfile",
    "ProfileError",
    "load_profile",
    "validate_profile_record",
    "RuleMetadata",
    "get_rule",
    "rule_catalogue",
    "StreamValidationSummary",
    "validate_csv_stream",
]
