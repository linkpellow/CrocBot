"""
Validation package for CrokBot.
"""

from .email_validator import (
    EmailValidator,
    EmailValidationResult,
    DisposableDomainChecker,
    MXRecordValidator,
    SMTPValidator,
    create_email_validator
)

from .phone_validator import (
    PhoneValidator,
    PhoneValidationResult,
    PhoneNumberNormalizer,
    CarrierLookup,
    DNCRegistryChecker,
    create_phone_validator
)

__all__ = [
    # Email validation
    "EmailValidator",
    "EmailValidationResult",
    "DisposableDomainChecker",
    "MXRecordValidator",
    "SMTPValidator",
    "create_email_validator",
    
    # Phone validation
    "PhoneValidator",
    "PhoneValidationResult",
    "PhoneNumberNormalizer",
    "CarrierLookup",
    "DNCRegistryChecker",
    "create_phone_validator"
]
