"""
Google dorks scraper module for CrokBot.
"""

import asyncio
import re
import hashlib
from typing import Dict, Any, List, Optional
from urllib.parse import urlparse, parse_qs
import structlog
from datetime import datetime

from apps.scraper.runner import PlaywrightRunner, ProxyConfig, StealthConfig
from packages.common.schemas import Evidence as EvidenceSchema

logger = structlog.get_logger()


class GoogleDorksScraper:
    """Scrapes Google search results using dorks for lead enrichment."""
    
    def __init__(
        self,
        runner: PlaywrightRunner,
        max_results: int = 50,
        delay_between_searches: float = 2.0
    ):
        self.runner = runner
        self.max_results = max_results
        self.delay_between_searches = delay_between_searches
        
        # Common Google dorks for lead enrichment
        self.dork_templates = {
            "email_search": [
                '"{first_name} {last_name}" email',
                '"{first_name} {last_name}" contact',
                '"{first_name} {last_name}" "@{company}"',
                '"{first_name} {last_name}" "@gmail.com"',
                '"{first_name} {last_name}" "@yahoo.com"',
                '"{first_name} {last_name}" "@outlook.com"'
            ],
            "phone_search": [
                '"{first_name} {last_name}" phone',
                '"{first_name} {last_name}" contact',
                '"{first_name} {last_name}" "{company}" phone',
                '"{first_name} {last_name}" "{zip_code}" phone'
            ],
            "company_search": [
                '"{first_name} {last_name}" "{company}"',
                '"{first_name} {last_name}" "{company}" employee',
                '"{first_name} {last_name}" "{company}" contact',
                '"{first_name} {last_name}" "{company}" linkedin'
            ],
            "social_search": [
                '"{first_name} {last_name}" linkedin',
                '"{first_name} {last_name}" twitter',
                '"{first_name} {last_name}" facebook',
                '"{first_name} {last_name}" instagram'
            ],
            "location_search": [
                '"{first_name} {last_name}" "{zip_code}"',
                '"{first_name} {last_name}" "{city}"',
                '"{first_name} {last_name}" "{state}"'
            ]
        }
    
    async def scrape_lead(self, lead_data: Dict[str, Any]) -> List[EvidenceSchema]:
        """
        Scrape Google for lead information using various dorks.
        
        Args:
            lead_data: Dictionary containing lead information
            
        Returns:
            List of Evidence objects with discovered information
        """
        logger.info(
            "Starting Google dorks scraping for lead",
            first_name=lead_data.get("first_name"),
            last_name=lead_data.get("last_name"),
            company=lead_data.get("company")
        )
        
        all_evidence = []
        
        try:
            # Generate dorks for this lead
            dorks = self._generate_dorks(lead_data)
            
            # Scrape each dork
            for dork_type, dork_list in dorks.items():
                for dork in dork_list:
                    try:
                        logger.info(f"Scraping dork: {dork}")
                        
                        evidence = await self._scrape_dork(dork, lead_data, dork_type)
                        if evidence:
                            all_evidence.extend(evidence)
                        
                        # Delay between searches to avoid rate limiting
                        await asyncio.sleep(self.delay_between_searches)
                        
                    except Exception as e:
                        logger.error(f"Failed to scrape dork '{dork}': {e}")
                        continue
            
            logger.info(
                "Google dorks scraping completed",
                lead_id=lead_data.get("id"),
                evidence_found=len(all_evidence)
            )
            
        except Exception as e:
            logger.error(f"Google dorks scraping failed: {e}")
        
        return all_evidence
    
    def _generate_dorks(self, lead_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """Generate dorks based on available lead data."""
        dorks = {}
        
        first_name = lead_data.get("first_name", "")
        last_name = lead_data.get("last_name", "")
        company = lead_data.get("company", "")
        zip_code = lead_data.get("zip_code", "")
        
        if not first_name or not last_name:
            return dorks
        
        # Email search dorks
        if company:
            dorks["email_search"] = [
                dork.format(
                    first_name=first_name,
                    last_name=last_name,
                    company=company
                ) for dork in self.dork_templates["email_search"]
            ]
        
        # Phone search dorks
        if company or zip_code:
            dorks["phone_search"] = [
                dork.format(
                    first_name=first_name,
                    last_name=last_name,
                    company=company,
                    zip_code=zip_code
                ) for dork in self.dork_templates["phone_search"]
            ]
        
        # Company search dorks
        if company:
            dorks["company_search"] = [
                dork.format(
                    first_name=first_name,
                    last_name=last_name,
                    company=company
                ) for dork in self.dork_templates["company_search"]
            ]
        
        # Social search dorks
        dorks["social_search"] = [
            dork.format(
                first_name=first_name,
                last_name=last_name
            ) for dork in self.dork_templates["social_search"]
        ]
        
        # Location search dorks
        if zip_code:
            dorks["location_search"] = [
                dork.format(
                    first_name=first_name,
                    last_name=last_name,
                    zip_code=zip_code
                ) for dork in self.dork_templates["location_search"]
            ]
        
        return dorks
    
    async def _scrape_dork(
        self,
        dork: str,
        lead_data: Dict[str, Any],
        dork_type: str
    ) -> List[EvidenceSchema]:
        """Scrape a specific Google dork."""
        
        async def scrape_function(page):
            return await self._scrape_google_results(page, dork, lead_data, dork_type)
        
        try:
            results = await self.runner.execute_with_retry(
                scrape_function,
                max_retries=2,
                base_delay=1.0
            )
            return results
        except Exception as e:
            logger.error(f"Failed to execute dork scraping: {e}")
            return []
    
    async def _scrape_google_results(
        self,
        page,
        dork: str,
        lead_data: Dict[str, Any],
        dork_type: str
    ) -> List[EvidenceSchema]:
        """Scrape Google search results page."""
        evidence_list = []
        
        try:
            # Navigate to Google
            await page.goto("https://www.google.com", wait_until="networkidle")
            
            # Accept cookies if present
            try:
                accept_button = page.locator('button:has-text("Accept all")')
                if await accept_button.count() > 0:
                    await accept_button.click()
                    await page.wait_for_load_state("networkidle")
            except:
                pass
            
            # Perform search
            search_box = page.locator('textarea[name="q"]')
            await search_box.fill(dork)
            await search_box.press("Enter")
            
            # Wait for results
            await page.wait_for_load_state("networkidle")
            await asyncio.sleep(2)  # Additional wait for dynamic content
            
            # Extract search results
            results = await self._extract_search_results(page, dork_type)
            
            # Convert to Evidence objects
            for result in results:
                evidence = self._create_evidence(result, lead_data, dork_type, dork)
                if evidence:
                    evidence_list.append(evidence)
            
            # Check for pagination and scrape additional pages
            page_num = 1
            while page_num < 3 and len(evidence_list) < self.max_results:  # Limit to 3 pages
                try:
                    next_button = page.locator('a:has-text("Next")')
                    if await next_button.count() > 0:
                        await next_button.click()
                        await page.wait_for_load_state("networkidle")
                        await asyncio.sleep(2)
                        
                        page_num += 1
                        additional_results = await self._extract_search_results(page, dork_type)
                        
                        for result in additional_results:
                            evidence = self._create_evidence(result, lead_data, dork_type, dork)
                            if evidence and len(evidence_list) < self.max_results:
                                evidence_list.append(evidence)
                    else:
                        break
                except Exception as e:
                    logger.debug(f"Pagination failed on page {page_num}: {e}")
                    break
            
        except Exception as e:
            logger.error(f"Failed to scrape Google results: {e}")
        
        return evidence_list
    
    async def _extract_search_results(self, page, dork_type: str) -> List[Dict[str, Any]]:
        """Extract search results from Google page."""
        results = []
        
        try:
            # Locate search result containers
            result_containers = page.locator('div[data-sokoban-container]')
            
            for i in range(await result_containers.count()):
                try:
                    container = result_containers.nth(i)
                    
                    # Extract title and URL
                    title_element = container.locator('h3')
                    link_element = container.locator('a[href]')
                    snippet_element = container.locator('div[data-content-feature="1"]')
                    
                    title = await title_element.text_content() if await title_element.count() > 0 else ""
                    url = await link_element.get_attribute("href") if await link_element.count() > 0 else ""
                    snippet = await snippet_element.text_content() if await snippet_element.count() > 0 else ""
                    
                    if title and url and url.startswith("http"):
                        # Parse URL to extract domain
                        parsed_url = urlparse(url)
                        domain = parsed_url.netloc
                        
                        result = {
                            "title": title.strip(),
                            "url": url,
                            "domain": domain,
                            "snippet": snippet.strip() if snippet else "",
                            "dork_type": dork_type
                        }
                        
                        results.append(result)
                        
                except Exception as e:
                    logger.debug(f"Failed to extract result {i}: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Failed to extract search results: {e}")
        
        return results
    
    def _create_evidence(
        self,
        result: Dict[str, Any],
        lead_data: Dict[str, Any],
        dork_type: str,
        dork: str
    ) -> Optional[EvidenceSchema]:
        """Create an Evidence object from search result."""
        try:
            # Extract potential contact information
            parsed_fields = self._extract_contact_info(result, lead_data)
            
            # Generate raw snippet hash
            raw_snippet = f"{result['title']} {result['snippet']}"
            raw_snippet_hash = hashlib.md5(raw_snippet.encode()).hexdigest()
            
            # Calculate confidence score based on relevance
            confidence_score = self._calculate_confidence(result, lead_data, dork_type)
            
            evidence = EvidenceSchema(
                source="google_dorks",
                url=result["url"],
                captured_at=datetime.utcnow(),
                parsed_fields=parsed_fields,
                raw_snippet_hash=raw_snippet_hash,
                confidence_score=confidence_score,
                metadata={
                    "dork": dork,
                    "dork_type": dork_type,
                    "domain": result["domain"],
                    "title": result["title"],
                    "snippet": result["snippet"]
                }
            )
            
            return evidence
            
        except Exception as e:
            logger.error(f"Failed to create evidence: {e}")
            return None
    
    def _extract_contact_info(
        self,
        result: Dict[str, Any],
        lead_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Extract contact information from search result."""
        parsed_fields = {}
        
        try:
            text_content = f"{result['title']} {result['snippet']}"
            
            # Extract email addresses
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, text_content)
            if emails:
                parsed_fields["emails"] = list(set(emails))
            
            # Extract phone numbers
            phone_pattern = r'\b(?:\+?1[-.]?)?\(?([0-9]{3})\)?[-.]?([0-9]{3})[-.]?([0-9]{4})\b'
            phones = re.findall(phone_pattern, text_content)
            if phones:
                parsed_fields["phones"] = [f"({p[0]}) {p[1]}-{p[2]}" for p in phones]
            
            # Extract company names (if different from lead's company)
            lead_company = lead_data.get("company", "").lower()
            if lead_company and lead_company not in text_content.lower():
                # Look for company-like patterns
                company_pattern = r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Inc|Corp|LLC|Ltd|Company|Co)\b'
                companies = re.findall(company_pattern, text_content)
                if companies:
                    parsed_fields["companies"] = companies
            
            # Extract job titles
            job_title_pattern = r'\b(?:CEO|CTO|CFO|VP|Director|Manager|Engineer|Developer|Analyst|Consultant)\b'
            job_titles = re.findall(job_title_pattern, text_content, re.IGNORECASE)
            if job_titles:
                parsed_fields["job_titles"] = list(set(job_titles))
            
        except Exception as e:
            logger.debug(f"Failed to extract contact info: {e}")
        
        return parsed_fields
    
    def _calculate_confidence(
        self,
        result: Dict[str, Any],
        lead_data: Dict[str, Any],
        dork_type: str
    ) -> float:
        """Calculate confidence score for the evidence."""
        confidence = 0.5  # Base confidence
        
        try:
            # Boost confidence for exact name matches
            first_name = lead_data.get("first_name", "").lower()
            last_name = lead_data.get("last_name", "").lower()
            company = lead_data.get("company", "").lower()
            
            text_content = f"{result['title']} {result['snippet']}".lower()
            
            # Name matching
            if first_name in text_content and last_name in text_content:
                confidence += 0.3
            
            # Company matching
            if company and company in text_content:
                confidence += 0.2
            
            # Domain relevance
            if company and company.replace(" ", "").lower() in result["domain"].lower():
                confidence += 0.1
            
            # Dork type relevance
            if dork_type in ["email_search", "phone_search"]:
                confidence += 0.1
            
            # Snippet length (longer snippets often have more info)
            if len(result["snippet"]) > 100:
                confidence += 0.05
            
            # Cap confidence at 0.95
            confidence = min(confidence, 0.95)
            
        except Exception as e:
            logger.debug(f"Failed to calculate confidence: {e}")
        
        return round(confidence, 2)


# Factory function for easy creation
async def create_google_dorks_scraper(
    runner: PlaywrightRunner,
    max_results: int = 50,
    delay_between_searches: float = 2.0
) -> GoogleDorksScraper:
    """Create a Google dorks scraper instance."""
    return GoogleDorksScraper(
        runner=runner,
        max_results=max_results,
        delay_between_searches=delay_between_searches
    )
