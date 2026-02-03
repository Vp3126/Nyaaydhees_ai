import os
import glob
import random
import torch
import torch.nn as nn
import numpy as np
from sklearn.metrics import classification_report
from sklearn.utils.class_weight import compute_class_weight
from transformers import AutoTokenizer, AutoModel

# ==========================================
# 1. CONFIGURATION
# ==========================================
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
MODEL_NAME = "law-ai/InLegalBERT"
SAVE_PATH = "nyay_segmentation_model_merged.pth"

# DIRECTORIES
# 1. Main text (Facts, Analysis, Arguments, Statute)
MAIN_SEGMENTED_DIR = "/home/ravneet/Nyay/dataset/IN-Ext/summary/full/A1"

# 2. Judgement text (The missing piece)
JUDGEMENT_ONLY_DIR = "/home/ravneet/Nyay/dataset/IN-Ext/summary/segment-wise/A1/judgement"

# Labels
LABEL_MAP = {
    "analysis": 0,
    "argument": 1,
    "facts": 2,
    "judgement": 3,
    "statute": 4
}
ID2LABEL = {v: k for k, v in LABEL_MAP.items()}
NUM_CLASSES = len(LABEL_MAP)

# Hyperparameters
HIDDEN_DIM = 256
WINDOW_SIZE = 32
EPOCHS = 8 

# ==========================================
# 2. DATA MERGING LOGIC
# ==========================================
def get_file_splits():
    """
    Finds common files based on the MAIN folder.
    """
    # We base the split on the MAIN folder, assuming judgement files match these names.
    files = [os.path.basename(f) for f in glob.glob(os.path.join(MAIN_SEGMENTED_DIR, "*.txt"))]
    files.sort()
    
    random.seed(42)
    random.shuffle(files)
    
    # 40 / 5 / 5 Split
    total = len(files)
    if total < 50:
        train_end = int(total * 0.8)
        val_end = int(total * 0.9)
    else:
        train_end = 40
        val_end = 45
        
    return files[:train_end], files[train_end:val_end], files[val_end:]

def load_merged_data(filenames):
    """
    Reads from MAIN directory AND appends text from JUDGEMENT directory.
    """
    documents = []
    
    for name in filenames:
        doc_sentences = []
        doc_labels = []
        
        # --- PART A: Load Main Content (Facts, Analysis, etc.) ---
        main_path = os.path.join(MAIN_SEGMENTED_DIR, name)
        if os.path.exists(main_path):
            with open(main_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()

            current_label_id = None
            for line in lines:
                clean_line = line.strip()
                if not clean_line: continue

                # Header Detection
                if clean_line.isupper() and len(clean_line) < 50:
                    header = clean_line.lower()
                    if header in LABEL_MAP:
                        current_label_id = LABEL_MAP[header]
                    else:
                        current_label_id = None
                else:
                    if current_label_id is not None:
                        doc_sentences.append(clean_line)
                        doc_labels.append(current_label_id)

        # --- PART B: Load & Append Judgement Content ---
        # We look for the same filename in the judgement folder
        judgement_path = os.path.join(JUDGEMENT_ONLY_DIR, name)
        
        if os.path.exists(judgement_path):
            with open(judgement_path, 'r', encoding='utf-8', errors='ignore') as f:
                j_lines = f.readlines()
            
            # Label ID for Judgement is 3
            JUDGEMENT_ID = 3
            
            # Append these lines to the document
            count_j = 0
            for line in j_lines:
                clean_line = line.strip()
                if clean_line and not clean_line.isupper(): # Ignore headers inside this file if any
                    doc_sentences.append(clean_line)
                    doc_labels.append(JUDGEMENT_ID)
                    count_j += 1
            
            # Optional debug to ensure data is being found
            # if count_j > 0: print(f"  -> Appended {count_j} judgement lines to {name}")
            
        if doc_sentences:
            documents.append({'text': doc_sentences, 'labels': doc_labels})
            
    return documents

# ==========================================
# 3. MODEL ARCHITECTURE
# ==========================================
class LegalHierarchicalModel(nn.Module):
    def __init__(self, model_name, num_classes, hidden_dim):
        super(LegalHierarchicalModel, self).__init__()
        self.bert = AutoModel.from_pretrained(model_name)
        self.bert.gradient_checkpointing_enable() 
        self.lstm = nn.LSTM(768, hidden_dim, batch_first=True, bidirectional=True)
        self.classifier = nn.Linear(hidden_dim * 2, num_classes)
        
    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        embeddings = outputs.last_hidden_state[:, 0, :]
        lstm_input = embeddings.unsqueeze(0) 
        lstm_out, _ = self.lstm(lstm_input)
        return self.classifier(lstm_out.squeeze(0))

# ==========================================
# 4. TRAINING PIPELINE
# ==========================================
def main():
    print(f"Device: {DEVICE}")
    
    # 1. SPLIT
    train_files, val_files, test_files = get_file_splits()
    print(f"Train: {len(train_files)} | Val: {len(val_files)} | Test: {len(test_files)}")
    
    # 2. LOAD & MERGE
    print("Loading and Merging Data...")
    train_docs = load_merged_data(train_files)
    val_docs = load_merged_data(val_files)
    test_docs = load_merged_data(test_files)

    # 3. CHECK DATA BALANCE
    all_train_labels = [lbl for doc in train_docs for lbl in doc['labels']]
    
    # Check if we actually have Judgement labels now
    unique, counts = np.unique(all_train_labels, return_counts=True)
    print("Label Distribution in Training Set:")
    for u, c in zip(unique, counts):
        print(f"  {ID2LABEL[u].upper()}: {c}")

    if 3 not in unique:
        print("WARNING: 'JUDGEMENT' (ID 3) is still missing! Check the folder path.")

    # 4. COMPUTE WEIGHTS
    classes = np.unique(all_train_labels)
    weights = compute_class_weight(class_weight='balanced', classes=classes, y=all_train_labels)
    
    final_weights = torch.ones(NUM_CLASSES).to(DEVICE)
    for c, w in zip(classes, weights):
        final_weights[c] = w
        
    print(f"Computed Class Weights: {final_weights.cpu().numpy()}")

    # 5. SETUP
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = LegalHierarchicalModel(MODEL_NAME, NUM_CLASSES, HIDDEN_DIM).to(DEVICE)
    optimizer = torch.optim.AdamW(model.parameters(), lr=2e-5)
    criterion = nn.CrossEntropyLoss(weight=final_weights)
    scaler = torch.amp.GradScaler('cuda' if torch.cuda.is_available() else 'cpu')

    # 6. TRAIN
    print("\n--- Starting Training ---")
    best_val_loss = float('inf')
    
    for epoch in range(EPOCHS):
        model.train()
        train_loss = 0
        
        for doc in train_docs:
            full_text = doc['text']
            full_labels = doc['labels']
            optimizer.zero_grad()
            
            for i in range(0, len(full_text), WINDOW_SIZE):
                window_text = full_text[i : i + WINDOW_SIZE]
                window_labels = full_labels[i : i + WINDOW_SIZE]
                
                inputs = tokenizer(window_text, padding=True, truncation=True, 
                                   max_length=128, return_tensors="pt").to(DEVICE)
                labels = torch.tensor(window_labels).to(DEVICE)
                
                with torch.amp.autocast('cuda' if torch.cuda.is_available() else 'cpu'):
                    logits = model(inputs['input_ids'], inputs['attention_mask'])
                    loss = criterion(logits, labels)
                
                scaler.scale(loss).backward()
                train_loss += loss.item()
            
            scaler.step(optimizer)
            scaler.update()
        
        # Validation
        model.eval()
        val_loss = 0
        val_batches = 0
        with torch.no_grad():
            for doc in val_docs:
                full_text = doc['text']
                full_labels = doc['labels']
                for i in range(0, len(full_text), WINDOW_SIZE):
                    window_text = full_text[i : i + WINDOW_SIZE]
                    window_labels = full_labels[i : i + WINDOW_SIZE]
                    inputs = tokenizer(window_text, padding=True, truncation=True, 
                                       max_length=128, return_tensors="pt").to(DEVICE)
                    labels = torch.tensor(window_labels).to(DEVICE)
                    logits = model(inputs['input_ids'], inputs['attention_mask'])
                    loss = criterion(logits, labels)
                    val_loss += loss.item()
                    val_batches += 1
        
        avg_val_loss = val_loss / (val_batches + 1e-9)
        print(f"Epoch {epoch+1} | Train Loss: {train_loss/len(train_docs):.4f} | Val Loss: {avg_val_loss:.4f}")
        
        if avg_val_loss < best_val_loss:
            best_val_loss = avg_val_loss
            torch.save(model.state_dict(), SAVE_PATH)

    # 7. FINAL TEST
    print("\n" + "="*40)
    print("FINAL TESTING (Merged Data)")
    print("="*40)
    
    model.load_state_dict(torch.load(SAVE_PATH))
    model.eval()
    
    all_preds = []
    all_trues = []
    
    with torch.no_grad():
        for doc in test_docs:
            full_text = doc['text']
            full_labels = doc['labels']
            for i in range(0, len(full_text), WINDOW_SIZE):
                window_text = full_text[i : i + WINDOW_SIZE]
                inputs = tokenizer(window_text, padding=True, truncation=True, 
                                   max_length=128, return_tensors="pt").to(DEVICE)
                logits = model(inputs['input_ids'], inputs['attention_mask'])
                preds = torch.argmax(logits, dim=1).cpu().numpy()
                all_preds.extend(preds)
                all_trues.extend(full_labels[i : i + WINDOW_SIZE])

    target_names = [ID2LABEL[i].upper() for i in range(NUM_CLASSES)]
    
    print(classification_report(
        all_trues, 
        all_preds, 
        target_names=target_names, 
        labels=range(NUM_CLASSES), 
        digits=4, 
        zero_division=0
    ))

if __name__ == "__main__":
    main()