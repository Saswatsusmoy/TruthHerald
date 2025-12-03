"""
Fact-Checking Service - Main orchestration service
"""
import logging
import uuid
import time
from datetime import datetime
from typing import Dict, Any, List

from models import (
    FactCheckRequest, FactCheckResult, FactCheckResponse,
    VerdictType, ConfidenceLevel, NewsSource
)
from rss_service import RSSService
from rag_system import RAGSystem
from llm_service import LLMService
from config import Config

logger = logging.getLogger(__name__)

class FactCheckService:
    """Main fact-checking service"""
    
    def __init__(self):
        self.rss_service = RSSService()
        self.rag_system = RAGSystem()
        self.llm_service = LLMService()
        self.processing_times = []
        
    async def initialize(self):
        """Initialize services"""
        logger.info("FactCheckService initialized")
        # Pre-load RAG if needed? 
        # For now, we rely on what's in the vector DB or load on demand.
        pass

    async def fact_check(self, request: FactCheckRequest) -> FactCheckResponse:
        """Main fact-checking method"""
        start_time = time.time()
        fact_check_id = str(uuid.uuid4())
        
        try:
            logger.info(f"Fact-checking: {request.claim}")
            
            # 1. Query Expansion & Search
            queries = await self.llm_service.generate_search_queries(request.claim)
            queries.append(request.claim) # Always include original claim
            
            all_results = []
            seen_links = set()
            
            for query in queries:
                results = self.rag_system.search_relevant_news(query, limit=5)
                for article, score in results:
                    if article.link not in seen_links:
                        all_results.append((article, score))
                        seen_links.add(article.link)
            
            # Sort by relevance and take top 10
            relevant_news = sorted(all_results, key=lambda x: x[1], reverse=True)[:10]
            
            if not relevant_news:
                logger.warning("No relevant news found for any query")
            
            # 2. LLM Fact Check
            llm_result = await self.llm_service.fact_check_claim(request.claim, relevant_news)
            
            # 3. Construct Response
            news_sources = []
            for article, score in relevant_news:
                news_sources.append(NewsSource(
                    title=article.title,
                    url=article.link,
                    published_date=article.published,
                    source_name=article.source,
                    content=article.content[:200] + "...",
                    relevance_score=score
                ))
            
            # Ensure list fields are actually lists
            limitations = llm_result.get("limitations", [])
            if isinstance(limitations, str): limitations = [limitations]
                
            supporting_evidence = llm_result.get("supporting_evidence", [])
            if isinstance(supporting_evidence, str): supporting_evidence = [supporting_evidence]
                
            contradicting_evidence = llm_result.get("contradicting_evidence", [])
            if isinstance(contradicting_evidence, str): contradicting_evidence = [contradicting_evidence]
            
            analysis_steps = llm_result.get("analysis_steps", [])
            if isinstance(analysis_steps, str): analysis_steps = [analysis_steps]
            
            result = FactCheckResult(
                id=fact_check_id,
                claim=request.claim,
                verdict=VerdictType(llm_result.get("verdict", "UNVERIFIABLE")),
                confidence=ConfidenceLevel(llm_result.get("confidence", "LOW")),
                truth_score=llm_result.get("truth_score", 0.5),
                component_scores=llm_result.get("scores", {}),
                reasoning=llm_result.get("reasoning", "Analysis failed"),
                methodology="Multi-Query RAG + CoT LLM Verification",
                sources=news_sources,
                supporting_evidence=supporting_evidence,
                contradicting_evidence=contradicting_evidence,
                limitations=limitations,
                analysis_steps=analysis_steps,
                processing_time=time.time() - start_time
            )
            
            return FactCheckResponse(
                success=True,
                result=result,
                message="Fact check completed"
            )
            
        except Exception as e:
            logger.error(f"Fact check failed: {e}")
            return FactCheckResponse(
                success=False,
                error=str(e)
            )

    async def get_fact_check_status(self) -> Dict[str, Any]:
        return {
            "status": "operational",
            "timestamp": datetime.now().isoformat()
        }

    def get_news_sources_info(self) -> List[Dict[str, Any]]:
        return [{"name": url, "url": url} for url in Config.RSS_FEEDS]

# Global instance
fact_check_service = FactCheckService()
