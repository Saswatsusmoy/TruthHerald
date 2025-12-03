"""
Database models and service for persistent storage
"""
import logging
from datetime import datetime, timezone, timedelta
from typing import List, Optional, Dict, Any
from contextlib import contextmanager

from sqlalchemy import create_engine, Column, String, DateTime, Text, Integer, Index, Boolean, JSON
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from sqlalchemy.pool import StaticPool

from config import Config

# Configure logging
logger = logging.getLogger(__name__)

# Base class for models
Base = declarative_base()

class RSSFeedArticle(Base):
    """Database model for RSS feed articles"""
    __tablename__ = 'rss_feed_articles'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String, nullable=False, index=True)
    link = Column(String, unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    content = Column(Text, nullable=True)
    published = Column(DateTime(timezone=True), nullable=False, index=True)
    source = Column(String, nullable=False, index=True)
    feed_url = Column(String, nullable=True)
    categories = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    is_active = Column(Boolean, default=True, index=True)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "title": self.title,
            "link": self.link,
            "description": self.description,
            "content": self.content,
            "published": self.published.isoformat() if self.published else None,
            "source": self.source,
            "feed_url": self.feed_url,
            "categories": self.categories,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "is_active": self.is_active
        }

class FeedFetchLog(Base):
    """Database model for tracking feed fetch operations"""
    __tablename__ = 'feed_fetch_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    feed_url = Column(String, nullable=False, index=True)
    status = Column(String, nullable=False)  # success, error
    articles_count = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    fetched_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)

class StorageService:
    """Service for database operations"""
    
    def __init__(self, database_url: str = Config.DATABASE_URL):
        self.engine = create_engine(
            database_url,
            connect_args={"check_same_thread": False} if database_url.startswith('sqlite') else {},
            poolclass=StaticPool if database_url.startswith('sqlite') else None,
            echo=False
        )
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, expire_on_commit=False, bind=self.engine)
        self._create_tables()
    
    def _create_tables(self):
        """Create all database tables"""
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Error creating database tables: {e}")
            raise

    @contextmanager
    def get_session(self) -> Session:
        """Context manager for database sessions"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            session.close()

    def save_article(self, article_data: Dict[str, Any]) -> Optional[RSSFeedArticle]:
        """Save or update an RSS article"""
        with self.get_session() as session:
            try:
                existing = session.query(RSSFeedArticle).filter_by(link=article_data['link']).first()
                
                if existing:
                    # Update existing
                    existing.title = article_data.get('title', existing.title)
                    existing.description = article_data.get('description', existing.description)
                    existing.content = article_data.get('content', existing.content)
                    existing.published = article_data.get('published', existing.published)
                    existing.source = article_data.get('source', existing.source)
                    existing.feed_url = article_data.get('feed_url', existing.feed_url)
                    existing.categories = article_data.get('categories', existing.categories)
                    existing.is_active = True
                    session.add(existing)
                    return existing
                else:
                    # Create new
                    new_article = RSSFeedArticle(
                        title=article_data['title'],
                        link=article_data['link'],
                        description=article_data.get('description'),
                        content=article_data.get('content'),
                        published=article_data['published'],
                        source=article_data['source'],
                        feed_url=article_data.get('feed_url'),
                        categories=article_data.get('categories', []),
                        is_active=True
                    )
                    session.add(new_article)
                    return new_article
            except Exception as e:
                logger.error(f"Error saving article: {e}")
                return None

    def save_articles_batch(self, articles_data: List[Dict[str, Any]]) -> Dict[str, int]:
        """Save multiple articles in batch"""
        stats = {'new': 0, 'updated': 0, 'errors': 0}
        
        # Deduplicate input data based on link
        unique_data = {}
        for data in articles_data:
            if data['link'] not in unique_data:
                unique_data[data['link']] = data
        
        with self.get_session() as session:
            for link, data in unique_data.items():
                try:
                    existing = session.query(RSSFeedArticle).filter_by(link=link).first()
                    if existing:
                        existing.title = data.get('title', existing.title)
                        existing.description = data.get('description', existing.description)
                        existing.content = data.get('content', existing.content)
                        existing.published = data.get('published', existing.published)
                        existing.source = data.get('source', existing.source)
                        existing.feed_url = data.get('feed_url', existing.feed_url)
                        existing.categories = data.get('categories', existing.categories)
                        existing.is_active = True
                        stats['updated'] += 1
                    else:
                        new_article = RSSFeedArticle(
                            title=data['title'],
                            link=data['link'],
                            description=data.get('description'),
                            content=data.get('content'),
                            published=data['published'],
                            source=data['source'],
                            feed_url=data.get('feed_url'),
                            categories=data.get('categories', []),
                            is_active=True
                        )
                        session.add(new_article)
                        stats['new'] += 1
                except Exception as e:
                    logger.error(f"Error processing article in batch: {e}")
                    stats['errors'] += 1
        return stats

    def get_recent_articles(self, limit: int = 100, days: int = 7) -> List[RSSFeedArticle]:
        """Get recent active articles"""
        with self.get_session() as session:
            query = session.query(RSSFeedArticle).filter(RSSFeedArticle.is_active == True)
            
            if days > 0:
                cutoff = datetime.now(timezone.utc) - timedelta(days=days)
                query = query.filter(RSSFeedArticle.published >= cutoff)
            
            return query.order_by(RSSFeedArticle.published.desc()).limit(limit).all()

    def get_all_active_articles(self, limit: int = 2000) -> List[RSSFeedArticle]:
        """Get all active articles"""
        with self.get_session() as session:
            return session.query(RSSFeedArticle).filter(
                RSSFeedArticle.is_active == True
            ).order_by(RSSFeedArticle.published.desc()).limit(limit).all()

    def search_articles(self, query: str, limit: int = 20) -> List[RSSFeedArticle]:
        """Search articles by title or content"""
        with self.get_session() as session:
            search_term = f"%{query}%"
            return session.query(RSSFeedArticle).filter(
                RSSFeedArticle.is_active == True,
                (RSSFeedArticle.title.ilike(search_term) | RSSFeedArticle.content.ilike(search_term))
            ).order_by(RSSFeedArticle.published.desc()).limit(limit).all()

    def log_feed_fetch(self, feed_url: str, status: str, articles_count: int = 0, error_message: str = None):
        """Log a feed fetch operation"""
        with self.get_session() as session:
            log = FeedFetchLog(
                feed_url=feed_url,
                status=status,
                articles_count=articles_count,
                error_message=error_message
            )
            session.add(log)

    def get_fetch_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get fetch history"""
        with self.get_session() as session:
            logs = session.query(FeedFetchLog).order_by(FeedFetchLog.fetched_at.desc()).limit(limit).all()
            return [
                {
                    "feed_url": log.feed_url,
                    "status": log.status,
                    "articles_count": log.articles_count,
                    "error_message": log.error_message,
                    "fetched_at": log.fetched_at.isoformat() if log.fetched_at else None
                }
                for log in logs
            ]

    def get_article_count(self, days: int = 7) -> int:
        """Get count of active articles in the last N days"""
        with self.get_session() as session:
            cutoff = datetime.now(timezone.utc) - timedelta(days=days)
            return session.query(RSSFeedArticle).filter(
                RSSFeedArticle.is_active == True,
                RSSFeedArticle.published >= cutoff
            ).count()

    def get_sources_statistics(self) -> Dict[str, int]:
        """Get article count by source"""
        with self.get_session() as session:
            from sqlalchemy import func
            results = session.query(
                RSSFeedArticle.source,
                func.count(RSSFeedArticle.id)
            ).filter(
                RSSFeedArticle.is_active == True,
                RSSFeedArticle.published >= datetime.now(timezone.utc) - timedelta(days=7)
            ).group_by(RSSFeedArticle.source).all()
            return {source: count for source, count in results}

    def cleanup_old_articles(self, days: int = 30) -> int:
        """Mark old articles as inactive"""
        with self.get_session() as session:
            cutoff = datetime.now(timezone.utc) - timedelta(days=days)
            updated = session.query(RSSFeedArticle).filter(
                RSSFeedArticle.published < cutoff,
                RSSFeedArticle.is_active == True
            ).update({"is_active": False})
            return updated

# Global instance
db_service = StorageService()
