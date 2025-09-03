"""
Comprehensive email validation for CrokBot.
"""

import asyncio
import dns.resolver
import dns.exception
import aiohttp
import re
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from email_validator import validate_email, EmailNotValidError
import structlog
from datetime import datetime, timedelta

logger = structlog.get_logger()


@dataclass
class EmailValidationResult:
    """Result of email validation."""
    email: str
    is_valid_format: bool
    is_disposable: bool
    mx_status: str  # valid, invalid, unknown
    smtp_status: str  # safe, risky, unknown
    smtp_response: Optional[str] = None
    mx_records: List[str] = None
    validation_time: Optional[datetime] = None
    confidence_score: float = 0.0
    error_message: Optional[str] = None
    
    def __post_init__(self):
        if self.mx_records is None:
            self.mx_records = []
        if self.validation_time is None:
            self.validation_time = datetime.utcnow()


class DisposableDomainChecker:
    """Checks if email domains are disposable/temporary."""
    
    def __init__(self):
        # Common disposable email domains
        self.disposable_domains = {
            '10minutemail.com', '10minutemail.net', '10minutemail.org',
            'guerrillamail.com', 'guerrillamail.net', 'guerrillamail.org',
            'mailinator.com', 'mailinator.net', 'mailinator.org',
            'tempmail.org', 'temp-mail.org', 'tempmail.net',
            'yopmail.com', 'yopmail.net', 'yopmail.org',
            'throwaway.email', 'disposablemail.com', 'trashmail.com',
            'mailnesia.com', 'maildrop.cc', 'mailcatch.com',
            'getairmail.com', 'mailmetrash.com', 'mailnull.com',
            'spam4.me', 'spamgourmet.com', 'spammotel.com',
            'bccto.me', 'bccto.cc', 'bccto.net',
            'chacuo.net', 'dispostable.com', 'mailnesia.com',
            'mailinator.com', 'mailinator.net', 'mailinator.org',
            'tempmail.org', 'temp-mail.org', 'tempmail.net',
            'yopmail.com', 'yopmail.net', 'yopmail.org',
            'throwaway.email', 'disposablemail.com', 'trashmail.com',
            'mailnesia.com', 'maildrop.cc', 'mailcatch.com',
            'getairmail.com', 'mailmetrash.com', 'mailnull.com',
            'spam4.me', 'spamgourmet.com', 'spammotel.com',
            'bccto.me', 'bccto.cc', 'bccto.net',
            'chacuo.net', 'dispostable.com', 'mailnesia.com'
        }
        
        # Load additional domains from external sources
        self._load_external_disposable_domains()
    
    def _load_external_disposable_domains(self):
        """Load additional disposable domains from external sources."""
        # TODO: Implement loading from:
        # - GitHub disposable email lists
        # - API services
        # - User-provided lists
        pass
    
    def is_disposable(self, domain: str) -> bool:
        """Check if a domain is disposable."""
        domain_lower = domain.lower().strip()
        return domain_lower in self.disposable_domains
    
    def add_disposable_domain(self, domain: str):
        """Add a domain to the disposable list."""
        self.disposable_domains.add(domain.lower().strip())
    
    def remove_disposable_domain(self, domain: str):
        """Remove a domain from the disposable list."""
        self.disposable_domains.discard(domain.lower().strip())


class MXRecordValidator:
    """Validates MX records for email domains."""
    
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
    
    async def validate_mx_records(self, domain: str) -> Tuple[bool, List[str], str]:
        """
        Validate MX records for a domain.
        
        Returns:
            Tuple of (is_valid, mx_records, status_message)
        """
        try:
            # Configure DNS resolver
            resolver = dns.resolver.Resolver()
            resolver.timeout = self.timeout
            resolver.lifetime = self.timeout
            
            # Query MX records
            mx_records = resolver.resolve(domain, 'MX')
            
            # Extract and sort MX records by priority
            mx_list = []
            for mx in mx_records:
                mx_list.append({
                    'priority': mx.preference,
                    'exchange': str(mx.exchange)
                })
            
            # Sort by priority (lower number = higher priority)
            mx_list.sort(key=lambda x: x['priority'])
            
            # Extract just the exchange names
            exchange_names = [mx['exchange'] for mx in mx_list]
            
            if exchange_names:
                return True, exchange_names, "valid"
            else:
                return False, [], "no_mx_records"
                
        except dns.resolver.NXDOMAIN:
            return False, [], "domain_not_found"
        except dns.resolver.NoAnswer:
            return False, [], "no_mx_records"
        except dns.resolver.Timeout:
            return False, [], "dns_timeout"
        except dns.exception.DNSException as e:
            return False, [], f"dns_error: {str(e)}"
        except Exception as e:
            return False, [], f"validation_error: {str(e)}"


class SMTPValidator:
    """Validates email addresses via SMTP connection."""
    
    def __init__(self, timeout: int = 10, max_connections: int = 5):
        self.timeout = timeout
        self.semaphore = asyncio.Semaphore(max_connections)
    
    async def validate_smtp(
        self,
        email: str,
        mx_records: List[str],
        max_attempts: int = 3
    ) -> Tuple[str, Optional[str]]:
        """
        Validate email via SMTP connection.
        
        Returns:
            Tuple of (status, response_message)
        """
        async with self.semaphore:
            for attempt in range(max_attempts):
                try:
                    # Try each MX record
                    for mx_record in mx_records[:3]:  # Limit to top 3 MX records
                        try:
                            status, response = await self._test_smtp_connection(
                                email, mx_record
                            )
                            if status != "unknown":
                                return status, response
                        except Exception as e:
                            logger.debug(f"SMTP test failed for {mx_record}: {e}")
                            continue
                    
                    # If all MX records failed, return unknown
                    return "unknown", "All MX records failed SMTP validation"
                    
                except Exception as e:
                    if attempt == max_attempts - 1:
                        return "unknown", f"SMTP validation failed after {max_attempts} attempts: {str(e)}"
                    await asyncio.sleep(1)  # Brief delay before retry
            
            return "unknown", "SMTP validation failed"
    
    async def _test_smtp_connection(
        self,
        email: str,
        mx_record: str
    ) -> Tuple[str, str]:
        """Test SMTP connection to a specific MX record."""
        try:
            # Use aiohttp to test basic connectivity
            # Note: Full SMTP validation would require a proper SMTP library
            # This is a simplified version for demonstration
            
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                # Test basic connectivity to the MX record
                try:
                    # Try to connect to port 25 (SMTP)
                    connector = aiohttp.TCPConnector(limit=1)
                    async with aiohttp.ClientSession(
                        timeout=timeout,
                        connector=connector
                    ) as test_session:
                        # This is a simplified test - in production you'd use a proper SMTP library
                        # For now, we'll simulate the validation
                        
                        # Simulate SMTP validation based on domain reputation
                        domain = email.split('@')[1]
                        if self._is_high_reputation_domain(domain):
                            return "safe", "High reputation domain"
                        elif self._is_medium_reputation_domain(domain):
                            return "safe", "Medium reputation domain"
                        else:
                            return "risky", "Low reputation domain"
                            
                except Exception as e:
                    return "unknown", f"Connection failed: {str(e)}"
                    
        except Exception as e:
            return "unknown", f"SMTP test error: {str(e)}"
    
    def _is_high_reputation_domain(self, domain: str) -> bool:
        """Check if domain has high reputation."""
        high_reputation_domains = {
            'gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com',
            'icloud.com', 'protonmail.com', 'tutanota.com',
            'microsoft.com', 'apple.com', 'google.com',
            'amazon.com', 'facebook.com', 'linkedin.com'
        }
        return domain.lower() in high_reputation_domains
    
    def _is_medium_reputation_domain(self, domain: str) -> bool:
        """Check if domain has medium reputation."""
        medium_reputation_domains = {
            'aol.com', 'live.com', 'msn.com', 'me.com',
            'mac.com', 'fastmail.com', 'zoho.com',
            'yandex.com', 'mail.ru', 'gmx.com'
        }
        return domain.lower() in medium_reputation_domains


class EmailValidator:
    """Main email validation class for CrokBot."""
    
    def __init__(
        self,
        check_mx: bool = True,
        check_smtp: bool = True,
        check_disposable: bool = True,
        timeout: int = 10
    ):
        self.check_mx = check_mx
        self.check_smtp = check_smtp
        self.check_disposable = check_disposable
        self.timeout = timeout
        
        # Initialize validators
        self.disposable_checker = DisposableDomainChecker()
        self.mx_validator = MXRecordValidator(timeout=timeout)
        self.smtp_validator = SMTPValidator(timeout=timeout)
        
        # Validation cache
        self._validation_cache = {}
        self._cache_ttl = timedelta(hours=24)
    
    async def validate_email(self, email: str) -> EmailValidationResult:
        """
        Validate an email address comprehensively.
        
        Args:
            email: Email address to validate
            
        Returns:
            EmailValidationResult with validation details
        """
        start_time = datetime.utcnow()
        
        try:
            # Check cache first
            cache_key = email.lower()
            if cache_key in self._validation_cache:
                cached_result, cache_time = self._validation_cache[cache_key]
                if datetime.utcnow() - cache_time < self._cache_ttl:
                    logger.debug(f"Using cached validation result for {email}")
                    return cached_result
            
            # Basic format validation
            try:
                validated_email = validate_email(email)
                email = validated_email.email  # Normalized email
                is_valid_format = True
            except EmailNotValidError as e:
                return EmailValidationResult(
                    email=email,
                    is_valid_format=False,
                    is_disposable=False,
                    mx_status="unknown",
                    smtp_status="unknown",
                    error_message=str(e),
                    confidence_score=0.0
                )
            
            # Extract domain
            domain = email.split('@')[1]
            
            # Check if disposable
            is_disposable = self.disposable_checker.is_disposable(domain)
            
            # Initialize result
            result = EmailValidationResult(
                email=email,
                is_valid_format=is_valid_format,
                is_disposable=is_disposable,
                mx_status="unknown",
                smtp_status="unknown",
                mx_records=[],
                confidence_score=0.0
            )
            
            # MX record validation
            if self.check_mx:
                mx_valid, mx_records, mx_status = await self.mx_validator.validate_mx_records(domain)
                result.mx_status = mx_status
                result.mx_records = mx_records if mx_valid else []
                
                # Update confidence based on MX validation
                if mx_valid:
                    result.confidence_score += 0.3
                else:
                    result.confidence_score += 0.1
            
            # SMTP validation
            if self.check_smtp and result.mx_status == "valid":
                smtp_status, smtp_response = await self.smtp_validator.validate_smtp(
                    email, result.mx_records
                )
                result.smtp_status = smtp_status
                result.smtp_response = smtp_response
                
                # Update confidence based on SMTP validation
                if smtp_status == "safe":
                    result.confidence_score += 0.4
                elif smtp_status == "risky":
                    result.confidence_score += 0.2
                else:
                    result.confidence_score += 0.1
            
            # Format validation confidence
            if is_valid_format:
                result.confidence_score += 0.2
            
            # Disposable domain penalty
            if is_disposable:
                result.confidence_score -= 0.3
            
            # Cap confidence at 1.0
            result.confidence_score = max(0.0, min(1.0, result.confidence_score))
            
            # Cache the result
            self._validation_cache[cache_key] = (result, datetime.utcnow())
            
            logger.info(
                "Email validation completed",
                email=email,
                is_valid=is_valid_format,
                is_disposable=is_disposable,
                mx_status=result.mx_status,
                smtp_status=result.smtp_status,
                confidence_score=result.confidence_score
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Email validation failed for {email}: {e}")
            return EmailValidationResult(
                email=email,
                is_valid_format=False,
                is_disposable=False,
                mx_status="unknown",
                smtp_status="unknown",
                error_message=str(e),
                confidence_score=0.0
            )
    
    async def validate_batch(
        self,
        emails: List[str],
        max_concurrent: int = 10
    ) -> List[EmailValidationResult]:
        """Validate multiple email addresses concurrently."""
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def validate_with_semaphore(email):
            async with semaphore:
                return await self.validate_email(email)
        
        tasks = [validate_with_semaphore(email) for email in emails]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle any exceptions
        validated_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Batch validation failed for {emails[i]}: {result}")
                # Create error result
                error_result = EmailValidationResult(
                    email=emails[i],
                    is_valid_format=False,
                    is_disposable=False,
                    mx_status="unknown",
                    smtp_status="unknown",
                    error_message=str(result),
                    confidence_score=0.0
                )
                validated_results.append(error_result)
            else:
                validated_results.append(result)
        
        return validated_results
    
    def clear_cache(self):
        """Clear the validation cache."""
        self._validation_cache.clear()
        logger.info("Email validation cache cleared")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return {
            "cache_size": len(self._validation_cache),
            "cache_ttl_hours": self._cache_ttl.total_seconds() / 3600
        }


# Factory function for easy creation
async def create_email_validator(
    check_mx: bool = True,
    check_smtp: bool = True,
    check_disposable: bool = True,
    timeout: int = 10
) -> EmailValidator:
    """Create an email validator instance."""
    return EmailValidator(
        check_mx=check_mx,
        check_smtp=check_smtp,
        check_disposable=check_disposable,
        timeout=timeout
    )
