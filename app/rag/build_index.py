# app/rag/build_index.py
import json
import os
from typing import List, Dict, Any
from app.utils.logger import logger
from app.utils.config import Config

class AssessmentIndexer:
    """Build and manage search index for assessments"""
    
    def __init__(self):
        self.assessments = []
        self.load_catalog()
    
    def load_catalog(self):
        """Load the SHL catalog from JSON file"""
        try:
            catalog_path = Config.ASSESSMENTS_DATA_PATH
            if os.path.exists(catalog_path):
                with open(catalog_path, 'r', encoding='utf-8') as f:
                    self.assessments = json.load(f)
                logger.info(f"Loaded {len(self.assessments)} assessments for indexing")
            else:
                logger.warning(f"Catalog file not found: {catalog_path}")
                self.assessments = []
        except Exception as e:
            logger.error(f"Error loading catalog: {str(e)}")
            self.assessments = []
    
    def build_index(self):
        """Build the search index (currently just loads the catalog)"""
        logger.info("Index built successfully")

# Singleton instance
indexer = AssessmentIndexer()