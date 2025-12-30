import asyncio
from typing import List, Dict, Any, Optional, AsyncGenerator
import logging
from datetime import datetime

from app.services.vector_store import VectorStore
from app.services.deepseek_service import DeepSeekService
from app.services.project_service import ProjectService
from app.utils.redline_enforcer import RedlineEnforcer
from app.utils.chunking import InvestorDocumentChunker
from app.models.schemas import Citation, ConfidenceLevel

logger = logging.getLogger(__name__)

class RAGService:
    """Main RAG service orchestrating retrieval and generation"""
    
    def __init__(self):
        self.vector_store = VectorStore()
        self.llm = DeepSeekService()
        self.project_service = ProjectService()
        self.redline_enforcer = RedlineEnforcer()
        self.chunker = InvestorDocumentChunker()
    
    async def retrieve_context(
        self,
        query: str,
        project: str,
        investor_tier: str = "standard"
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant context for investor query"""
        try:
            # Step 1: Embed query
            query_embedding = await self.vector_store.embed_text(query)
            
            # Step 2: Define retrieval filters
            filters = self._build_filters(project, investor_tier)
            
            # Step 3: Semantic search
            search_results = await self.vector_store.search(
                embedding=query_embedding,
                filters=filters,
                limit=10,
                score_threshold=0.5
            )
            
            # Step 4: Add redlines
            redlines = self.project_service.get_redlines(project)
            redline_context = {
                "content": f"REDLINES:\n{redlines}",
                "metadata": {
                    "source": f"projects/{project}/redlines/global.md",
                    "type": "redline"
                }
            }
            
            # Step 5: Get global redlines
            global_redlines = self.project_service.get_global_redlines()
            global_context = {
                "content": f"GLOBAL REDLINES:\n{global_redlines}",
                "metadata": {
                    "source": "shared/policies/global_redlines.md",
                    "type": "redline"
                }
            }
            
            return [redline_context, global_context] + search_results
            
        except Exception as e:
            logger.error(f"Retrieval error: {str(e)}")
            raise
    
    async def generate_response(
        self,
        question: str,
        context: List[Dict[str, Any]],
        project: str,
        redlines: Dict[str, Any],
        investor_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate response with citations and confidence"""
        try:
            # Build prompt
            prompt = self._build_prompt(
                question=question,
                context=context,
                project=project,
                investor_tier=investor_profile.get("tier", "standard")
            )
            
            # Generate with LLM
            raw_response = await self.llm.generate(
                prompt=prompt,
                temperature=0.1,  # Low for consistency
                max_tokens=1500,
                stream=False
            )
            
            # Parse response
            parsed = self._parse_response(raw_response)
            
            # Enforce redlines
            validated = self.redline_enforcer.validate(
                response=parsed,
                question=question,
                project=project,
                investor_tier=investor_profile.get("tier", "standard")
            )
            
            # Add metadata
            validated["metadata"] = {
                "project": project,
                "timestamp": datetime.utcnow().isoformat(),
                "investor_tier": investor_profile.get("tier"),
                "question_type": self._classify_question(question)
            }
            
            return validated
            
        except Exception as e:
            logger.error(f"Generation error: {str(e)}")
            return self._fallback_response(question, project)
    
    async def stream_response(
        self,
        question: str,
        project: str,
        investor_profile: Dict[str, Any]
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Stream response token by token"""
        # Get context
        context = await self.retrieve_context(
            query=question,
            project=project,
            investor_tier=investor_profile.get("tier", "standard")
        )
        
        # Get redlines for project
        redlines = self.project_service.get_redlines(project)
        
        # Build prompt
        prompt = self._build_prompt(
            question=question,
            context=context,
            project=project,
            investor_tier=investor_profile.get("tier", "standard")
        )
        
        # Collect full response for final parsing
        full_response = ""
        
        # Stream from LLM
        async for chunk in self.llm.stream(prompt, temperature=0.1):
            full_response += chunk
            # Parse citations as they appear
            parsed_chunk = self._parse_streaming_chunk(chunk)
            
            # Yield for WebSocket
            yield {
                "type": "token",
                "content": parsed_chunk["content"],
                "citations": parsed_chunk.get("citations", []),
                "done": False
            }
        
        # After streaming is complete, parse the full response
        parsed = self._parse_response(full_response)
        
        # Enforce redlines
        validated = self.redline_enforcer.validate(
            response=parsed,
            question=question,
            project=project,
            investor_tier=investor_profile.get("tier", "standard")
        )
        
        # Send final completion message
        citations_list = validated.get("citations", [])
        citations_dict = []
        for c in citations_list:
            if isinstance(c, Citation):
                citations_dict.append({"path": c.path, "anchor": c.anchor})
            elif isinstance(c, dict):
                citations_dict.append(c)
            else:
                # Fallback: try to access as attributes
                citations_dict.append({"path": getattr(c, "path", ""), "anchor": getattr(c, "anchor", "")})
        
        yield {
            "type": "token",
            "content": "",
            "citations": citations_dict,
            "confidence": validated.get("confidence", ConfidenceLevel.UNKNOWN).value if hasattr(validated.get("confidence", ConfidenceLevel.UNKNOWN), "value") else str(validated.get("confidence", "unknown")),
            "done": True
        }
    
    def _build_prompt(
        self,
        question: str,
        context: List[Dict[str, Any]],
        project: str,
        investor_tier: str
    ) -> str:
        """Build the complete prompt for DeepSeek"""
        
        # Format context
        context_text = ""
        for i, doc in enumerate(context):
            source = doc["metadata"].get("source", "unknown")
            anchor = doc["metadata"].get("anchor", "")
            context_text += f"[{i+1}] Source: {source} | Anchor: {anchor}\n"
            context_text += f"Content: {doc['content'][:500]}...\n\n"
        
        # Build system prompt
        system_prompt = f"""You are an Investor Pitch Assistant for SoftVenue projects.

HARD RULES (non-negotiable):
1) Scope: You may only use the provided PROJECT_SCOPE documents. Do NOT use general knowledge.
2) Evidence: If a claim is not explicitly supported by the sources, you must say: "That is not available in the approved materials."
3) No hallucinations: Never invent metrics, users, revenue, customers, partnerships, timelines, or legal/compliance status.
4) Confidentiality: Do not disclose sensitive information unless sources explicitly mark it as approved.
5) Accuracy over persuasion: Be investor-grade—honest, precise, calm.
6) Format: Provide a short, direct answer first. Then provide bullet-point support. Then provide citations.
7) Citations: Every factual claim must include a citation of the form: [source_path — anchor].
8) Confidence: End with confidence level: verified|directional|assumption|unknown

PROJECT: {project}
INVESTOR TIER: {investor_tier}

CONTEXT DOCUMENTS:
{context_text}

QUESTION: {question}

RESPONSE TEMPLATE:
Answer:
[2-6 sentences]

Details:
- [bullet points]

Sources:
- [source_path — anchor]

Confidence:
[confidence_level]"""
        
        return system_prompt
    
    def _parse_response(self, raw_response: str) -> Dict[str, Any]:
        """Parse LLM response into structured format"""
        # Extract answer
        answer_start = raw_response.find("Answer:")
        details_start = raw_response.find("Details:")
        sources_start = raw_response.find("Sources:")
        confidence_start = raw_response.find("Confidence:")
        
        answer = raw_response[answer_start+7:details_start].strip() if details_start > 0 else raw_response[answer_start+7:].strip()
        
        # Extract details
        details = []
        if details_start > 0 and sources_start > 0:
            details_text = raw_response[details_start+8:sources_start].strip()
            details = [d.strip("- ").strip() for d in details_text.split("\n") if d.strip()]
        
        # Extract citations
        citations = []
        if sources_start > 0:
            end_pos = confidence_start if confidence_start > 0 else len(raw_response)
            sources_text = raw_response[sources_start+8:end_pos].strip()
            for line in sources_text.split("\n"):
                line = line.strip()
                if line.startswith("-") or line.startswith("•"):
                    # Remove bullet point
                    citation_text = line.lstrip("- •[] ").strip()
                    if " — " in citation_text:
                        path, anchor = citation_text.split(" — ", 1)
                        citations.append(Citation(path=path.strip(), anchor=anchor.strip()))
                    elif citation_text:
                        # Just path, no anchor
                        citations.append(Citation(path=citation_text, anchor=""))
        
        # Extract confidence
        confidence = ConfidenceLevel.UNKNOWN
        if confidence_start > 0:
            confidence_text = raw_response[confidence_start+11:].strip().lower()
            for level in ConfidenceLevel:
                if level.value in confidence_text:
                    confidence = level
                    break
        
        return {
            "answer": answer,
            "details": details,
            "citations": citations,
            "confidence": confidence
        }
    
    def _parse_streaming_chunk(self, chunk: str) -> Dict[str, Any]:
        """Parse streaming chunk"""
        return {
            "content": chunk,
            "citations": [],
            "done": False
        }
    
    def _build_filters(self, project: str, investor_tier: str) -> Dict[str, Any]:
        """Build filters for vector search"""
        base_filters = {
            "must": [
                {"key": "project", "match": {"value": project}},
                {"key": "status", "match": {"value": "approved"}},
            ]
        }
        
        # Add access level filter
        if investor_tier == "standard":
            base_filters["must"].append({
                "key": "access_level", 
                "match": {"value": "public"}
            })
        elif investor_tier == "premium":
            base_filters["must"].append({
                "key": "access_level",
                "match": {"value": {"in": ["public", "premium"]}}
            })
        
        return base_filters
    
    def _classify_question(self, question: str) -> str:
        """Classify question type"""
        question_lower = question.lower()
        if any(word in question_lower for word in ["how many", "how much", "number", "count"]):
            return "metric"
        elif any(word in question_lower for word in ["when", "timeline", "schedule", "date"]):
            return "timeline"
        elif any(word in question_lower for word in ["who", "customer", "partner", "client"]):
            return "relationship"
        elif any(word in question_lower for word in ["compliance", "certified", "legal", "regulation"]):
            return "compliance"
        else:
            return "general"
    
    def _fallback_response(self, question: str, project: str) -> Dict[str, Any]:
        """Fallback response when something goes wrong"""
        return {
            "answer": f"I encountered an issue while processing your question about {project}. Please try again or contact support.",
            "details": [],
            "citations": [],
            "confidence": ConfidenceLevel.UNKNOWN,
            "metadata": {
                "error": True,
                "timestamp": datetime.utcnow().isoformat()
            }
        }

