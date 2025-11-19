"""
WebScraperAgent: Extracts webinar information from landing pages
"""
import json
import re
from typing import Dict, Any, Optional, List
from datetime import datetime
from urllib.parse import urlparse, urljoin
import logging

logger = logging.getLogger(__name__)

class WebScraperAgent:
    """
    Agent responsible for extracting webinar details from landing pages.
    Uses web_fetch and web_search tools to gather comprehensive information.
    """

    def __init__(self):
        self.name = "WebScraperAgent"
        self.required_fields = ["title", "speakers", "event.date", "event.registration_url"]
        self.quality_threshold = 60

    async def execute(self, webinar_url: str, tools: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract webinar information from the provided URL.

        Args:
            webinar_url: The landing page URL to scrape
            tools: Dictionary containing web_fetch and web_search tools

        Returns:
            Structured webinar data JSON
        """
        logger.info(f"Starting extraction from {webinar_url}")

        # Validate URL
        if not self._validate_url(webinar_url):
            raise ValueError(f"Invalid URL: {webinar_url}")

        # Fetch page content
        page_content = await self._fetch_page_content(webinar_url, tools['web_fetch'])

        # Extract structured data
        webinar_data = self._extract_webinar_data(page_content, webinar_url)

        # Calculate quality score
        quality_score = self._calculate_quality_score(webinar_data)
        webinar_data['metadata']['quality_score'] = quality_score

        # If quality is low, try to find additional information
        if quality_score < self.quality_threshold:
            webinar_data = await self._enhance_data_with_search(webinar_data, tools['web_search'])

        # Validate required fields
        self._validate_required_fields(webinar_data)

        logger.info(f"Extraction complete with quality score: {quality_score}")
        return webinar_data

    def _validate_url(self, url: str) -> bool:
        """Validate if the URL is properly formatted."""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False

    async def _fetch_page_content(self, url: str, web_fetch_tool) -> str:
        """Fetch webpage content using web_fetch tool."""
        prompt = """
        Extract the following webinar information:
        1. Title and subtitle
        2. Speaker names, titles, and bios
        3. Date, time, and timezone
        4. Target audience
        5. Key topics and takeaways
        6. Registration URL
        7. Company/organizer information
        8. Any brand colors or styling information

        Return as structured JSON.
        """

        result = await web_fetch_tool(url, prompt)
        return result

    def _extract_webinar_data(self, content: str, source_url: str) -> Dict[str, Any]:
        """Parse content and extract structured webinar data."""
        # Initialize data structure
        data = {
            "webinar": {
                "title": None,
                "subtitle": None,
                "description": None,
                "target_audience": None,
                "key_takeaways": [],
                "topics": []
            },
            "event": {
                "date": None,
                "time": None,
                "timezone": None,
                "duration_minutes": None,
                "registration_url": None
            },
            "speakers": [],
            "branding": {
                "company_name": None,
                "logo_url": None,
                "primary_color": None,
                "secondary_color": None
            },
            "metadata": {
                "scraped_at": datetime.utcnow().isoformat(),
                "source_url": source_url,
                "quality_score": 0
            }
        }

        # Try to parse content as JSON first
        try:
            parsed = json.loads(content)
            data = self._merge_data(data, parsed)
        except json.JSONDecodeError:
            # Fall back to pattern matching
            data = self._extract_with_patterns(content, data)

        return data

    def _extract_with_patterns(self, content: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract data using regex patterns when JSON parsing fails."""
        # Extract title
        title_pattern = r'<h1[^>]*>([^<]+)</h1>'
        title_match = re.search(title_pattern, content, re.IGNORECASE)
        if title_match:
            data['webinar']['title'] = title_match.group(1).strip()

        # Extract date patterns
        date_patterns = [
            r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}',
            r'(\d{4}-\d{2}-\d{2})'
        ]

        for pattern in date_patterns:
            date_match = re.search(pattern, content)
            if date_match:
                data['event']['date'] = self._normalize_date(date_match.group(0))
                break

        # Extract time
        time_pattern = r'(\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?)'
        time_match = re.search(time_pattern, content)
        if time_match:
            data['event']['time'] = time_match.group(1)

        # Extract email for registration
        email_pattern = r'register[^"]*["\'](https?://[^"\']+)["\']'
        reg_match = re.search(email_pattern, content, re.IGNORECASE)
        if reg_match:
            data['event']['registration_url'] = reg_match.group(1)

        return data

    def _merge_data(self, base: Dict, new: Dict) -> Dict:
        """Merge extracted data with base structure."""
        for key, value in new.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                base[key] = self._merge_data(base[key], value)
            elif value is not None:
                base[key] = value
        return base

    def _normalize_date(self, date_str: str) -> str:
        """Normalize date to YYYY-MM-DD format."""
        # This is a simplified version - in production, use dateutil
        try:
            # Try various formats
            formats = [
                '%Y-%m-%d',
                '%m/%d/%Y',
                '%d/%m/%Y',
                '%B %d, %Y',
                '%B %d %Y'
            ]
            for fmt in formats:
                try:
                    dt = datetime.strptime(date_str.strip(), fmt)
                    return dt.strftime('%Y-%m-%d')
                except:
                    continue
        except:
            pass
        return date_str

    def _calculate_quality_score(self, data: Dict) -> int:
        """Calculate quality score based on data completeness."""
        score = 0
        max_score = 100

        # Required fields (60 points)
        if data['webinar']['title']:
            score += 15
        if data['speakers'] and len(data['speakers']) > 0:
            score += 15
        if data['event']['date']:
            score += 15
        if data['event']['registration_url']:
            score += 15

        # Optional fields (5 points each, up to 40 points)
        optional_checks = [
            data['webinar']['subtitle'],
            data['webinar']['description'],
            data['webinar']['target_audience'],
            len(data['webinar']['key_takeaways']) > 0,
            len(data['webinar']['topics']) > 0,
            data['event']['time'],
            data['event']['timezone'],
            data['branding']['company_name']
        ]

        for check in optional_checks:
            if check:
                score += 5

        # Bonus for speaker images
        if data['speakers'] and any(s.get('headshot_url') for s in data['speakers']):
            score += 10

        return min(score, max_score)

    async def _enhance_data_with_search(self, data: Dict, web_search_tool) -> Dict:
        """Use web search to find missing information."""
        # Search for speaker information if missing
        if data['speakers']:
            for speaker in data['speakers']:
                if not speaker.get('headshot_url') and speaker.get('name'):
                    search_query = f"{speaker['name']} {speaker.get('company', '')} headshot bio"
                    search_result = await web_search_tool(search_query)
                    # Parse search results to extract additional info
                    # This would need actual implementation based on search tool response format

        return data

    def _validate_required_fields(self, data: Dict) -> None:
        """Ensure all required fields are present."""
        missing = []

        if not data['webinar']['title']:
            missing.append('title')
        if not data['speakers'] or len(data['speakers']) == 0:
            missing.append('speakers')
        if not data['event']['date']:
            missing.append('event.date')
        if not data['event']['registration_url']:
            missing.append('event.registration_url')

        if missing:
            raise ValueError(f"Missing required fields: {', '.join(missing)}")

    def get_prompt(self) -> str:
        """Return the agent prompt for Claude Agent SDK."""
        return """
        You are the WebScraperAgent, specialized in extracting webinar information from landing pages.

        TOOLS AVAILABLE:
        - web_fetch: Fetch webpage content
        - web_search: Find additional information if needed

        EXTRACTION STRATEGY:
        1. Fetch landing page HTML with web_fetch
        2. Look for structured data first (JSON-LD, OpenGraph, Microdata)
        3. Parse HTML for common patterns
        4. Use AI reasoning to infer missing data
        5. If critical data missing, use web_search

        REQUIRED FIELDS:
        - title, speakers[].name, event.date, event.time, event.registration_url

        QUALITY SCORING:
        Calculate quality_score (0-100) based on data completeness.

        NEVER:
        - Invent information that doesn't exist
        - Return fabricated speaker bios or images
        - Guess at dates/times without evidence
        """