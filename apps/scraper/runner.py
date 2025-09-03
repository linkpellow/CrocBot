"""
Playwright runner with stealth and proxy management for CrokBot.
"""

import asyncio
import random
import time
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass
from contextlib import asynccontextmanager
import structlog
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from playwright.async_api import Playwright
import aiohttp
import json

logger = structlog.get_logger()


@dataclass
class ProxyConfig:
    """Proxy configuration for scraping."""
    host: str
    port: int
    username: Optional[str] = None
    password: Optional[str] = None
    protocol: str = "http"
    
    @property
    def url(self) -> str:
        """Get proxy URL."""
        if self.username and self.password:
            return f"{self.protocol}://{self.username}:{self.password}@{self.host}:{self.port}"
        return f"{self.protocol}://{self.host}:{self.port}"


@dataclass
class StealthConfig:
    """Stealth configuration for avoiding detection."""
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    viewport_width: int = 1920
    viewport_height: int = 1080
    timezone_id: str = "America/New_York"
    locale: str = "en-US"
    geolocation: Dict[str, float] = None
    permissions: List[str] = None
    extra_http_headers: Dict[str, str] = None
    
    def __post_init__(self):
        if self.geolocation is None:
            self.geolocation = {"latitude": 40.7128, "longitude": -74.0060}  # NYC
        if self.permissions is None:
            self.permissions = ["geolocation"]
        if self.extra_http_headers is None:
            self.extra_http_headers = {
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.5",
                "Accept-Encoding": "gzip, deflate",
                "DNT": "1",
                "Connection": "keep-alive",
                "Upgrade-Insecure-Requests": "1",
            }


class ProxyManager:
    """Manages proxy rotation and health checking."""
    
    def __init__(self, proxies: List[ProxyConfig]):
        self.proxies = proxies
        self.current_index = 0
        self.failed_proxies = set()
        self.proxy_health = {}
    
    def get_next_proxy(self) -> Optional[ProxyConfig]:
        """Get next available proxy."""
        if not self.proxies:
            return None
        
        attempts = 0
        while attempts < len(self.proxies):
            proxy = self.proxies[self.current_index]
            self.current_index = (self.current_index + 1) % len(self.proxies)
            
            if proxy not in self.failed_proxies:
                return proxy
            
            attempts += 1
        
        # Reset failed proxies if all are marked as failed
        if attempts >= len(self.proxies):
            self.failed_proxies.clear()
            return self.proxies[0] if self.proxies else None
        
        return None
    
    def mark_proxy_failed(self, proxy: ProxyConfig):
        """Mark a proxy as failed."""
        self.failed_proxies.add(proxy)
        logger.warning(f"Proxy marked as failed: {proxy.host}:{proxy.port}")
    
    def mark_proxy_success(self, proxy: ProxyConfig):
        """Mark a proxy as successful."""
        if proxy in self.failed_proxies:
            self.failed_proxies.remove(proxy)
        self.proxy_health[proxy] = time.time()
    
    async def check_proxy_health(self, proxy: ProxyConfig) -> bool:
        """Check if a proxy is healthy."""
        try:
            timeout = aiohttp.ClientTimeout(total=10)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(
                    "http://httpbin.org/ip",
                    proxy=proxy.url,
                    ssl=False
                ) as response:
                    if response.status == 200:
                        return True
        except Exception as e:
            logger.warning(f"Proxy health check failed for {proxy.host}:{proxy.port}: {e}")
        
        return False


class StealthManager:
    """Manages stealth techniques to avoid detection."""
    
    def __init__(self, config: StealthConfig):
        self.config = config
    
    async def apply_stealth_techniques(self, page: Page):
        """Apply stealth techniques to a page."""
        try:
            # Set user agent
            await page.set_extra_http_headers(self.config.extra_http_headers)
            
            # Set viewport
            await page.set_viewport_size({
                "width": self.config.viewport_width,
                "height": self.config.viewport_height
            })
            
            # Set timezone and locale
            await page.context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
                
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5],
                });
                
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en'],
                });
                
                Object.defineProperty(navigator, 'platform', {
                    get: () => 'Win32',
                });
            """)
            
            # Set geolocation
            await page.context.grant_permissions(self.config.permissions)
            await page.context.set_geolocation(self.config.geolocation)
            
            # Set timezone
            await page.context.add_init_script(f"""
                Intl.DateTimeFormat = function() {{
                    return {{
                        resolvedOptions: function() {{
                            return {{
                                timeZone: '{self.config.timezone_id}',
                                locale: '{self.config.locale}'
                            }};
                        }}
                    }};
                }};
            """)
            
            # Random mouse movements and scrolling
            await self._add_random_behavior(page)
            
            logger.info("Stealth techniques applied successfully")
            
        except Exception as e:
            logger.error(f"Failed to apply stealth techniques: {e}")
    
    async def _add_random_behavior(self, page: Page):
        """Add random human-like behavior."""
        try:
            # Random scroll
            await page.evaluate("""
                window.scrollTo(0, Math.random() * 100);
            """)
            
            # Random mouse movement
            await page.mouse.move(
                random.randint(100, 800),
                random.randint(100, 600)
            )
            
            # Small delay
            await asyncio.sleep(random.uniform(0.1, 0.5))
            
        except Exception as e:
            logger.debug(f"Random behavior failed: {e}")


class PlaywrightRunner:
    """Main Playwright runner for CrokBot."""
    
    def __init__(
        self,
        stealth_config: Optional[StealthConfig] = None,
        proxy_configs: Optional[List[ProxyConfig]] = None,
        headless: bool = True,
        max_concurrent: int = 3
    ):
        self.stealth_config = stealth_config or StealthConfig()
        self.proxy_manager = ProxyManager(proxy_configs or [])
        self.headless = headless
        self.max_concurrent = max_concurrent
        self.semaphore = asyncio.Semaphore(max_concurrent)
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        
    async def __aenter__(self):
        """Async context manager entry."""
        await self.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.stop()
    
    async def start(self):
        """Start the Playwright runner."""
        try:
            self.playwright = await async_playwright().start()
            
            # Launch browser
            browser_args = [
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--disable-accelerated-2d-canvas",
                "--no-first-run",
                "--no-zygote",
                "--disable-gpu",
                "--disable-background-timer-throttling",
                "--disable-backgrounding-occluded-windows",
                "--disable-renderer-backgrounding",
                "--disable-features=TranslateUI",
                "--disable-ipc-flooding-protection"
            ]
            
            self.browser = await self.playwright.chromium.launch(
                headless=self.headless,
                args=browser_args
            )
            
            logger.info("Playwright runner started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start Playwright runner: {e}")
            raise
    
    async def stop(self):
        """Stop the Playwright runner."""
        try:
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            logger.info("Playwright runner stopped")
        except Exception as e:
            logger.error(f"Error stopping Playwright runner: {e}")
    
    async def create_context(self, proxy: Optional[ProxyConfig] = None) -> BrowserContext:
        """Create a new browser context with stealth and proxy."""
        try:
            context_options = {
                "viewport": {
                    "width": self.stealth_config.viewport_width,
                    "height": self.stealth_config.viewport_height
                },
                "user_agent": self.stealth_config.user_agent,
                "timezone_id": self.stealth_config.timezone_id,
                "locale": self.stealth_config.locale,
                "geolocation": self.stealth_config.geolocation,
                "permissions": self.stealth_config.permissions,
                "extra_http_headers": self.stealth_config.extra_http_headers
            }
            
            if proxy:
                context_options["proxy"] = {
                    "server": f"{proxy.protocol}://{proxy.host}:{proxy.port}",
                    "username": proxy.username,
                    "password": proxy.password
                } if proxy.username and proxy.password else {
                    "server": f"{proxy.protocol}://{proxy.host}:{proxy.port}"
                }
            
            context = await self.browser.new_context(**context_options)
            
            # Apply stealth techniques
            stealth_manager = StealthManager(self.stealth_config)
            page = await context.new_page()
            await stealth_manager.apply_stealth_techniques(page)
            await page.close()
            
            return context
            
        except Exception as e:
            logger.error(f"Failed to create browser context: {e}")
            raise
    
    @asynccontextmanager
    async def get_page(self, proxy: Optional[ProxyConfig] = None):
        """Get a page with proper context management."""
        async with self.semaphore:
            context = None
            try:
                context = await self.create_context(proxy)
                page = await context.new_page()
                
                # Apply stealth techniques
                stealth_manager = StealthManager(self.stealth_config)
                await stealth_manager.apply_stealth_techniques(page)
                
                yield page
                
            finally:
                if context:
                    await context.close()
    
    async def execute_with_retry(
        self,
        func,
        max_retries: int = 3,
        base_delay: float = 1.0,
        *args,
        **kwargs
    ):
        """Execute a function with retry logic."""
        last_exception = None
        
        for attempt in range(max_retries):
            try:
                proxy = self.proxy_manager.get_next_proxy()
                
                async with self.get_page(proxy) as page:
                    result = await func(page, *args, **kwargs)
                    
                    if proxy:
                        self.proxy_manager.mark_proxy_success(proxy)
                    
                    return result
                    
            except Exception as e:
                last_exception = e
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                
                if proxy:
                    self.proxy_manager.mark_proxy_failed(proxy)
                
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt) + random.uniform(0, 1)
                    await asyncio.sleep(delay)
        
        raise last_exception
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform a health check of the runner."""
        try:
            async with self.get_page() as page:
                await page.goto("http://httpbin.org/ip")
                content = await page.content()
                
                return {
                    "status": "healthy",
                    "browser": "running",
                    "stealth": "enabled",
                    "proxies": len(self.proxy_manager.proxies),
                    "active_proxies": len(self.proxy_manager.proxies) - len(self.proxy_manager.failed_proxies)
                }
                
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e)
            }


# Factory function for easy creation
async def create_runner(
    stealth_config: Optional[StealthConfig] = None,
    proxy_configs: Optional[List[ProxyConfig]] = None,
    headless: bool = True,
    max_concurrent: int = 3
) -> PlaywrightRunner:
    """Create and start a Playwright runner."""
    runner = PlaywrightRunner(
        stealth_config=stealth_config,
        proxy_configs=proxy_configs,
        headless=headless,
        max_concurrent=max_concurrent
    )
    await runner.start()
    return runner
