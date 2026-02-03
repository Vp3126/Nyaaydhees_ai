"""
Rhetorical Role Classification Service
Classifies legal document sentences into: FACTS, ARGUMENT, ANALYSIS, STATUTE, JUDGEMENT
"""

import torch
import torch.nn as nn
import os
import sys
from transformers import AutoTokenizer, AutoModel

# Configuration
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
MODEL_NAME = "law-ai/InLegalBERT"
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'summary', 'nyay_segmentation_model_merged.pth')

# Model Parameters
HIDDEN_DIM = 256
WINDOW_SIZE = 32

# Label Mapping
LABEL_MAP = {
    0: "ANALYSIS",
    1: "ARGUMENT",
    2: "FACTS",
    3: "JUDGEMENT",
    4: "STATUTE"
}


class LegalHierarchicalModel(nn.Module):
    """Hierarchical model for legal text classification"""
    
    def __init__(self, model_name, num_classes, hidden_dim):
        super(LegalHierarchicalModel, self).__init__()
        self.bert = AutoModel.from_pretrained(model_name)
        self.lstm = nn.LSTM(768, hidden_dim, batch_first=True, bidirectional=True)
        self.classifier = nn.Linear(hidden_dim * 2, num_classes)
        
    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        embeddings = outputs.last_hidden_state[:, 0, :]
        lstm_input = embeddings.unsqueeze(0)
        lstm_out, _ = self.lstm(lstm_input)
        return self.classifier(lstm_out.squeeze(0))


class RhetoricalRoleService:
    """Service for classifying rhetorical roles in legal documents"""
    
    def __init__(self):
        """Initialize model and tokenizer"""
        print(f"Initializing Rhetorical Role Service on {DEVICE}...")
        
        try:
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
            
            # Load model
            self.model = LegalHierarchicalModel(MODEL_NAME, len(LABEL_MAP), HIDDEN_DIM)
            
            # Load weights
            if os.path.exists(MODEL_PATH):
                self.model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
                print(f"✅ Model loaded from {MODEL_PATH}")
            else:
                print(f"⚠️ Model file not found at {MODEL_PATH}")
                print("   Rhetorical role classification will not work!")
                self.model = None
                return
            
            self.model.to(DEVICE)
            self.model.eval()
            print("Rhetorical Role Service ready!")
            
        except Exception as e:
            print(f"Error initializing Rhetorical Role Service: {e}")
            self.model = None
    
    def classify_sentences(self, sentences):
        """
        Classify rhetorical roles for a list of sentences
        
        Args:
            sentences: List of sentence strings
        
        Returns:
            List of tuples [(sentence, label), ...]
        """
        if not self.model or not sentences:
            return [(s, "UNKNOWN") for s in sentences]
        
        try:
            all_preds = []
            
            # Process in windows
            for i in range(0, len(sentences), WINDOW_SIZE):
                window_text = sentences[i : i + WINDOW_SIZE]
                
                inputs = self.tokenizer(
                    window_text, 
                    padding=True, 
                    truncation=True,
                    max_length=128, 
                    return_tensors="pt"
                ).to(DEVICE)
                
                with torch.no_grad():
                    logits = self.model(inputs['input_ids'], inputs['attention_mask'])
                    preds = torch.argmax(logits, dim=1).cpu().tolist()
                
                all_preds.extend([LABEL_MAP[p] for p in preds])
            
            # Return list of (sentence, label) tuples
            return list(zip(sentences, all_preds))
            
        except Exception as e:
            print(f"Rhetorical classification error: {e}")
            return [(s, "UNKNOWN") for s in sentences]


# Singleton instance
_rhetorical_service = None

def get_rhetorical_service():
    """Get or create rhetorical role service instance"""
    global _rhetorical_service
    if _rhetorical_service is None:
        _rhetorical_service = RhetoricalRoleService()
    return _rhetorical_service
