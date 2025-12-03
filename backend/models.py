"""
Data models for Truth Herald Fact-Checking API
"""
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class VerdictType(str, Enum):
    """Fact-check verdict types"""
    TRUE = "TRUE"
    FALSE = "FALSE"
    MISLEADING = "MISLEADING"
    UNVERIFIABLE = "UNVERIFIABLE"


class ConfidenceLevel(str, Enum):
    """Confidence levels for fact-checking results"""
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class NewsSource(BaseModel):
    """News source information"""
    title: str = Field(..., description="Article title")
    url: str = Field(..., description="Article URL")
    published_date: datetime = Field(..., description="Publication date")
    source_name: str = Field(..., description="Source name")
    content: str = Field(..., description="Article content snippet")
    relevance_score: float = Field(..., ge=0.0, le=1.0, description="Relevance score (0.0-1.0)")


class FactCheckRequest(BaseModel):
    """Request model for fact-checking"""
    claim: str = Field(..., min_length=1, max_length=1000, description="Claim to fact-check")
    context: Optional[str] = Field(None, max_length=2000, description="Additional context")
    user_id: Optional[str] = Field(None, description="User identifier")


class FactCheckResult(BaseModel):
    """Fact-checking result model"""
    id: str = Field(..., description="Unique fact-check ID")
    claim: str = Field(..., description="Original claim")
    verdict: VerdictType = Field(..., description="Fact-check verdict")
    confidence: ConfidenceLevel = Field(..., description="Confidence level")
    truth_score: float = Field(..., ge=0.0, le=1.0, description="Truth score (0.0-1.0)")
    reasoning: str = Field(..., description="Detailed reasoning")
    methodology: str = Field(..., description="Methodology used")
    sources: List[NewsSource] = Field(default_factory=list, description="News sources consulted")
    supporting_evidence: List[str] = Field(default_factory=list, description="Supporting evidence")
    contradicting_evidence: List[str] = Field(default_factory=list, description="Contradicting evidence")
    limitations: List[str] = Field(default_factory=list, description="Limitations of the analysis")
    fact_checker: str = Field(default="Truth Herald AI Fact-Checker", description="Fact-checker identifier")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    processing_time: float = Field(..., ge=0.0, description="Processing time in seconds")
    component_scores: Dict[str, int] = Field(default_factory=dict, description="Breakdown of scores")
    analysis_steps: List[str] = Field(default_factory=list, description="Step-by-step analysis process (CoT)")


class FactCheckResponse(BaseModel):
    """Response model for fact-checking endpoint"""
    success: bool = Field(..., description="Whether the fact-check was successful")
    result: Optional[FactCheckResult] = Field(None, description="Fact-check result")
    error: Optional[str] = Field(None, description="Error message if failed")
    message: Optional[str] = Field(None, description="Additional message")


class RSSFeedItem(BaseModel):
    """RSS feed item model"""
    title: str = Field(..., description="Article title")
    link: str = Field(..., description="Article URL")
    description: str = Field(default="", description="Article description")
    published: datetime = Field(..., description="Publication date")
    source: str = Field(..., description="Source name")
    content: str = Field(default="", description="Article content")
    categories: List[str] = Field(default_factory=list, description="Article categories")


class NewsAnalysis(BaseModel):
    """News article analysis model"""
    relevance_score: float = Field(..., ge=0.0, le=1.0, description="Relevance score")
    sentiment_score: float = Field(..., ge=-1.0, le=1.0, description="Sentiment score")
    key_entities: List[str] = Field(default_factory=list, description="Key entities")
    summary: str = Field(..., description="Article summary")
    credibility_score: float = Field(..., ge=0.0, le=1.0, description="Credibility score")
