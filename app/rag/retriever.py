# app/rag/retriever.py
import json
import os
from typing import List, Dict, Any, Optional
from app.utils.logger import logger
from app.utils.config import Config

class AssessmentRetriever:
    """Retrieve relevant assessments from the SHL catalog"""
    
    def __init__(self):
        self.assessments = []
        self.load_catalog()
    
    def load_catalog(self):
        """Load the SHL catalog from JSON file"""
        try:
            catalog_path = Config.ASSESSMENTS_DATA_PATH
            
            if not os.path.exists(catalog_path):
                logger.warning(f"Catalog file not found: {catalog_path}")
                self.assessments = []
                return
            
            with open(catalog_path, 'r', encoding='utf-8') as f:
                self.assessments = json.load(f)
            
            logger.info(f"Loaded {len(self.assessments)} assessments from catalog")
            
            # Show some stats
            if self.assessments:
                sample = self.assessments[0]
                logger.info(f"Sample assessment: {sample.get('name', 'Unknown')}")
                
        except json.JSONDecodeError as e:
            logger.error(f"JSON Error in catalog: {str(e)}")
            logger.error(f"Error at line {e.lineno}, column {e.colno}")
            self.assessments = []
        except Exception as e:
            logger.error(f"Error loading catalog: {str(e)}")
            self.assessments = []
    
    def keyword_search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Simple keyword-based search"""
        query_lower = query.lower()
        results = []
        
        for assessment in self.assessments:
            # Search in name, description, and keys
            name = assessment.get('name', '').lower()
            description = assessment.get('description', '').lower()
            keys = ' '.join(assessment.get('keys', [])).lower()
            job_levels = ' '.join(assessment.get('job_levels', [])).lower()
            
            # Simple keyword matching
            if (query_lower in name or 
                query_lower in description or 
                query_lower in keys or
                query_lower in job_levels):
                results.append(assessment)
        
        # Sort by relevance (simple scoring)
        scored_results = []
        for assessment in results:
            score = 0
            name = assessment.get('name', '').lower()
            description = assessment.get('description', '').lower()
            
            if query_lower in name:
                score += 3
            if query_lower in description:
                score += 1
            if any(query_lower in key.lower() for key in assessment.get('keys', [])):
                score += 2
            
            scored_results.append((score, assessment))
        
        # Sort by score descending and return top_k
        scored_results.sort(key=lambda x: x[0], reverse=True)
        return [ass for _, ass in scored_results[:top_k]]
    
    def hybrid_search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Hybrid search - keyword search with relevance scoring"""
        return self.keyword_search(query, top_k)
    
    def get_assessment_by_id(self, entity_id: str) -> Optional[Dict[str, Any]]:
        """Get an assessment by its entity ID"""
        for assessment in self.assessments:
            if assessment.get('entity_id') == entity_id:
                return assessment
        return None
    
    def get_assessment_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """Get an assessment by its name"""
        name_lower = name.lower()
        for assessment in self.assessments:
            if name_lower in assessment.get('name', '').lower():
                return assessment
        return None
    
    def get_catalog_stats(self) -> Dict[str, Any]:
        """Get statistics about the catalog"""
        if not self.assessments:
            return {"total": 0}
        
        total = len(self.assessments)
        keys_set = set()
        job_levels_set = set()
        
        for ass in self.assessments:
            for key in ass.get('keys', []):
                keys_set.add(key)
            for level in ass.get('job_levels', []):
                job_levels_set.add(level)
        
        return {
            "total": total,
            "unique_keys": sorted(list(keys_set)),
            "unique_job_levels": sorted(list(job_levels_set)),
            "key_count": len(keys_set),
            "job_level_count": len(job_levels_set)
        }

# Singleton instance
retriever = AssessmentRetriever()