"""
Advanced RSS Service for robust fetching and processing
"""
import asyncio
import aiohttp
import feedparser
import logging
import time
import random
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse
from bs4 import BeautifulSoup
import re

from models import RSSFeedItem
from config import Config
from database import db_service

logger = logging.getLogger(__name__)

class RSSService:
    """Advanced Service for fetching RSS feeds with robust handling"""
    
    USER_AGENTS = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36',
        'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Mobile/15E148 Safari/604.1'
    ]

    def __init__(self):
        self.feeds = Config.RSS_FEEDS
        self.session = None
        self.last_update = None
        self.semaphore = asyncio.Semaphore(10) # Limit concurrent fetches
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=45, connect=10),
            connector=aiohttp.TCPConnector(limit=20, ssl=False) # Disable SSL verification for broader compatibility
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()

    def _clean_html(self, html_content: str) -> str:
        """Remove HTML tags and clean whitespace"""
        if not html_content:
            return ""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            # Remove scripts and styles
            for script in soup(["script", "style"]):
                script.decompose()
            text = soup.get_text(separator=' ')
            # Clean whitespace
            return re.sub(r'\s+', ' ', text).strip()
        except Exception:
            return html_content

    async def fetch_feed(self, feed_url: str, retries: int = 3) -> List[RSSFeedItem]:
        """Fetch a single feed with retries and robust parsing"""
        async with self.semaphore:
            for attempt in range(retries):
                try:
                    headers = {
                        'User-Agent': random.choice(self.USER_AGENTS),
                        'Accept': 'application/rss+xml, application/xml, application/atom+xml, text/xml;q=0.9, */*;q=0.8',
                        'Cache-Control': 'no-cache'
                    }
                    
                    async with self.session.get(feed_url, headers=headers) as response:
                        if response.status == 200:
                            content = await response.text()
                            return self._parse_feed(content, feed_url)
                        elif response.status in [429, 503]:
                            # Rate limited or server busy, backoff
                            await asyncio.sleep(2 ** attempt)
                        else:
                            logger.warning(f"Failed to fetch {feed_url}: {response.status}")
                            if attempt == retries - 1:
                                return []
                                
                except (aiohttp.ClientError, asyncio.TimeoutError) as e:
                    logger.warning(f"Network error fetching {feed_url} (Attempt {attempt+1}/{retries}): {e}")
                    if attempt < retries - 1:
                        await asyncio.sleep(1)
                    else:
                        return []
                except Exception as e:
                    logger.error(f"Unexpected error fetching {feed_url}: {e}")
                    return []
            return []

    def _parse_feed(self, content: str, feed_url: str) -> List[RSSFeedItem]:
        """Parse feed content robustly"""
        try:
            feed = feedparser.parse(content)
            items = []
            
            # Determine source name
            source_name = feed.feed.get('title', '')
            if not source_name:
                source_name = urlparse(feed_url).netloc.replace('www.', '')
            
            for entry in feed.entries: # No limit, fetch all available
                try:
                    # Title
                    title = entry.get('title', 'Untitled')
                    
                    # Link
                    link = entry.get('link', '')
                    if not link: continue # Skip items without link
                    
                    # Description/Content
                    description = ''
                    if 'summary' in entry:
                        description = entry.summary
                    elif 'description' in entry:
                        description = entry.description
                    
                    # Try to find full content
                    content_text = description
                    if 'content' in entry:
                        # Atom or RSS 2.0 with content module
                        content_list = entry.content
                        if isinstance(content_list, list):
                            content_text = max([c.get('value', '') for c in content_list], key=len)
                    elif 'content_encoded' in entry:
                        content_text = entry.content_encoded
                    
                    # Clean HTML
                    description = self._clean_html(description)[:500] # Truncate description
                    content_text = self._clean_html(content_text)
                    
                    # Date parsing
                    published = datetime.now(timezone.utc)
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        published = datetime.fromtimestamp(time.mktime(entry.published_parsed), tz=timezone.utc)
                    elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                        published = datetime.fromtimestamp(time.mktime(entry.updated_parsed), tz=timezone.utc)
                    
                    # Categories
                    categories = []
                    if 'tags' in entry:
                        categories = [tag.term for tag in entry.tags if tag.get('term')]
                    
                    item = RSSFeedItem(
                        title=title,
                        link=link,
                        description=description,
                        published=published,
                        source=source_name,
                        content=content_text if len(content_text) > len(description) else description,
                        categories=categories
                    )
                    items.append(item)
                    
                except Exception as e:
                    continue
            
            return items
        except Exception as e:
            logger.error(f"Error parsing feed {feed_url}: {e}")
            return []

    async def fetch_all_feeds(self) -> List[RSSFeedItem]:
        """Fetch all feeds concurrently and save to DB"""
        if not self.session:
            raise RuntimeError("Use async context manager")
            
        logger.info(f"Starting fetch for {len(self.feeds)} feeds...")
        start_time = time.time()
        
        tasks = [self.fetch_feed(url) for url in self.feeds]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Deduplicate items based on link
        unique_items = {}
        total_fetched = 0
        
        for res in results:
            if isinstance(res, list):
                total_fetched += len(res)
                for item in res:
                    if item.link not in unique_items:
                        unique_items[item.link] = item
        
        all_items = list(unique_items.values())
        logger.info(f"Fetched {total_fetched} items, {len(all_items)} unique. Time: {time.time() - start_time:.2f}s")
        
        # Save to DB
        articles_data = []
        for item in all_items:
            articles_data.append({
                'title': item.title,
                'link': item.link,
                'description': item.description,
                'content': item.content,
                'published': item.published,
                'source': item.source,
                'categories': item.categories
            })
            
        if articles_data:
            stats = db_service.save_articles_batch(articles_data)
            logger.info(f"DB Save Stats: {stats}")
            
        self.last_update = datetime.now(timezone.utc)
        return all_items

    def get_cached_news(self, force_from_db: bool = False) -> List[RSSFeedItem]:
        """Get news from DB"""
        db_articles = db_service.get_recent_articles(limit=500)
        
        items = []
        for art in db_articles:
            items.append(RSSFeedItem(
                title=art.title,
                link=art.link,
                description=art.description,
                published=art.published,
                source=art.source,
                content=art.content,
                categories=art.categories if art.categories else []
            ))
        return items

    def initialize_from_database(self) -> int:
        return len(self.get_cached_news())
