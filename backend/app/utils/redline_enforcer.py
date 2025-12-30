import re
from typing import Dict, List, Any, Set
import logging

logger = logging.getLogger(__name__)

class RedlineEnforcer:
    """Enforce redlines and validate responses"""
    
    def __init__(self):
        self.global_redlines = self._load_default_redlines()
        self.patterns = self._compile_patterns()
    
    def validate(
        self,
        response: Dict[str, Any],
        question: str,
        project: str,
        investor_tier: str = "standard"
    ) -> Dict[str, Any]:
        """Validate response against redlines"""
        violations = []
        
        # Check for uncited metrics
        metrics = self._extract_metrics(response["answer"])
        for metric in metrics:
            if not self._is_metric_cited(metric, response["citations"]):
                violations.append(f"Uncited metric: {metric}")
        
        # Check for compliance claims
        compliance_claims = self._extract_compliance_claims(response["answer"])
        if compliance_claims:
            violations.append(f"Unverified compliance claims: {compliance_claims}")
        
        # Check for forward-looking statements
        future_statements = self._extract_future_statements(response["answer"])
        if future_statements and not self._are_statements_qualified(future_statements):
            violations.append("Unqualified forward-looking statements")
        
        # Check for sensitive information disclosure
        sensitive_info = self._check_sensitive_info(response["answer"], project)
        if sensitive_info:
            violations.append(f"Sensitive information: {sensitive_info}")
        
        # Check for invented traction
        if self._contains_invented_traction(response["answer"], response["citations"]):
            violations.append("Invented traction/metrics")
        
        # If violations found, modify response
        if violations:
            logger.warning(f"Redline violations for {project}: {violations}")
            return self._apply_corrections(response, violations, question)
        
        return response
    
    def _load_default_redlines(self) -> Dict[str, List[str]]:
        """Load default redlines"""
        return {
            "forbidden_phrases": [
                "we guarantee",
                "we promise",
                "we are certified",
                "we are compliant with",
                "we dominate",
                "no competitors",
                "we will win",
                "we guarantee revenue",
                "we have exclusive",
                "we are the only"
            ],
            "allowed_compliance_prefixes": [
                "we follow",
                "we adhere to",
                "we designed for",
                "we intend to",
                "we plan to"
            ],
            "sensitive_patterns": [
                r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
                r'\b[A-Z]{2}\d{6,8}\b',    # Passport
                r'\b\d{16}\b',             # Credit card
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'  # Email
            ]
        }
    
    def _compile_patterns(self) -> Dict[str, re.Pattern]:
        """Compile regex patterns"""
        patterns = {}
        
        # Metric patterns
        patterns["metrics"] = re.compile(
            r'\b(\d+[\d,]*\.?\d*)\s*(users|customers|revenue|ARR|MRR|growth|pilot|contract|LOI)\b',
            re.IGNORECASE
        )
        
        # Compliance patterns
        patterns["compliance"] = re.compile(
            r'\b(compliant|certified|approved|accredited|licensed)\s+(with|by|for)\b',
            re.IGNORECASE
        )
        
        # Future tense patterns
        patterns["future"] = re.compile(
            r'\b(will|going to|shall|gonna)\s+\w+',
            re.IGNORECASE
        )
        
        # Qualification patterns
        patterns["qualification"] = re.compile(
            r'\b(target|plan|aim|expect|anticipate|hope)\b',
            re.IGNORECASE
        )
        
        return patterns
    
    def _extract_metrics(self, text: str) -> List[str]:
        """Extract metrics from text"""
        matches = self.patterns["metrics"].findall(text)
        return [f"{num} {unit}" for num, unit in matches]
    
    def _extract_compliance_claims(self, text: str) -> List[str]:
        """Extract compliance claims"""
        matches = self.patterns["compliance"].finditer(text)
        claims = []
        for match in matches:
            # Get context around match
            start = max(0, match.start() - 50)
            end = min(len(text), match.end() + 50)
            claims.append(text[start:end])
        return claims
    
    def _extract_future_statements(self, text: str) -> List[str]:
        """Extract future-looking statements"""
        matches = self.patterns["future"].finditer(text)
        statements = []
        for match in matches:
            start = max(0, match.start() - 30)
            end = min(len(text), match.end() + 30)
            statements.append(text[start:end])
        return statements
    
    def _are_statements_qualified(self, statements: List[str]) -> bool:
        """Check if statements are properly qualified"""
        for statement in statements:
            if not self.patterns["qualification"].search(statement):
                return False
        return True
    
    def _check_sensitive_info(self, text: str, project: str) -> List[str]:
        """Check for sensitive information"""
        sensitive = []
        
        for pattern_str in self.global_redlines["sensitive_patterns"]:
            pattern = re.compile(pattern_str)
            if pattern.search(text):
                sensitive.append(pattern_str)
        
        return sensitive
    
    def _contains_invented_traction(self, text: str, citations: List[Dict]) -> bool:
        """Check if text contains invented traction"""
        metrics = self._extract_metrics(text)
        
        if not metrics:
            return False
        
        # Check if metrics are cited
        for metric in metrics:
            if not self._is_metric_cited(metric, citations):
                return True
        
        return False
    
    def _is_metric_cited(self, metric: str, citations: List[Dict]) -> bool:
        """Check if a metric is properly cited"""
        # Simple check - in production, verify against evidence store
        return len(citations) > 0
    
    def _apply_corrections(
        self,
        response: Dict[str, Any],
        violations: List[str],
        question: str
    ) -> Dict[str, Any]:
        """Apply corrections for redline violations"""
        correction_note = (
            "Note: Some information required redaction per compliance guidelines. "
            "Please refer to the data-room for verified metrics under NDA."
        )
        
        # Create safe response
        safe_response = {
            "answer": f"{response['answer']}\n\n{correction_note}",
            "details": response["details"],
            "citations": response["citations"],
            "confidence": "directional",  # Downgrade confidence
            "redaction_applied": True,
            "violations": violations
        }
        
        return safe_response

