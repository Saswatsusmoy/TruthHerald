"""
Truth Herald Fact-Checking API - Main FastAPI Application
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pydantic import BaseModel

from models import FactCheckRequest, FactCheckResponse
from fact_check_service import fact_check_service
from config import Config
from database import db_service
from typing import Optional, Dict, Any
import re
from urllib.parse import urlparse



# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting Truth Herald Fact-Checking API...")
    try:
        # Database is initialized when imported, just log it
        logger.info("Database service initialized")
        
        # Cleanup old articles on startup (only very old articles, e.g., 90+ days)
        # This ensures articles persist for a reasonable time but prevents database bloat
        try:
            cleaned = db_service.cleanup_old_articles(days=90)
            if cleaned > 0:
                logger.info(f"Cleaned up {cleaned} very old articles (90+ days)")
        except Exception as e:
            logger.warning(f"Error cleaning up old articles: {e}")
        
        await fact_check_service.initialize()
        logger.info("Fact-checking service initialized successfully")
        
        # Initialize RSS service cache from database on startup
        try:
            article_count = fact_check_service.rss_service.initialize_from_database()
            if article_count > 0:
                logger.info(f"RSS service initialized with {article_count} articles from database")
                
                # Pre-load articles into RAG system on startup
                try:
                    news_articles = fact_check_service.rss_service.get_cached_news()
                    if news_articles:
                        logger.info(f"Pre-loading {len(news_articles)} articles into RAG system...")
                        embedding_stats = fact_check_service.rag_system.embed_news_articles(news_articles)
                        logger.info(
                            f"RAG system pre-loaded: {embedding_stats.get('stored', 0)} new, "
                            f"{embedding_stats.get('updated', 0)} updated articles"
                        )
                except Exception as e:
                    logger.warning(f"Error pre-loading RAG system: {e}")
            else:
                logger.info("No articles in database - waiting for manual RSS feed fetch")
        except Exception as e:
            logger.warning(f"Error initializing RSS service from database: {e}")
    except Exception as e:
        logger.error(f"Failed to initialize fact-checking service: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Truth Herald Fact-Checking API...")


# Create FastAPI app
app = FastAPI(
    title="Truth Herald Fact-Checking API",
    description="A robust LLM-based fact-checking system using Google Generative AI and RAG architecture",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=Config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Truth Herald Fact-Checking API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "fact_check": "/fact-check",
            "latest_news": "/latest-news",
            "status": "/status",
            "health": "/health",
            "sources": "/sources (RSS feed sources)",
            "sources_legacy": "/sources/legacy",
            "refresh_news": "/refresh-news",
            "database_stats": "/database/stats",
            "vector_db_stats": "/vector-db/stats",
            "vector_db_cleanup": "/vector-db/cleanup",
            "rag_cache_stats": "/rag/cache/stats",
            "rag_cache_clear": "/rag/cache/clear"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "Truth Herald Fact-Checking API"
    }


@app.get("/status")
async def get_status():
    """Get detailed service status"""
    try:
        status = await fact_check_service.get_fact_check_status()
        return status
    except Exception as e:
        logger.error(f"Error getting service status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sources/legacy")
async def get_news_sources():
    """Get information about available news sources (legacy endpoint)"""
    try:
        sources = fact_check_service.get_news_sources_info()
        return {
            "sources": sources,
            "total_count": len(sources),
            "last_updated": datetime.now(timezone.utc).isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting news sources: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/latest-news")
async def get_latest_news(limit: int = 20):
    """Get latest English news articles from database"""
    try:
        logger.info(f"Fetching latest {limit} news articles from database")
        
        # Always get news articles from database (via RSS service which loads from DB)
        # This ensures persistence across restarts
        if hasattr(fact_check_service, 'rss_service') and fact_check_service.rss_service:
            # Try cache first, but it will load from DB if cache is empty
            news_articles = fact_check_service.rss_service.get_cached_news(force_from_db=False)
            
            # If still empty, force load from database
            if not news_articles:
                logger.info("Cache empty, forcing database load...")
                news_articles = fact_check_service.rss_service.get_cached_news(force_from_db=True)
        else:
            news_articles = []
        
        # If no articles found, return empty result (no auto-fetch)
        if not news_articles:
            logger.info("No articles found in database. Use the 'Fetch RSS Feeds' button to fetch articles.")
            return {
                "success": True,
                "articles": [],
                "message": "No articles found in database. Click 'Fetch RSS Feeds' button to fetch articles.",
                "total_count": 0,
                "last_updated": None
            }
        
        # Sort by publication date (newest first) - get more articles since we'll filter
        sorted_articles = sorted(news_articles, key=lambda x: x.published, reverse=True)[:limit*3]
        
        # Convert to response format (English only, reputed sources)
        formatted_articles = []
        for article in sorted_articles:
            try:
                # Filter out excluded sources
                if article.source == 'Latest News Update':
                    continue
                
                unreliable_sources = ['News Today', 'India Observers', 'Hub Network', 
                                      'The India Bizz', 'Storify News']
                if article.source in unreliable_sources:
                    continue
                
                # Check if English content
                is_english = is_english_content(article.title, article.content)
                is_reputed_source_check = article.source in [
                    'BBC News', 'feeds.bbci.co.uk', 'Reuters', 'CNN', 'NBC News', 
                    'ABC News', 'CBS News', 'NPR', 'Washington Post', 'Fox News',
                    'The Hindu', 'Indian Express', 'Times of India', 'India Today',
                    'Business Standard', 'NDTV', 'Firstpost', 'ABP Live', 'DNA India'
                ]
                
                if not is_english and not is_reputed_source_check:
                    continue
                
                # Determine category
                category = determine_article_category(article.title, article.content)
                
                # Clean up content
                clean_description = clean_article_content(article.description)
                clean_content = clean_article_content(article.content)
                
                formatted_article = {
                    "id": abs(hash(article.link)),
                    "headline": article.title.strip(),
                    "subheadline": clean_description[:150] + "..." if len(clean_description) > 150 else clean_description,
                    "byline": f"By {article.source}",
                    "date": article.published.strftime('%B %d, %Y'),
                    "content": clean_content,
                    "category": category,
                    "readTime": f"{max(1, len(clean_content.split()) // 200)} min read",
                    "url": article.link,
                    "source": article.source,
                    "published": article.published.isoformat()
                }
                formatted_articles.append(formatted_article)
                
                if len(formatted_articles) >= limit:
                    break
            except Exception as e:
                logger.warning(f"Error formatting article: {e}")
                continue
        
        # Get last update time from database if available
        last_updated = None
        if fact_check_service.rss_service and fact_check_service.rss_service.last_update:
            last_updated = fact_check_service.rss_service.last_update.isoformat()
        else:
            # Try to get from database
            try:
                from database import db_service
                recent_articles = db_service.get_recent_articles(limit=1)
                if recent_articles:
                    last_updated = recent_articles[0].updated_at.isoformat()
            except Exception:
                pass
        
        return {
            "success": True,
            "articles": formatted_articles,
            "total_count": len(formatted_articles),
            "last_updated": last_updated,
            "message": f"Retrieved {len(formatted_articles)} latest English news articles from database"
        }
        
    except Exception as e:
        logger.error(f"Error getting latest news: {e}")
        return {
            "success": False,
            "articles": [],
            "message": f"Error retrieving news: {str(e)}",
            "total_count": 0,
            "last_updated": None
        }


def clean_article_content(content: str) -> str:
    """Clean article content by removing unwanted URLs and formatting"""
    if not content:
        return ""
    
    # Remove tracking URLs
    content = re.sub(r'https://ift\.tt/\w+', '', content)
    content = re.sub(r'https://bit\.ly/\w+', '', content)
    content = re.sub(r'https://tinyurl\.com/\w+', '', content)
    content = re.sub(r'https://t\.co/\w+', '', content)
    
    # Remove HTML tags
    content = re.sub(r'<[^>]+>', '', content)
    
    # Remove HTML entities
    content = re.sub(r'&[a-zA-Z]+;', ' ', content)
    content = re.sub(r'&#\d+;', ' ', content)
    
    # Remove extra whitespace
    content = re.sub(r'\s+', ' ', content)
    content = re.sub(r'^\s*<br\s*/?>.*$', '', content, flags=re.MULTILINE)
    
    # Remove RSS feed artifacts
    content = re.sub(r'The post .* appeared first on .*', '', content, flags=re.IGNORECASE)
    content = re.sub(r'Continue reading.*', '', content, flags=re.IGNORECASE)
    content = re.sub(r'Read more.*', '', content, flags=re.IGNORECASE)
    content = re.sub(r'Source:.*', '', content, flags=re.IGNORECASE)
    content = re.sub(r'Filed under:.*', '', content, flags=re.IGNORECASE)
    content = re.sub(r'Tags:.*', '', content, flags=re.IGNORECASE)
    content = re.sub(r'Category:.*', '', content, flags=re.IGNORECASE)
    
    # Remove social media artifacts
    content = re.sub(r'Follow us on.*', '', content, flags=re.IGNORECASE)
    content = re.sub(r'Subscribe to.*', '', content, flags=re.IGNORECASE)
    content = re.sub(r'Share this.*', '', content, flags=re.IGNORECASE)
    
    # Clean up multiple spaces and trim
    content = re.sub(r'\s{2,}', ' ', content).strip()
    
    return content


def is_english_content(title: str, content: str) -> bool:
    """Check if content is primarily in English"""
    text = f"{title} {content}".lower()
    
    # Remove URLs, numbers, and special characters
    text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
    text = re.sub(r'\d+', '', text)
    text = re.sub(r'[^\w\s]', ' ', text)
    
    # Common English words
    english_indicators = [
        'the', 'and', 'to', 'of', 'a', 'in', 'is', 'it', 'you', 'that', 'he', 'was', 
        'for', 'on', 'are', 'as', 'with', 'his', 'they', 'i', 'at', 'be', 'this', 
        'have', 'from', 'or', 'one', 'had', 'by', 'word', 'but', 'not', 'what',
        'all', 'were', 'we', 'when', 'your', 'can', 'said', 'there', 'each', 'which'
    ]
    
    # Non-English script patterns
    non_english_patterns = [
        r'[\u0900-\u097F]',  # Devanagari (Hindi)
        r'[\u0600-\u06FF]',  # Arabic
        r'[\u4e00-\u9fff]',  # Chinese
        r'[\u3040-\u309f]',  # Hiragana
        r'[\u30a0-\u30ff]',  # Katakana
        r'[\u0590-\u05FF]',  # Hebrew
    ]
    
    # Check for non-English scripts
    for pattern in non_english_patterns:
        if re.search(pattern, title + content):
            return False
    
    # Count English indicator words
    words = text.split()
    if len(words) < 5:
        return True
    
    english_word_count = sum(1 for word in words if word in english_indicators)
    english_ratio = english_word_count / len(words) if words else 0
    
    return english_ratio >= 0.05


def determine_article_category(title: str, content: str) -> str:
    """Determine article category based on title and content"""
    title_lower = title.lower()
    content_lower = content.lower()
    combined_text = f"{title_lower} {content_lower}"
    
    categories = {
        "POLITICS": ["government", "election", "policy", "minister", "parliament", "congress", 
                    "senate", "political", "vote", "campaign", "democracy"],
        "BUSINESS": ["business", "economy", "market", "stock", "finance", "company", "corporate", 
                    "revenue", "profit", "investment", "trade"],
        "TECHNOLOGY": ["technology", "tech", "ai", "artificial intelligence", "software", 
                      "digital", "cyber", "internet", "startup", "innovation"],
        "HEALTH": ["health", "medical", "doctor", "hospital", "disease", "treatment", 
                  "medicine", "healthcare", "covid", "vaccine"],
        "SPORTS": ["sports", "football", "cricket", "basketball", "tennis", "olympics", 
                  "match", "game", "player", "team"],
        "SCIENCE": ["science", "research", "study", "scientist", "discovery", "experiment", 
                   "climate", "environment", "space", "physics"],
        "ENTERTAINMENT": ["entertainment", "movie", "film", "actor", "celebrity", "music", 
                        "concert", "show", "television", "bollywood"],
        "WORLD": ["international", "world", "global", "country", "nation", "foreign", 
                 "diplomatic", "war", "conflict", "peace"]
    }
    
    category_scores = {}
    for category, keywords in categories.items():
        score = sum(1 for keyword in keywords if keyword in combined_text)
        if score > 0:
            category_scores[category] = score
    
    if category_scores:
        return max(category_scores, key=category_scores.get)
    else:
        return "NEWS"


@app.post("/refresh-news")
async def refresh_news_cache():
    """Fetch RSS feeds and store in database"""
    try:
        logger.info("Manual RSS feed refresh requested")
        
        # Fetch all feeds and save to database
        async with fact_check_service.rss_service as rss:
            articles = await rss.fetch_all_feeds()
        
        # Reload cache from database to ensure it's up-to-date
        try:
            logger.info("Reloading cache from database after fetch...")
            fact_check_service.rss_service.get_cached_news(force_from_db=True)
            logger.info("Cache reloaded successfully")
        except Exception as e:
            logger.warning(f"Error reloading cache: {e}")
        
        # Update RAG system with new articles (smart embedding - only new/updated)
        try:
            embedding_stats = fact_check_service.rag_system.embed_news_articles_if_needed(articles, force=False)
            if embedding_stats.get('skipped_all', False):
                logger.info("All articles already embedded - no updates needed")
            else:
                logger.info(
                    f"Updated RAG system: {embedding_stats.get('stored', 0)} new, "
                    f"{embedding_stats.get('updated', 0)} updated, "
                    f"{embedding_stats.get('skipped', 0)} already embedded articles"
                )
        except Exception as e:
            logger.warning(f"Error updating RAG system: {e}")
        
        # Get statistics from database
        try:
            from database import db_service
            total_in_db = db_service.get_article_count(days=90)
        except Exception:
            total_in_db = len(articles)
        
        stats = {
            "total_articles": len(articles),
            "total_in_database": total_in_db,
            "articles_by_source": {}
        }
        
        # Count articles by source
        for article in articles:
            source = article.source
            stats["articles_by_source"][source] = stats["articles_by_source"].get(source, 0) + 1
        
        return {
            "success": True,
            "message": f"Successfully fetched and stored {len(articles)} articles from RSS feeds. Database now contains {total_in_db} total articles.",
            "total_articles": len(articles),
            "total_in_database": total_in_db,
            "sources_count": len(stats["articles_by_source"]),
            "articles_by_source": stats["articles_by_source"],
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    except Exception as e:
        logger.error(f"Error refreshing news cache: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching RSS feeds: {str(e)}"
        )


@app.post("/fact-check", response_model=FactCheckResponse)
async def fact_check_endpoint(request: FactCheckRequest):
    """Main fact-checking endpoint"""
    try:
        # Validate request
        if not request.claim or not request.claim.strip():
            raise HTTPException(
                status_code=400,
                detail="Claim cannot be empty"
            )
        
        if len(request.claim) > 1000:
            raise HTTPException(
                status_code=400,
                detail="Claim too long (maximum 1000 characters)"
            )
        
        logger.info(f"Received fact-check request: {request.claim[:100]}...")
        
        # Perform fact-checking
        result = await fact_check_service.fact_check(request)
        
        if not result.success:
            raise HTTPException(
                status_code=500,
                detail=result.error or "Fact-checking failed"
            )
        
        logger.info(f"Fact-check completed successfully: {result.result.verdict.value}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in fact-check endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


@app.post("/fact-check/batch")
async def batch_fact_check(requests: list[FactCheckRequest]):
    """Batch fact-checking endpoint for multiple claims"""
    try:
        if len(requests) > 10:
            raise HTTPException(
                status_code=400,
                detail="Maximum 10 claims per batch request"
            )
        
        results = []
        for i, request in enumerate(requests):
            try:
                result = await fact_check_service.fact_check(request)
                results.append({
                    "index": i,
                    "claim": request.claim,
                    "result": result
                })
            except Exception as e:
                results.append({
                    "index": i,
                    "claim": request.claim,
                    "error": str(e)
                })
        
        return {
            "batch_results": results,
            "total_processed": len(requests),
            "successful": len([r for r in results if "result" in r])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in batch fact-check: {e}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


@app.get("/metrics")
async def get_metrics():
    """Get service metrics"""
    try:
        status = await fact_check_service.get_fact_check_status()
        return {
            "service_metrics": status.get("performance", {}),
            "component_status": status.get("components", {}),
            "timestamp": status.get("timestamp")
        }
    except Exception as e:
        logger.error(f"Error getting metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/database/stats")
async def get_database_stats():
    """Get database statistics"""
    try:
        stats = {
            "total_articles_7d": db_service.get_article_count(days=7),
            "total_articles_30d": db_service.get_article_count(days=30),
            "sources_statistics": db_service.get_sources_statistics(),
            "recent_fetch_logs": db_service.get_fetch_history(limit=20)
        }
        return stats
    except Exception as e:
        logger.error(f"Error getting database stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/vector-db/stats")
async def get_vector_db_stats():
    """Get vector database statistics"""
    try:
        stats = fact_check_service.rag_system.get_vector_db_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting vector DB stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/rag/cache/stats")
async def get_rag_cache_stats():
    """Get RAG cache statistics"""
    try:
        stats = fact_check_service.rag_system.get_cache_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting RAG cache stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/rag/cache/clear")
async def clear_rag_cache(cache_type: Optional[str] = None):
    """Clear RAG cache (all or specific type)"""
    try:
        fact_check_service.rag_system.clear_cache(cache_type)
        return {
            'success': True,
            'message': f"Cache cleared: {cache_type if cache_type else 'all'}"
        }
    except Exception as e:
        logger.error(f"Error clearing RAG cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/vector-db/cleanup")
async def cleanup_vector_database(days: int = 30):
    """Clean up old embeddings from vector database"""
    try:
        if days < 1 or days > 365:
            raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
        result = fact_check_service.rag_system.cleanup_old_embeddings(days=days)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cleaning up vector database: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sources")
async def get_rss_sources():
    """Get detailed information about all RSS feed sources"""
    try:
        from database import db_service
        
        # Source name mapping from RSS service
        source_mapping = {
            # International Sources
            'bbc.co.uk': 'BBC News', 'cnn.com': 'CNN', 'reuters.com': 'Reuters',
            'npr.org': 'NPR', 'washingtonpost.com': 'Washington Post',
            'nbcnews.com': 'NBC News', 'abcnews.com': 'ABC News',
            'cbsnews.com': 'CBS News', 'foxnews.com': 'Fox News',
            
            # Indian Sources
            'timesofindia.indiatimes.com': 'Times of India', 'ndtv.com': 'NDTV',
            'indiatoday.in': 'India Today', 'indianexpress.com': 'Indian Express',
            'thehindu.com': 'The Hindu', 'firstpost.com': 'Firstpost',
            'business-standard.com': 'Business Standard', 'dnaindia.com': 'DNA India',
            'storifynews.com': 'Storify News', 'amarujala.com': 'Amar Ujala',
            'abcrnews.com': 'ABC News (Regional)', 'odishabarta.com': 'Odisha Barta',
            'thetimesofbengal.com': 'Times of Bengal',
            'headlinesoftoday.com': 'Headlines of Today', 'digpu.com': 'Digpu',
            'agranews.com': 'Agra News', 'scroll.in': 'Scroll.in',
            'thenorthlines.com': 'The North Lines', 'abclive.in': 'ABC Live',
            'thequint.com': 'The Quint', 'dailyexcelsior.com': 'Daily Excelsior',
            'crowdwisdom.live': 'Crowd Wisdom', 'newstodaynet.com': 'News Today',
            'opindia.com': 'OpIndia', 'orissapost.com': 'Orissa Post',
            'vindhyafirst.com': 'Vindhya First', 'indiasnews.net': 'India News',
            'yovizag.com': 'Yo! Vizag', 'techgenyz.com': 'TechGenYZ',
            'kashmirnews.in': 'Kashmir News',
            'latestnewsupdate4you.blogspot.com': 'Latest News Update',
            'starofmysore.com': 'Star of Mysore', 'abplive.com': 'ABP Live',
            'indianyug.com': 'Indian Yug', 'hubnetwork.in': 'Hub Network',
            'theindiabizz.com': 'The India Bizz', 'apnlive.com': 'APN Live',
            'bhaskarlive.in': 'Bhaskar Live', 'knnindia.co.in': 'KNN India',
            'indiaobservers.com': 'India Observers'
        }
        
        # Get statistics from database
        sources_stats = db_service.get_sources_statistics()
        total_articles_7d = db_service.get_article_count(days=7)
        total_articles_30d = db_service.get_article_count(days=30)
        
        # Get feed fetch history (now returns dictionaries)
        fetch_history = db_service.get_fetch_history(limit=100)
        feed_status = {}
        for log in fetch_history:
            feed_url = log['feed_url']
            if feed_url not in feed_status:
                feed_status[feed_url] = {
                    'last_status': log['status'],
                    'last_fetch': log['fetched_at'],
                    'articles_fetched': log['articles_fetched'],
                    'articles_new': log['articles_new'],
                    'articles_updated': log['articles_updated'],
                }
        
        # Categorize feeds
        international_feeds = []
        indian_feeds = []
        
        for feed_url in Config.RSS_FEEDS:
            parsed = urlparse(feed_url)
            domain = parsed.netloc.lower().replace('www.', '')
            source_name = source_mapping.get(domain, domain.split('.')[0].title() if domain else 'Unknown')
            
            # Get article count for this source
            article_count_7d = sources_stats.get(source_name, 0)
            
            # Get feed status
            status_info = feed_status.get(feed_url, {
                'last_status': 'unknown',
                'last_fetch': None,
                'articles_fetched': 0,
                'articles_new': 0,
                'articles_updated': 0,
            })
            
            feed_info = {
                'url': feed_url,
                'domain': domain,
                'name': source_name,
                'article_count_7d': article_count_7d,
                'status': status_info['last_status'],
                'last_fetch': status_info['last_fetch'],
                'articles_fetched': status_info['articles_fetched'],
            }
            
            # Categorize
            indian_domains = ['indiatimes', 'ndtv', 'indiatoday', 'indianexpress', 'thehindu', 
                            'firstpost', 'business-standard', 'dnaindia', 'storifynews', 
                            'amarujala', 'abcrnews', 'odishabarta', 'thetimesofbengal',
                            'headlinesoftoday', 'digpu', 'agranews', 'scroll', 'thenorthlines',
                            'abclive', 'thequint', 'dailyexcelsior', 'crowdwisdom', 'newstodaynet',
                            'opindia', 'orissapost', 'vindhyafirst', 'indiasnews', 'yovizag',
                            'techgenyz', 'kashmirnews', 'latestnewsupdate4you', 'starofmysore',
                            'abplive', 'indianyug', 'hubnetwork', 'theindiabizz', 'apnlive',
                            'bhaskarlive', 'knnindia', 'indiaobservers']
            
            if any(ind_domain in domain for ind_domain in indian_domains):
                indian_feeds.append(feed_info)
            else:
                international_feeds.append(feed_info)
        
        return {
            'success': True,
            'total_feeds': len(Config.RSS_FEEDS),
            'total_articles_7d': total_articles_7d,
            'total_articles_30d': total_articles_30d,
            'international_feeds': international_feeds,
            'indian_feeds': indian_feeds,
            'timestamp': datetime.now(timezone.utc).isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting RSS sources: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "status_code": exc.status_code
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "status_code": 500
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=Config.HOST,
        port=Config.PORT,
        reload=Config.DEBUG,
        log_level="info"
    )
