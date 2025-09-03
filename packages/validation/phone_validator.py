"""
Comprehensive phone validation for CrokBot.
"""

import asyncio
import re
import phonenumbers
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
import structlog
from datetime import datetime, timedelta
import aiohttp
import json

logger = structlog.get_logger()


@dataclass
class PhoneValidationResult:
    """Result of phone validation."""
    phone: str
    e164: Optional[str] = None
    country_code: Optional[str] = None
    national_number: Optional[str] = None
    line_type: str = "unknown"  # mobile, landline, voip, toll_free, unknown
    carrier: Optional[str] = None
    is_valid: bool = False
    dnc_flag: bool = False
    dnc_registry: Optional[str] = None
    validation_time: Optional[datetime] = None
    confidence_score: float = 0.0
    error_message: Optional[str] = None
    
    def __post_init__(self):
        if self.validation_time is None:
            self.validation_time = datetime.utcnow()


class PhoneNumberNormalizer:
    """Normalizes phone numbers to E.164 format."""
    
    def __init__(self, default_region: str = "US"):
        self.default_region = default_region
    
    def normalize_phone(self, phone: str, region: Optional[str] = None) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Normalize a phone number to E.164 format.
        
        Returns:
            Tuple of (is_valid, e164_number, error_message)
        """
        try:
            # Clean the phone number
            cleaned_phone = self._clean_phone_number(phone)
            
            # Parse the phone number
            parsed_number = phonenumbers.parse(cleaned_phone, region or self.default_region)
            
            # Check if valid
            if not phonenumbers.is_valid_number(parsed_number):
                return False, None, "Invalid phone number format"
            
            # Convert to E.164
            e164 = phonenumbers.format_number(parsed_number, phonenumbers.PhoneNumberFormat.E164)
            
            return True, e164, None
            
        except phonenumbers.NumberParseException as e:
            return False, None, f"Phone number parsing error: {str(e)}"
        except Exception as e:
            return False, None, f"Normalization error: {str(e)}"
    
    def _clean_phone_number(self, phone: str) -> str:
        """Clean and format phone number string."""
        # Remove all non-digit characters except + and spaces
        cleaned = re.sub(r'[^\d\s\+]', '', phone)
        
        # Remove extra spaces
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        
        # Handle common prefixes
        if cleaned.startswith('00'):
            cleaned = '+' + cleaned[2:]
        elif cleaned.startswith('1') and len(cleaned) == 11:
            # US number starting with 1
            pass
        elif cleaned.startswith('+1') and len(cleaned) == 12:
            # US number with +1
            pass
        
        return cleaned
    
    def get_phone_info(self, phone: str, region: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Get detailed information about a phone number."""
        try:
            parsed_number = phonenumbers.parse(phone, region or self.default_region)
            
            if not phonenumbers.is_valid_number(parsed_number):
                return None
            
            return {
                'country_code': parsed_number.country_code,
                'national_number': parsed_number.national_number,
                'extension': parsed_number.extension,
                'country_code_source': parsed_number.country_code_source,
                'preferred_domestic_carrier_code': parsed_number.preferred_domestic_carrier_code
            }
            
        except Exception:
            return None


class CarrierLookup:
    """Looks up carrier information for phone numbers."""
    
    def __init__(self):
        # Common US carriers
        self.us_carriers = {
            'AT&T': ['310', '311', '312', '313', '314', '315', '316', '317', '318', '319', '320', '321', '322', '323', '324', '325', '326', '327', '328', '329', '330', '331', '332', '333', '334', '335', '336', '337', '338', '339', '340', '341', '342', '343', '344', '345', '346', '347', '348', '349', '350', '351', '352', '353', '354', '355', '356', '357', '358', '359', '360', '361', '362', '363', '364', '365', '366', '367', '368', '369', '370', '371', '372', '373', '374', '375', '376', '377', '378', '379', '380', '381', '382', '383', '384', '385', '386', '387', '388', '389', '390', '391', '392', '393', '394', '395', '396', '397', '398', '399'],
            'Verizon': ['201', '202', '203', '204', '205', '206', '207', '208', '209', '210', '211', '212', '213', '214', '215', '216', '217', '218', '219', '220', '221', '222', '223', '224', '225', '226', '227', '228', '229', '230', '231', '232', '233', '234', '235', '236', '237', '238', '239', '240', '241', '242', '243', '244', '245', '246', '247', '248', '249', '250', '251', '252', '253', '254', '255', '256', '257', '258', '259', '260', '261', '262', '263', '264', '265', '266', '267', '268', '269', '270', '271', '272', '273', '274', '275', '276', '277', '278', '279', '280', '281', '282', '283', '284', '285', '286', '287', '288', '289', '290', '291', '292', '293', '294', '295', '296', '297', '298', '299'],
            'T-Mobile': ['500', '501', '502', '503', '504', '505', '506', '507', '508', '509', '510', '511', '512', '513', '514', '515', '516', '517', '518', '519', '520', '521', '522', '523', '524', '525', '526', '527', '528', '529', '530', '531', '532', '533', '534', '535', '536', '537', '538', '539', '540', '541', '542', '543', '544', '545', '546', '547', '548', '549', '550', '551', '552', '553', '554', '555', '556', '557', '558', '559', '560', '561', '562', '563', '564', '565', '566', '567', '568', '569', '570', '571', '572', '573', '574', '575', '576', '577', '578', '579', '580', '581', '582', '583', '584', '585', '586', '587', '588', '589', '590', '591', '592', '593', '594', '595', '596', '597', '598', '599'],
            'Sprint': ['600', '601', '602', '603', '604', '605', '606', '607', '608', '609', '610', '611', '612', '613', '614', '615', '616', '617', '618', '619', '620', '621', '622', '623', '624', '625', '626', '627', '628', '629', '630', '631', '632', '633', '634', '635', '636', '637', '638', '639', '640', '641', '642', '643', '644', '645', '646', '647', '648', '649', '650', '651', '652', '653', '654', '655', '656', '657', '658', '659', '660', '661', '662', '663', '664', '665', '666', '667', '668', '669', '670', '671', '672', '673', '674', '675', '676', '677', '678', '679', '680', '681', '682', '683', '684', '685', '686', '687', '688', '689', '690', '691', '692', '693', '694', '695', '696', '697', '698', '699'],
            'Cricket': ['700', '701', '702', '703', '704', '705', '706', '707', '708', '709', '710', '711', '712', '713', '714', '715', '716', '717', '718', '719', '720', '721', '722', '723', '724', '725', '726', '727', '728', '729', '730', '731', '732', '733', '734', '735', '736', '737', '738', '739', '740', '741', '742', '743', '744', '745', '746', '747', '748', '749', '750', '751', '752', '753', '754', '755', '756', '757', '758', '759', '760', '761', '762', '763', '764', '765', '766', '767', '768', '769', '770', '771', '772', '773', '774', '775', '776', '777', '778', '779', '780', '781', '782', '783', '784', '785', '786', '787', '788', '789', '790', '791', '792', '793', '794', '795', '796', '797', '798', '799'],
            'MetroPCS': ['800', '801', '802', '803', '804', '805', '806', '807', '808', '809', '810', '811', '812', '813', '814', '815', '816', '817', '818', '819', '820', '821', '822', '823', '824', '825', '826', '827', '828', '829', '830', '831', '832', '833', '834', '835', '836', '837', '838', '839', '840', '841', '842', '843', '844', '845', '846', '847', '848', '849', '850', '851', '852', '853', '854', '855', '856', '857', '858', '859', '860', '861', '862', '863', '864', '865', '866', '867', '868', '869', '870', '871', '872', '873', '874', '875', '876', '877', '878', '879', '880', '881', '882', '883', '884', '885', '886', '887', '888', '889', '890', '891', '892', '893', '894', '895', '896', '897', '898', '899'],
            'Boost Mobile': ['900', '901', '902', '903', '904', '905', '906', '907', '908', '909', '910', '911', '912', '913', '914', '915', '916', '917', '918', '919', '920', '921', '922', '923', '924', '925', '926', '927', '928', '929', '930', '931', '932', '933', '934', '935', '936', '937', '938', '939', '940', '941', '942', '943', '944', '945', '946', '947', '948', '949', '950', '951', '952', '953', '954', '955', '956', '957', '958', '959', '960', '961', '962', '963', '964', '965', '966', '967', '968', '969', '970', '971', '972', '973', '974', '975', '976', '977', '978', '979', '980', '981', '982', '983', '984', '985', '986', '987', '988', '989', '990', '991', '992', '993', '994', '995', '996', '997', '998', '999']
        }
        
        # Line type patterns
        self.line_type_patterns = {
            'toll_free': ['800', '888', '877', '866', '855', '844', '833', '822', '811'],
            'emergency': ['911', '112', '999'],
            'directory': ['411', '555'],
            'international': ['011']
        }
    
    async def lookup_carrier(self, phone: str) -> Tuple[Optional[str], str]:
        """
        Look up carrier information for a phone number.
        
        Returns:
            Tuple of (carrier_name, line_type)
        """
        try:
            # Extract area code (first 3 digits for US numbers)
            if phone.startswith('+1') and len(phone) >= 12:
                area_code = phone[2:5]
            elif phone.startswith('1') and len(phone) >= 11:
                area_code = phone[1:4]
            elif len(phone) >= 10:
                area_code = phone[:3]
            else:
                return None, "unknown"
            
            # Check line type first
            line_type = self._determine_line_type(area_code)
            
            # Look up carrier
            carrier = self._lookup_carrier_by_area_code(area_code)
            
            return carrier, line_type
            
        except Exception as e:
            logger.debug(f"Carrier lookup failed for {phone}: {e}")
            return None, "unknown"
    
    def _determine_line_type(self, area_code: str) -> str:
        """Determine the line type based on area code patterns."""
        if area_code in self.line_type_patterns['toll_free']:
            return "toll_free"
        elif area_code in self.line_type_patterns['emergency']:
            return "emergency"
        elif area_code in self.line_type_patterns['directory']:
            return "directory"
        elif area_code in self.line_type_patterns['international']:
            return "international"
        else:
            # Assume mobile/landline based on common patterns
            # This is a simplified approach - in production you'd use a proper API
            if area_code in ['310', '311', '312', '313', '314', '315', '316', '317', '318', '319']:
                return "mobile"  # Common mobile area codes
            else:
                return "landline"
    
    def _lookup_carrier_by_area_code(self, area_code: str) -> Optional[str]:
        """Look up carrier by area code."""
        for carrier, area_codes in self.us_carriers.items():
            if area_code in area_codes:
                return carrier
        return None


class DNCRegistryChecker:
    """Checks phone numbers against Do Not Call registries."""
    
    def __init__(self):
        # Simulated DNC data - in production this would come from:
        # - Federal Trade Commission (FTC) DNC registry
        # - State-level DNC registries
        # - Third-party DNC services
        self.dnc_registry = set()
        self._load_dnc_data()
    
    def _load_dnc_data(self):
        """Load DNC registry data."""
        # TODO: Implement loading from:
        # - FTC DNC registry API
        # - State DNC registries
        # - Third-party DNC services
        # - User-provided lists
        
        # For demo purposes, add some sample numbers
        sample_dnc_numbers = [
            '+15551234567',
            '+15559876543',
            '+15551111111',
            '+15552222222',
            '+15553333333'
        ]
        
        for number in sample_dnc_numbers:
            self.dnc_registry.add(number)
    
    async def check_dnc_status(self, phone: str) -> Tuple[bool, Optional[str]]:
        """
        Check if a phone number is on the DNC registry.
        
        Returns:
            Tuple of (is_dnc, registry_source)
        """
        try:
            # Normalize the phone number for checking
            normalized = self._normalize_for_dnc_check(phone)
            
            # Check against local registry
            if normalized in self.dnc_registry:
                return True, "local_registry"
            
            # TODO: Implement external DNC checks:
            # - FTC DNC registry API
            # - State DNC registries
            # - Third-party DNC services
            
            return False, None
            
        except Exception as e:
            logger.error(f"DNC check failed for {phone}: {e}")
            return False, None
    
    def _normalize_for_dnc_check(self, phone: str) -> str:
        """Normalize phone number for DNC registry checking."""
        # Remove all non-digit characters
        digits_only = re.sub(r'[^\d]', '', phone)
        
        # Ensure it starts with country code
        if len(digits_only) == 10:
            digits_only = '1' + digits_only
        elif len(digits_only) == 11 and digits_only.startswith('1'):
            pass
        else:
            # Assume US number if unclear
            if not digits_only.startswith('1'):
                digits_only = '1' + digits_only
        
        return '+' + digits_only
    
    def add_dnc_number(self, phone: str, source: str = "manual"):
        """Add a phone number to the DNC registry."""
        normalized = self._normalize_for_dnc_check(phone)
        self.dnc_registry.add(normalized)
        logger.info(f"Added {phone} to DNC registry from {source}")
    
    def remove_dnc_number(self, phone: str):
        """Remove a phone number from the DNC registry."""
        normalized = self._normalize_for_dnc_check(phone)
        self.dnc_registry.discard(normalized)
        logger.info(f"Removed {phone} from DNC registry")
    
    def get_dnc_stats(self) -> Dict[str, Any]:
        """Get DNC registry statistics."""
        return {
            "total_numbers": len(self.dnc_registry),
            "last_updated": datetime.utcnow().isoformat()
        }


class PhoneValidator:
    """Main phone validation class for CrokBot."""
    
    def __init__(
        self,
        check_dnc: bool = True,
        lookup_carrier: bool = True,
        timeout: int = 10
    ):
        self.check_dnc = check_dnc
        self.lookup_carrier = lookup_carrier
        self.timeout = timeout
        
        # Initialize validators
        self.normalizer = PhoneNumberNormalizer()
        self.carrier_lookup = CarrierLookup()
        self.dnc_checker = DNCRegistryChecker()
        
        # Validation cache
        self._validation_cache = {}
        self._cache_ttl = timedelta(hours=24)
    
    async def validate_phone(self, phone: str) -> PhoneValidationResult:
        """
        Validate a phone number comprehensively.
        
        Args:
            phone: Phone number to validate
            
        Returns:
            PhoneValidationResult with validation details
        """
        start_time = datetime.utcnow()
        
        try:
            # Check cache first
            cache_key = phone.lower()
            if cache_key in self._validation_cache:
                cached_result, cache_time = self._validation_cache[cache_key]
                if datetime.utcnow() - cache_time < self._cache_ttl:
                    logger.debug(f"Using cached validation result for {phone}")
                    return cached_result
            
            # Normalize phone number
            is_valid, e164, error_message = self.normalizer.normalize_phone(phone)
            
            if not is_valid:
                return PhoneValidationResult(
                    phone=phone,
                    is_valid=False,
                    error_message=error_message,
                    confidence_score=0.0
                )
            
            # Get phone information
            phone_info = self.normalizer.get_phone_info(e164)
            
            # Initialize result
            result = PhoneValidationResult(
                phone=phone,
                e164=e164,
                is_valid=True,
                confidence_score=0.5  # Base score for valid format
            )
            
            if phone_info:
                result.country_code = phone_info.get('country_code')
                result.national_number = phone_info.get('national_number')
                result.confidence_score += 0.2
            
            # Carrier lookup
            if self.lookup_carrier:
                carrier, line_type = await self.carrier_lookup.lookup_carrier(e164)
                result.carrier = carrier
                result.line_type = line_type
                
                # Update confidence based on carrier info
                if carrier:
                    result.confidence_score += 0.2
                if line_type != "unknown":
                    result.confidence_score += 0.1
            
            # DNC check
            if self.check_dnc:
                is_dnc, registry_source = await self.dnc_checker.check_dnc_status(e164)
                result.dnc_flag = is_dnc
                result.dnc_registry = registry_source
                
                # Update confidence based on DNC status
                if not is_dnc:
                    result.confidence_score += 0.1  # Not on DNC list is good
                else:
                    result.confidence_score -= 0.2  # On DNC list reduces confidence
            
            # Cap confidence at 1.0
            result.confidence_score = max(0.0, min(1.0, result.confidence_score))
            
            # Cache the result
            self._validation_cache[cache_key] = (result, datetime.utcnow())
            
            logger.info(
                "Phone validation completed",
                phone=phone,
                e164=e164,
                is_valid=is_valid,
                carrier=result.carrier,
                line_type=result.line_type,
                dnc_flag=result.dnc_flag,
                confidence_score=result.confidence_score
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Phone validation failed for {phone}: {e}")
            return PhoneValidationResult(
                phone=phone,
                is_valid=False,
                error_message=str(e),
                confidence_score=0.0
            )
    
    async def validate_batch(
        self,
        phones: List[str],
        max_concurrent: int = 10
    ) -> List[PhoneValidationResult]:
        """Validate multiple phone numbers concurrently."""
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def validate_with_semaphore(phone):
            async with semaphore:
                return await self.validate_phone(phone)
        
        tasks = [validate_with_semaphore(phone) for phone in phones]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle any exceptions
        validated_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Batch validation failed for {phones[i]}: {result}")
                # Create error result
                error_result = PhoneValidationResult(
                    phone=phones[i],
                    is_valid=False,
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
        logger.info("Phone validation cache cleared")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return {
            "cache_size": len(self._validation_cache),
            "cache_ttl_hours": self._cache_ttl.total_seconds() / 3600
        }


# Factory function for easy creation
async def create_phone_validator(
    check_dnc: bool = True,
    lookup_carrier: bool = True,
    timeout: int = 10
) -> PhoneValidator:
    """Create a phone validator instance."""
    return PhoneValidator(
        check_dnc=check_dnc,
        lookup_carrier=lookup_carrier,
        timeout=timeout
    )
