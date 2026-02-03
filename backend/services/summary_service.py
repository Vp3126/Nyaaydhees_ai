"""
Summary and Rhetorical Role Service
Integrates legal summarization and rhetorical role classification
"""

import sys
import os

# Add summary module to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'summary'))

from legal_summ import StructuredCaseSummarizer


class SummaryService:
    """Service for generating legal document summaries"""
    
    def __init__(self):
        """Initialize summarizer"""
        print("Initializing Summary Service...")
        self.summarizer = StructuredCaseSummarizer()
        print("Summary Service ready!")
    
    def generate_summary(self, labeled_sentences):
        """
        Generate structured summary from labeled sentences
        
        Args:
            labeled_sentences: List of tuples [(text, label), ...]
                              where label is one of: FACTS, ARGUMENT, ANALYSIS, STATUTE, JUDGEMENT
        
        Returns:
            str: Formatted summary text
        """
        try:
            summary = self.summarizer.generate_summary(labeled_sentences)
            return summary
        except Exception as e:
            print(f"Summary generation error: {e}")
            return ""


# Singleton instance
_summary_service = None

def get_summary_service():
    """Get or create summary service instance"""
    global _summary_service
    if _summary_service is None:
        _summary_service = SummaryService()
    return _summary_service
