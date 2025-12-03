"""
Web Crawler Service for scraping full article content from URLs
"""
import aiohttp
import asyncio
from bs4 import BeautifulSoup
from typing import List, Dict, Optional, Tuple, Any
import logging
import re
from urllib.parse import urljoin, urlparse
from datetime import datetime, timezone
import time
from config import Config

logger = logging.getLogger(__name__)


class WebCrawlerService:
    """Service for crawling and scraping article content from URLs"""
    
    def __init__(self):
        self.session = None
        self.timeout = aiohttp.ClientTimeout(
            total=Config.WEB_CRAWLER_TIMEOUT, 
            connect=10, 
            sock_read=20
        )
        self.max_content_length = 50000  # Max characters to extract
        self.scrape_cache = {}  # Simple in-memory cache for scraped content
        self.cache_ttl = Config.WEB_CRAWLER_CACHE_TTL
        
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(
            timeout=self.timeout,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            },
            connector=aiohttp.TCPConnector(
                limit=20,
                limit_per_host=5,
                ttl_dns_cache=300,
                use_dns_cache=True,
            )
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    def _is_cache_valid(self, url: str) -> bool:
        """Check if cached content is still valid"""
        if url not in self.scrape_cache:
            return False
        
        cached_time = self.scrape_cache[url].get('timestamp', 0)
        age = time.time() - cached_time
        return age < self.cache_ttl
    
    def _extract_article_content(self, soup: BeautifulSoup, url: str) -> str:
        """
        Extract main article content from HTML using multiple strategies
        """
        content = ""
        
        # Strategy 1: Look for common article content selectors
        article_selectors = [
            'article',
            '[role="article"]',
            '.article-content',
            '.article-body',
            '.post-content',
            '.entry-content',
            '.content',
            '.story-body',
            '.article-text',
            '#article-content',
            '#article-body',
            '#content',
            '.main-content',
            '.story-content',
            '.article-main',
        ]
        
        for selector in article_selectors:
            elements = soup.select(selector)
            if elements:
                # Get the largest element (likely the main content)
                largest = max(elements, key=lambda e: len(e.get_text()))
                content = largest.get_text(separator=' ', strip=True)
                if len(content) > 500:  # Good content found
                    break
        
        # Strategy 2: If no article tag found, look for main content areas
        if len(content) < 500:
            main_selectors = [
                'main',
                '[role="main"]',
                '.main',
                '#main',
                '.content-wrapper',
            ]
            for selector in main_selectors:
                elements = soup.select(selector)
                if elements:
                    content = elements[0].get_text(separator=' ', strip=True)
                    if len(content) > 500:
                        break
        
        # Strategy 3: Remove common non-content elements
        if content:
            # Remove script and style elements
            for script in soup(['script', 'style', 'nav', 'header', 'footer', 'aside', 'advertisement']):
                script.decompose()
            
            # Get text from body if still no good content
            if len(content) < 500:
                body = soup.find('body')
                if body:
                    content = body.get_text(separator=' ', strip=True)
        
        # Clean up the content
        content = self._clean_content(content)
        
        return content[:self.max_content_length] if content else ""
    
    def _clean_content(self, content: str) -> str:
        """Clean extracted content"""
        if not content:
            return ""
        
        # Remove excessive whitespace
        content = re.sub(r'\s+', ' ', content)
        
        # Remove common website artifacts
        content = re.sub(r'Subscribe.*?newsletter', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Follow us on.*', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Share this.*', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Read more.*', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Continue reading.*', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Advertisement.*', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Cookie.*?policy', '', content, flags=re.IGNORECASE)
        
        # Remove URLs
        content = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', content)
        
        # Remove email addresses
        content = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '', content)
        
        # Remove extra spaces
        content = re.sub(r'\s{2,}', ' ', content).strip()
        
        return content
    
    async def scrape_article(self, url: str, use_cache: bool = True) -> Dict[str, Any]:
        """
        Scrape a single article URL and extract full content
        
        Args:
            url: Article URL to scrape
            use_cache: Whether to use cached content if available
        
        Returns:
            Dictionary with scraped content, title, and metadata
        """
        # Check cache first
        if use_cache and self._is_cache_valid(url):
            logger.debug(f"Using cached content for: {url}")
            return self.scrape_cache[url]['data']
        
        if not self.session:
            raise RuntimeError("WebCrawlerService not initialized. Use async context manager.")
        
        try:
            logger.info(f"Scraping article: {url}")
            
            async with self.session.get(url, allow_redirects=True) as response:
                if response.status != 200:
                    logger.warning(f"Failed to fetch {url}: HTTP {response.status}")
                    return {
                        'url': url,
                        'title': '',
                        'content': '',
                        'success': False,
                        'error': f'HTTP {response.status}',
                        'scraped_at': datetime.now(timezone.utc).isoformat()
                    }
                
                # Detect encoding
                content_type = response.headers.get('Content-Type', '')
                encoding = response.charset or 'utf-8'
                
                # Read content
                html_content = await response.text(encoding=encoding)
                
                # Parse with BeautifulSoup
                soup = BeautifulSoup(html_content, 'lxml')
                
                # Extract title
                title = ""
                if soup.title:
                    title = soup.title.get_text(strip=True)
                else:
                    # Try meta tags
                    og_title = soup.find('meta', property='og:title')
                    if og_title:
                        title = og_title.get('content', '')
                
                # Extract main content
                content = self._extract_article_content(soup, url)
                
                if not content or len(content) < 100:
                    logger.warning(f"Insufficient content extracted from {url} ({len(content)} chars)")
                    return {
                        'url': url,
                        'title': title,
                        'content': '',
                        'success': False,
                        'error': 'Insufficient content extracted',
                        'scraped_at': datetime.now(timezone.utc).isoformat()
                    }
                
                result = {
                    'url': url,
                    'title': title,
                    'content': content,
                    'content_length': len(content),
                    'success': True,
                    'scraped_at': datetime.now(timezone.utc).isoformat()
                }
                
                # Cache the result
                if use_cache:
                    self.scrape_cache[url] = {
                        'data': result,
                        'timestamp': time.time()
                    }
                
                logger.info(f"Successfully scraped {url}: {len(content)} characters")
                return result
                
        except asyncio.TimeoutError:
            logger.warning(f"Timeout scraping {url}")
            return {
                'url': url,
                'title': '',
                'content': '',
                'success': False,
                'error': 'Request timeout',
                'scraped_at': datetime.now(timezone.utc).isoformat()
            }
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return {
                'url': url,
                'title': '',
                'content': '',
                'success': False,
                'error': str(e),
                'scraped_at': datetime.now(timezone.utc).isoformat()
            }
    
    async def scrape_articles_batch(
        self, 
        urls: List[str], 
        max_concurrent: int = 5,
        use_cache: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Scrape multiple articles concurrently
        
        Args:
            urls: List of article URLs to scrape
            max_concurrent: Maximum number of concurrent requests
            use_cache: Whether to use cached content
        
        Returns:
            List of scraped article data
        """
        if not urls:
            return []
        
        # Create semaphore to limit concurrent requests
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def scrape_with_semaphore(url: str):
            async with semaphore:
                return await self.scrape_article(url, use_cache=use_cache)
        
        # Scrape all URLs concurrently
        tasks = [scrape_with_semaphore(url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results and handle exceptions
        scraped_articles = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Exception scraping {urls[i]}: {result}")
                scraped_articles.append({
                    'url': urls[i],
                    'title': '',
                    'content': '',
                    'success': False,
                    'error': str(result),
                    'scraped_at': datetime.now(timezone.utc).isoformat()
                })
            else:
                scraped_articles.append(result)
        
        successful = sum(1 for r in scraped_articles if r.get('success', False))
        logger.info(f"Scraped {successful}/{len(urls)} articles successfully")
        
        return scraped_articles
    
    def clear_cache(self):
        """Clear the scrape cache"""
        self.scrape_cache.clear()
        logger.info("Scrape cache cleared")
