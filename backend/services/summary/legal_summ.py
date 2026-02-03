import numpy as np
import re
from sklearn.feature_extraction.text import TfidfVectorizer

# ==========================================
# 1. DSDR ENGINE (The "Math" Part)
# ==========================================
class DynamicDSDR:
    def __init__(self, coverage_threshold=0.85, min_sents=1, max_sents=10):
        self.threshold = coverage_threshold
        self.min_sents = min_sents
        self.max_sents = max_sents
        self.vectorizer = TfidfVectorizer(stop_words='english')

    def _get_legal_weight(self, text):
        """
        Simple heuristic: Boost sentences with Dates, Acts, or Section numbers.
        Returns a multiplier (1.0 to 2.0).
        """
        score = 1.0
        # Regex for common legal entities
        if re.search(r'\b(Section|Act|Article|Order|Rule|IPC|CrPC)\b', text, re.IGNORECASE):
            score += 0.5
        if re.search(r'\b(19\d{2}|20\d{2})\b', text): # Year detection
            score += 0.2
        if re.search(r'\b(Held|Directed|Dismissed|Allowed|Convicted|Acquitted)\b', text, re.IGNORECASE):
            score += 0.5
        return score

    def summarize(self, sentence_objects):
        """
        Input: List of dicts [{'id': 0, 'text': '...'}, ...]
        Output: List of dicts (Subset of Input)
        """
        if not sentence_objects:
            return []
        
        texts = [obj['text'] for obj in sentence_objects]
        
        # 1. Vectorize
        try:
            X = self.vectorizer.fit_transform(texts).toarray() # (N_Sents x Features)
            V = X.T # (Features x N_Sents)
        except ValueError:
            # Fallback if vocab is empty
            return sentence_objects[:self.min_sents]

        # 2. Apply Legal Weighting (CaseSummarizer Hybrid)
        # We scale the vectors of important sentences so they have "more energy"
        for i, text in enumerate(texts):
            weight = self._get_legal_weight(text)
            V[:, i] *= weight

        # 3. Dynamic Selection (OMP Algorithm)
        initial_norm = np.linalg.norm(V)
        if initial_norm == 0: return sentence_objects[:1]

        current_residual = V.copy()
        selected_indices = []
        
        # Loop until we hit max sentences or coverage threshold
        while len(selected_indices) < self.max_sents:
            # Check coverage
            current_error = np.linalg.norm(current_residual)
            explained = 1 - (current_error / initial_norm)
            
            if len(selected_indices) >= self.min_sents and explained >= self.threshold:
                break
            
            # Select sentence most correlated with residual
            # Projects candidates onto the residual vector
            projections = np.abs(V.T @ current_residual)
            
            # Sort candidates by projection score (descending)
            candidates = np.argsort(np.diag(projections))[::-1]
            
            best_idx = -1
            for idx in candidates:
                if idx not in selected_indices:
                    best_idx = idx
                    break
            
            if best_idx == -1: break
            selected_indices.append(best_idx)

            # Update Residual (Orthogonal Projection)
            S = V[:, selected_indices]
            
            # Solve S * W = V (Project V onto subspace S)
            try:
                W, _, _, _ = np.linalg.lstsq(S, V, rcond=None)
                current_residual = V - (S @ W)
            except:
                break

        # Return the actual objects corresponding to selected indices
        return [sentence_objects[i] for i in selected_indices]

# ==========================================
# 2. STRATEGY ORCHESTRATOR
# ==========================================
class StructuredCaseSummarizer:
    def __init__(self):
        self.dsdr = DynamicDSDR()
        # Define the strict legal order for the final report
        # Matches your LABEL_MAP keys but in logical reading order
        self.presentation_order = ["FACTS", "ARGUMENT", "ANALYSIS", "STATUTE", "JUDGEMENT"]

    def generate_summary(self, labeled_stream):
        """
        The Main Pipeline:
        1. Aggregate by Label
        2. Summarize Independently
        3. Re-order by Original Index
        4. Format
        
        Input: List of tuples [(text, label), (text, label)...]
        """
        
        # --- Step 1: Ingestion & Aggregation ---
        # Buckets to hold all sentences of a specific type
        buckets = {k: [] for k in self.presentation_order}
        
        for global_idx, (text, label) in enumerate(labeled_stream):
            # Clean text slightly (remove excess whitespace)
            clean_text = re.sub(r'\s+', ' ', text).strip()
            
            if label in buckets:
                # Store Global ID to restore flow later
                buckets[label].append({'id': global_idx, 'text': clean_text})

        final_report = []

        # --- Step 2 & 3: Summarize & Re-order ---
        for section in self.presentation_order:
            sentences = buckets[section]
            
            if not sentences:
                continue

            # --- Adaptive Config per Section ---
            if section == "JUDGEMENT":
                # For Judgment, we want high recall. Don't miss the final order.
                self.dsdr.threshold = 0.95 
                self.dsdr.min_sents = 1
                self.dsdr.max_sents = 5
            elif section == "FACTS":
                # Facts need to be comprehensive but not repetitive
                self.dsdr.threshold = 0.85
                self.dsdr.min_sents = 2
                self.dsdr.max_sents = 8
            else:
                # Arguments/Analysis can be more concise
                self.dsdr.threshold = 0.80
                self.dsdr.min_sents = 1
                self.dsdr.max_sents = 5

            # A. Summarize (Returns a subset of the bucket)
            summary_subset = self.dsdr.summarize(sentences)
            
            # B. Re-order (Sort by Global ID)
            # This ensures "Fact 1" appears before "Fact 2" even if Fact 2 was selected first
            summary_subset.sort(key=lambda x: x['id'])
            
            # C. Formatting
            section_text = "\n".join([f"- {item['text']}" for item in summary_subset])
            
            header = f"=== {section} ==="
            final_report.append(f"{header}\n{section_text}\n")

        return "\n".join(final_report)