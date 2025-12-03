import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Application configuration"""
    
    # Google Generative AI Configuration
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
    
    # Database Configuration
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./factcheck.db")
    
    # Vector Database Configuration
    VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "./vector_db")
    VECTOR_DB_PERSIST = os.getenv("VECTOR_DB_PERSIST", "True").lower() == "true"
    
    # Web Crawler Configuration
    WEB_CRAWLER_ENABLED = os.getenv("WEB_CRAWLER_ENABLED", "True").lower() == "true"
    WEB_CRAWLER_MAX_CONCURRENT = int(os.getenv("WEB_CRAWLER_MAX_CONCURRENT", "5"))
    WEB_CRAWLER_TIMEOUT = int(os.getenv("WEB_CRAWLER_TIMEOUT", "30"))
    WEB_CRAWLER_CACHE_TTL = int(os.getenv("WEB_CRAWLER_CACHE_TTL", "3600"))  # 1 hour
    
    # RAG Caching Configuration
    RAG_CACHE_ENABLED = os.getenv("RAG_CACHE_ENABLED", "True").lower() == "true"
    RAG_CACHE_TTL = int(os.getenv("RAG_CACHE_TTL", "3600"))  # 1 hour default
    RAG_QUERY_CACHE_SIZE = int(os.getenv("RAG_QUERY_CACHE_SIZE", "1000"))  # Max cached queries
    RAG_EMBEDDING_CACHE_SIZE = int(os.getenv("RAG_EMBEDDING_CACHE_SIZE", "5000"))  # Max cached embeddings
    RAG_SIMILARITY_THRESHOLD = float(os.getenv("RAG_SIMILARITY_THRESHOLD", "0.95"))  # Query similarity threshold for cache reuse
    
    # RSS Feed Configuration
    RSS_FEEDS_UPDATE_INTERVAL = int(os.getenv("RSS_FEEDS_UPDATE_INTERVAL", "3600"))
    
    # LLM Configuration
    LLM_MODEL = os.getenv("LLM_MODEL", "gemini-1.5-pro")
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.3"))
    LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "2048"))
    
    # Server Configuration
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", "8000"))
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    
    # CORS Configuration
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
    
    # RSS Feeds for News Sources
    RSS_FEEDS = [
        # International News Sources
        "https://feeds.bbci.co.uk/news/rss.xml",
        "https://rss.cnn.com/rss/edition.rss",
        "https://feeds.reuters.com/reuters/topNews",
        "https://feeds.npr.org/1001/rss.xml",
        "https://feeds.washingtonpost.com/rss/world",
        "https://feeds.washingtonpost.com/rss/politics",
        "https://feeds.nbcnews.com/nbcnews/public/news",
        "https://feeds.abcnews.com/abcnews/topstories",
        "https://feeds.cbsnews.com/CBSNewsMain",
        "https://feeds.foxnews.com/foxnews/latest",
        
        # Indian News Sources
        "https://timesofindia.indiatimes.com/rssfeedstopstories.cms",
        "https://feeds.feedburner.com/NDTV-LatestNews",
        "https://www.indiatoday.in/rss/1206578",
        "https://indianexpress.com/feed/",
        "https://www.thehindu.com/news/national/?service=rss",
        "https://www.firstpost.com/commonfeeds/v1/mfp/rss/web-stories.xml",
        "https://www.business-standard.com/rss/latest.rss",
        "https://www.dnaindia.com/feeds/india.xml",
        "https://www.storifynews.com/feed/",
        "https://www.amarujala.com/rss/breaking-news.xml",
        "https://www.abcrnews.com/feed/",
        "https://odishabarta.com/feed/",
        "https://thetimesofbengal.com/feed/",
        "https://www.headlinesoftoday.com/feed",
        "https://digpu.com/feed",
        "https://www.agranews.com/feed/",
        "https://feeds.feedburner.com/ScrollinArticles.rss",
        "https://thenorthlines.com/feed/",
        "https://cms.abclive.in/home/rss/1/30",
        "https://prod-qt-images.s3.amazonaws.com/production/thequint/feed.xml",
        "https://www.dailyexcelsior.com/feed/",
        "https://crowdwisdom.live/feed/",
        "https://newstodaynet.com/feed/",
        "https://www.opindia.com/feed/",
        "https://www.orissapost.com/feed/",
        "https://vindhyafirst.com/feed/",
        "http://feeds.indiasnews.net/rss/701ee96610c884a6",
        "https://www.yovizag.com/feed/",
        "https://techgenyz.com/feed/",
        "https://kashmirnews.in/feed/",
        "https://latestnewsupdate4you.blogspot.com/feeds/posts/default",
        "https://starofmysore.com/feed/",
        "https://news.abplive.com/home/feed",
        "https://indianyug.com/feed/",
        "https://hubnetwork.in/feed/",
        "https://theindiabizz.com/feed/",
        "https://apnlive.com/feed",
        "https://bhaskarlive.in/feed/",
        "https://knnindia.co.in/newsfeed/feedbycategory",
        "https://indiaobservers.com/feed/"
    ]
