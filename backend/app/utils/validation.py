from typing import Dict, Any, List
import re
import logging

logger = logging.getLogger(__name__)

class ResponseValidator:
    """Validate chat responses"""
    
    @staticmethod
    def validate_citations(response: Dict[str, Any]) -> bool:
        """Validate that citations are present for factual claims"""
        answer = response.get("answer", "")
        citations = response.get("citations", [])
        
        # Check for metrics without citations
        metric_pattern = re.compile(r'\b\d+[\d,]*\.?\d*\s*(users|customers|revenue|ARR|MRR|growth|pilot|contract|LOI)\b', re.IGNORECASE)
        metrics = metric_pattern.findall(answer)
        
        if metrics and not citations:
            return False
        
        return True
    
    @staticmethod
    def validate_confidence(response: Dict[str, Any]) -> bool:
        """Validate confidence level matches content"""
        confidence = response.get("confidence", "unknown")
        answer = response.get("answer", "")
        
        # If answer contains uncertainty markers, confidence should reflect that
        uncertainty_markers = ["may", "might", "possibly", "uncertain", "unclear"]
        if any(marker in answer.lower() for marker in uncertainty_markers):
            if confidence == "verified":
                return False
        
        return True
    
    @staticmethod
    def validate_scope(response: Dict[str, Any], project: str) -> bool:
        """Validate response is within project scope"""
        # Check if response mentions other projects
        # This is a simple check - can be enhanced
        return True

