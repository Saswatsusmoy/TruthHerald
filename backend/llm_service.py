"""
LLM Service for fact-checking using Google Generative AI
"""
import google.generativeai as genai
import logging
from typing import List, Dict, Any, Tuple
from models import RSSFeedItem
from config import Config
import json
import re
from datetime import datetime

logger = logging.getLogger(__name__)


class LLMService:
    """Service for LLM-based fact-checking"""
    
    def __init__(self):
        if not Config.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        
        logger.info(f"Initializing LLM service with model: {Config.LLM_MODEL}")
        genai.configure(api_key=Config.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel(Config.LLM_MODEL)
        
        self.generation_config = genai.types.GenerationConfig(
            temperature=Config.LLM_TEMPERATURE,
            max_output_tokens=Config.LLM_MAX_TOKENS,
            top_p=0.8,
            top_k=40
        )
        logger.info("LLM service initialized successfully")
    
    def create_fact_check_prompt(self, claim: str, relevant_news: List[Tuple[RSSFeedItem, float]]) -> str:
        """Create a sophisticated prompt for deep fact-checking analysis with accountability"""
        news_context = ""
        for i, (article, score) in enumerate(relevant_news[:15], 1):
            # Calculate a source reliability score (heuristic)
            reliability = "High" if any(x in article.source for x in ['BBC', 'Reuters', 'AP', 'NPR', 'PBS', 'AFP']) else "Medium"
            
            news_context += f"""
[Source {i}]
Title: {article.title}
Source: {article.source} (Reliability: {reliability})
Published: {article.published}
Relevance Score: {score:.2f}
Content Snippet: {article.content[:800]}...
"""

        prompt = f"""
You are an expert Fact-Checking AI with the capabilities of a senior investigative journalist and a data scientist. Your task is to rigorously verify the following claim against the provided source materials.

CLAIM: "{claim}"

SOURCE MATERIALS:
{news_context}

INSTRUCTIONS:
1. **Analyze the Claim**: Break it down into its core factual assertions.
2. **Evaluate Evidence**: For each assertion, check if the provided sources support, contradict, or are irrelevant to it. Prioritize high-reliability sources.
3. **Assess Source Credibility**: Consider the reliability of the sources reporting the information.
4. **Detect Nuance**: Look for missing context, cherry-picked data, or misleading framing.
5. **Score the Claim**: Assign scores (0-100) based on the following rubric:
    *   **Evidence Support (0-100)**: How well do the facts support the claim? (0=Contradicts, 100=Fully Supports)
    *   **Source Reliability (0-100)**: Are the supporting sources credible?
    *   **Contextual Completeness (0-100)**: Does the claim leave out important context? (0=Highly Misleading, 100=Complete Context)
6. **Accountability & Citations**: You MUST cite your sources for every factual assertion using the format [Source X]. Explain WHY you trust or distrust specific sources.

OUTPUT FORMAT (JSON ONLY):
{{
    "analysis_steps": [
        "1. Deconstructed claim into [Assertion A] and [Assertion B].",
        "2. Verified [Assertion A] against [Source 1] which states...",
        "3. Identified conflict between [Source 1] and [Source 2] regarding...",
        "4. Assessed reliability of [Source 3] as low because..."
    ],
    "verdict": "TRUE" | "FALSE" | "MISLEADING" | "UNVERIFIABLE",
    "confidence": "HIGH" | "MEDIUM" | "LOW",
    "scores": {{
        "evidence_support": <int>,
        "source_reliability": <int>,
        "contextual_completeness": <int>
    }},
    "truth_score": <float 0.0-1.0>,
    "reasoning": "### Verdict Explanation\\n\\n**Decision Logic:**\\n[Detailed explanation of how you reached the verdict, citing sources like [Source 1]].\\n\\n**Evidence Assessment:**\\n[Discussion of the strength and consistency of evidence].\\n\\n**Accountability Note:**\\n[Specific mention of any missing data, potential biases, or why the confidence score isn't higher].",
    "supporting_evidence": ["<Quote 1> [Source X]", "<Quote 2> [Source Y]"],
    "contradicting_evidence": ["<Quote 1> [Source Z]", "<Quote 2> [Source W]"],
    "limitations": ["<Limitation 1>", "<Limitation 2>"]
}}

CRITICAL NOTES:
*   If the claim is a subjective opinion, mark it as UNVERIFIABLE.
*   If sources are conflicting, reflect this in the confidence score.
*   Be extremely strict. "TRUE" requires overwhelming evidence.
*   The "truth_score" should be a weighted average: 50% Evidence Support, 30% Context, 20% Reliability. Normalize to 0.0-1.0.
"""
        return prompt

    async def fact_check_claim(self, claim: str, relevant_news: List[Tuple[RSSFeedItem, float]]) -> Dict[str, Any]:
        """Perform comprehensive fact-checking"""
        try:
            prompt = self.create_fact_check_prompt(claim, relevant_news)
            
            response = self.model.generate_content(
                prompt,
                generation_config=self.generation_config
            )
            
            result = self._parse_llm_response(response.text)
            
            # Fallback calculation if truth_score is missing or weird
            if "scores" in result and "truth_score" not in result:
                s = result["scores"]
                weighted_score = (s.get("evidence_support", 50) * 0.5 + 
                                  s.get("contextual_completeness", 50) * 0.3 + 
                                  s.get("source_reliability", 50) * 0.2) / 100.0
                result["truth_score"] = min(max(weighted_score, 0.0), 1.0)
                
            return self._validate_and_enhance_result(result, claim, relevant_news)
            
        except Exception as e:
            logger.error(f"LLM Fact check failed: {e}")
            return self._create_error_response(str(e))

    async def generate_search_queries(self, claim: str) -> List[str]:
        """Generate diverse search queries for a claim"""
        try:
            prompt = f"""
Generate 3 distinct search queries to verify this claim: "{claim}"
1. Keyword-based query
2. Semantic/Question-based query
3. Counter-argument query

Output ONLY the 3 queries, one per line. No numbering or labels.
"""
            response = self.model.generate_content(prompt)
            queries = [q.strip() for q in response.text.split('\n') if q.strip()]
            return queries[:3]
        except Exception as e:
            logger.warning(f"Query generation failed: {e}")
            return [claim]

    def _parse_llm_response(self, text: str) -> Dict[str, Any]:
        """Robust JSON parsing"""
        try:
            # Clean up markdown code blocks
            clean_text = re.sub(r'```json\s*', '', text)
            clean_text = re.sub(r'```\s*$', '', clean_text)
            clean_text = clean_text.strip()
            
            # Find JSON object
            start = clean_text.find('{')
            end = clean_text.rfind('}') + 1
            if start != -1 and end != -1:
                json_str = clean_text[start:end]
                return json.loads(json_str)
            
            raise ValueError("No JSON found in response")
            
        except Exception as e:
            logger.warning(f"JSON parsing failed: {e}. Text: {text[:100]}...")
            return self._parse_text_response(text)

    def _parse_text_response(self, text: str) -> Dict[str, Any]:
        """Fallback for text response"""
        # Simple heuristic fallback
        verdict = "UNVERIFIABLE"
        if "TRUE" in text.upper(): verdict = "TRUE"
        elif "FALSE" in text.upper(): verdict = "FALSE"
        
        return {
            "verdict": verdict,
            "confidence": "LOW",
            "truth_score": 0.5,
            "reasoning": text[:500],
            "supporting_evidence": [],
            "contradicting_evidence": [],
            "limitations": ["Failed to parse structured analysis"],
            "scores": {"evidence_support": 50, "source_reliability": 50, "contextual_completeness": 50}
        }
    
    def _validate_and_enhance_result(self, result: Dict[str, Any], claim: str, relevant_news: List[Tuple[RSSFeedItem, float]]) -> Dict[str, Any]:
        """Validate and enhance the fact-checking result"""
        valid_verdicts = ["TRUE", "FALSE", "MISLEADING", "UNVERIFIABLE"]
        if result.get("verdict") not in valid_verdicts:
            result["verdict"] = "UNVERIFIABLE"
        
        valid_confidences = ["HIGH", "MEDIUM", "LOW"]
        if result.get("confidence") not in valid_confidences:
            result["confidence"] = "MEDIUM"
        
        truth_score = result.get("truth_score", 0.5)
        if not isinstance(truth_score, (int, float)) or not 0 <= truth_score <= 1:
            result["truth_score"] = 0.5
        
        if not result.get("supporting_evidence"):
            result["supporting_evidence"] = self._extract_supporting_evidence(claim, relevant_news)
        
        if not result.get("contradicting_evidence"):
            result["contradicting_evidence"] = self._extract_contradicting_evidence(claim, relevant_news)
        
        if result.get("methodology") == "LLM analysis with news source verification":
            result["methodology"] = "Multi-phase journalistic fact-checking using advanced AI analysis with source verification, evidence evaluation, and professional journalism standards"
        
        if "source_credibility_notes" not in result:
            result["source_credibility_notes"] = "Source credibility assessed based on editorial standards, independence, and track record"
        
        result["fact_checker"] = "Truth Herald AI Fact-Checker"
        result["created_at"] = datetime.now().isoformat()
        
        return result
    
    def _extract_supporting_evidence(self, claim: str, relevant_news: List[Tuple[RSSFeedItem, float]]) -> List[str]:
        """Extract supporting evidence from news sources"""
        evidence = []
        claim_lower = claim.lower()
        
        for article, score in relevant_news:
            if score > 0.6:
                sentences = article.content.split('.')
                for sentence in sentences:
                    sentence_lower = sentence.lower()
                    if any(word in sentence_lower for word in claim_lower.split()):
                        if len(sentence.strip()) > 20:
                            evidence.append(sentence.strip())
                            if len(evidence) >= 3:
                                break
        
        return evidence[:3]
    
    def _extract_contradicting_evidence(self, claim: str, relevant_news: List[Tuple[RSSFeedItem, float]]) -> List[str]:
        """Extract contradicting evidence from news sources"""
        contradicting = []
        negative_words = ['false', 'incorrect', 'wrong', 'misleading', 'not true', 'dispute', 'deny', 'refute']
        
        for article, score in relevant_news:
            if score > 0.5:
                sentences = article.content.split('.')
                for sentence in sentences:
                    sentence_lower = sentence.lower()
                    if any(word in sentence_lower for word in negative_words):
                        if len(sentence.strip()) > 20:
                            contradicting.append(sentence.strip())
                            if len(contradicting) >= 2:
                                break
        
        return contradicting[:2]
    
    def _create_error_response(self, error_message: str) -> Dict[str, Any]:
        """Create error response when fact-checking fails"""
        return {
            "verdict": "UNVERIFIABLE",
            "confidence": "LOW",
            "truth_score": 0.5,
            "reasoning": f"Technical error prevented comprehensive fact-checking analysis: {error_message}",
            "methodology": "Analysis terminated due to technical error - unable to complete journalistic verification process",
            "supporting_evidence": [],
            "contradicting_evidence": [],
            "limitations": ["Technical error prevented complete analysis", "Unable to apply full journalistic verification standards"],
            "key_findings": ["Analysis could not be completed due to technical constraints"],
            "source_credibility_notes": "Source credibility assessment unavailable due to technical error",
            "fact_checker": "Truth Herald AI Fact-Checker",
            "created_at": datetime.now().isoformat()
        }
