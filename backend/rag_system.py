import logging
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer, CrossEncoder
from typing import List, Dict, Any, Optional
from datetime import datetime
import os
from pathlib import Path
import numpy as np

from models import RSSFeedItem
from config import Config

logger = logging.getLogger(__name__)

class RAGSystem:
    """Simplified RAG system for reliable retrieval"""
    
    def __init__(self):
        self.embedding_model = self._load_embedding_model()
        self.cross_encoder = self._load_reranker_model()
        self.client = self._init_chromadb()
        self.collection = self._get_or_create_collection()
        
    def _load_embedding_model(self):
        """Load the sentence transformer model"""
        try:
            model_name = 'all-MiniLM-L6-v2' # Fast and good enough
            logger.info(f"Loading embedding model: {model_name}")
            return SentenceTransformer(model_name)
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise

    def _load_reranker_model(self):
        """Load the cross-encoder model for re-ranking"""
        try:
            model_name = 'cross-encoder/ms-marco-MiniLM-L-6-v2'
            logger.info(f"Loading reranker model: {model_name}")
            return CrossEncoder(model_name)
        except Exception as e:
            logger.error(f"Failed to load reranker model: {e}")
            logger.warning("Proceeding without re-ranking capability")
            return None

    def _init_chromadb(self):
        """Initialize ChromaDB client"""
        try:
            db_path = Config.VECTOR_DB_PATH
            os.makedirs(db_path, exist_ok=True)
            
            if Config.VECTOR_DB_PERSIST:
                logger.info(f"Initializing persistent ChromaDB at {db_path}")
                return chromadb.PersistentClient(path=db_path)
            else:
                logger.info("Initializing in-memory ChromaDB")
                return chromadb.Client()
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise

    def _get_or_create_collection(self):
        """Get or create the news collection"""
        try:
            return self.client.get_or_create_collection(
                name="news_articles",
                metadata={"hnsw:space": "cosine"}
            )
        except Exception as e:
            logger.error(f"Failed to get/create collection: {e}")
            raise

    def embed_news_articles(self, articles: List[RSSFeedItem]) -> Dict[str, int]:
        """Embed and store news articles"""
        if not articles:
            return {'stored': 0, 'updated': 0, 'skipped': 0}
            
        stats = {'stored': 0, 'updated': 0, 'skipped': 0}
        
        # Prepare data for batch insertion
        ids = []
        documents = []
        metadatas = []
        
        for article in articles:
            try:
                # Create a unique ID based on the link
                article_id = str(abs(hash(article.link)))
                
                # Prepare metadata
                metadata = {
                    "title": article.title,
                    "link": article.link,
                    "source": article.source,
                    "published": article.published.isoformat() if article.published else datetime.now().isoformat(),
                    "categories": ",".join(article.categories) if article.categories else ""
                }
                
                # Prepare document text for embedding
                # Combine title and description/content for better context
                text_to_embed = f"{article.title}. {article.description or ''} {article.content[:500] or ''}"
                
                ids.append(article_id)
                documents.append(text_to_embed)
                metadatas.append(metadata)
                
            except Exception as e:
                logger.warning(f"Error preparing article {article.link}: {e}")
                continue
        
        if not ids:
            return stats
            
        try:
            # Generate embeddings
            embeddings = self.embedding_model.encode(documents).tolist()
            
            # Upsert to ChromaDB
            self.collection.upsert(
                ids=ids,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas
            )
            
            stats['stored'] = len(ids)
            logger.info(f"Successfully embedded {len(ids)} articles")
            
        except Exception as e:
            logger.error(f"Error upserting to ChromaDB: {e}")
        
        return stats

    def embed_news_articles_if_needed(self, articles: List[RSSFeedItem]) -> Dict[str, int]:
        """Wrapper for embed_news_articles to match interface"""
        # In this simplified version, we just upsert everything. 
        # ChromaDB handles updates efficiently.
        return self.embed_news_articles(articles)

    def search_relevant_news(self, query: str, limit: int = 10) -> List[Any]:
        """Search for relevant news articles with re-ranking"""
        try:
            query_embedding = self.embedding_model.encode([query]).tolist()
            
            # Retrieve more candidates for re-ranking (3x limit)
            fetch_limit = limit * 3
            
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=fetch_limit
            )
            
            candidates = []
            if results['ids'] and results['ids'][0]:
                for i, doc_id in enumerate(results['ids'][0]):
                    metadata = results['metadatas'][0][i]
                    document = results['documents'][0][i]
                    distance = results['distances'][0][i] if 'distances' in results else 0
                    
                    article = RSSFeedItem(
                        title=metadata.get('title', ''),
                        link=metadata.get('link', ''),
                        description=document, # We stored text in document
                        published=datetime.fromisoformat(metadata.get('published')) if metadata.get('published') else datetime.now(),
                        source=metadata.get('source', ''),
                        content=document, # Use the stored document as content
                        categories=metadata.get('categories', '').split(',') if metadata.get('categories') else []
                    )
                    
                    # Initial similarity score
                    similarity = 1 - distance
                    candidates.append((article, similarity))
            
            if not candidates:
                return []
                
            # Re-rank using Cross-Encoder if available
            if self.cross_encoder:
                try:
                    # Prepare pairs for re-ranking: (query, document_text)
                    pairs = [[query, f"{c[0].title}. {c[0].description}"] for c in candidates]
                    
                    # Predict scores (logits)
                    scores = self.cross_encoder.predict(pairs)
                    
                    reranked_results = []
                    for i, (article, _) in enumerate(candidates):
                        # Apply sigmoid to normalize logits to 0-1
                        score = 1 / (1 + np.exp(-scores[i]))
                        reranked_results.append((article, float(score)))
                    
                    # Sort by new score
                    reranked_results.sort(key=lambda x: x[1], reverse=True)
                    return reranked_results[:limit]
                    
                except Exception as e:
                    logger.warning(f"Re-ranking failed, falling back to vector scores: {e}")
                    return candidates[:limit]
            
            return candidates[:limit]
            
        except Exception as e:
            logger.error(f"Error searching news: {e}")
            return []

    def get_vector_db_stats(self) -> Dict[str, Any]:
        """Get stats about the vector DB"""
        try:
            count = self.collection.count()
            return {
                "total_documents": count,
                "collection_name": self.collection.name
            }
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {"error": str(e)}

    def cleanup_old_embeddings(self, days: int = 30):
        """Remove old embeddings"""
        # This is harder in ChromaDB without iterating. 
        # For now, we'll skip complex cleanup or implement a simple metadata filter delete if supported
        pass

    def get_supporting_evidence(self, claim: str, articles: List[Any]) -> List[str]:
        """Extract supporting evidence"""
        # Simplified: just return top sentences from relevant articles that match the claim
        evidence = []
        for article, score in articles[:3]:
            evidence.append(f"From {article.source}: {article.title}")
        return evidence

    def get_contradicting_evidence(self, claim: str, articles: List[Any]) -> List[str]:
        """Extract contradicting evidence"""
        # Simplified placeholder
        return []

    def get_cache_stats(self):
        return {"status": "disabled_in_rewrite"}

    def clear_cache(self, cache_type=None):
        pass
