#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generator for Phase 3 S-BTW-PCO Colab GPU Training Notebook
File: scripts/generate_phase3_colab_notebook.py
Author: Antigravity AI / M.Tech Dissertation Benchmark
Governance: Strict Zero-Retraining / Evaluation Firewall Protected / Solution B
"""

import json
import os

OUT_NOTEBOOK = "notebooks/Phase3_Projector_Training_COLAB.ipynb"


def make_cell(cell_type, source):
    lines = [line + "\n" for line in source.split("\n")]
    if lines and lines[-1] == "\n":
        lines[-1] = ""
    cell = {
        "cell_type": cell_type,
        "metadata": {},
        "source": lines
    }
    if cell_type == "code":
        cell["execution_count"] = None
        cell["outputs"] = []
    return cell


def build_notebook():
    cells = []

    # Cell 1: Header Markdown
    c1 = """# Phase 3: S-BTW-PCO Hyperspherical Projector Training Pipeline
## M.Tech Dissertation: Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection
### Architecture: Solution B (73-Dimensional Decoupled Feature Projector)
**Document ID:** `NOTEBOOK-PHASE3-SBTW-PCO-TRAINING-COLAB-V1.0`  
**Governing Standard:** IEEE TIFS / ACM TOPS  
**Implementation Gate:** Pre-Training Sanity Certified / Strict Zero-Retraining Firewall

---

### Architectural Specification (Solution B):
- **Input Space:** Strictly the 73 canonical robust-scaled flow features $\Phi_{\\text{robust}}(x) \\in \\mathbb{R}^{73}$.
- **Decoupled Backbones:** Frozen tree ensembles (XGBoost, Random Forest) are completely decoupled from projector input (absolute immunity to in-sample tree probability saturation).
- **Network Structure:** $\\text{Dense}(73 \\to 64) \\to \\text{Mish} \\to \\text{LayerNorm}(64) \\to \\text{Dropout}(0.10) \\to \\text{Dense}(64 \\to 32) \\to \\text{L2-Norm} (\\mathbb{S}^{31})$.
- **Trainable Parameters:** Exactly **6,944 parameters** ($\\approx 27.78\\text{ KB}$ float32).
- **Objective Function:** $\\mathcal{L}_{\\text{total}} = \\mathcal{L}_{\\text{pair}} + \\beta \\mathcal{L}_{\\text{tail}}$ ($\\beta = 0.25$, margin $m = 1.50$, running EMA centroid $\\mathbf{c}_{\\text{EMA}}$).
- **Conformal Calibration:** Pure source-calibrated threshold on `cal_clean_m2` ($204,453$ benign flows, $k^* = 204,250$)."""
    cells.append(make_cell("markdown", c1))

    # Cell 2: Dependencies and Seed
    c2 = """# [Cell 2] Environment Initialization, Deterministic Seeding & GPU Check
import os
import sys
import json
import time
import math
import random
import hashlib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from tqdm import tqdm

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader

# -------------------------------------------------------------
# DETERMINISTIC RANDOM SEED CONFIGURATION
# -------------------------------------------------------------
SEED = 2026

def seed_everything(seed=SEED):
    random.seed(seed)
    os.environ['PYTHONHASHSEED'] = str(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

seed_everything(SEED)

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"Device configured: {device}")
if torch.cuda.is_available():
    print(f"GPU Model: {torch.cuda.get_device_name(0)}")
    print(f"Memory Allocated: {torch.cuda.memory_allocated(0)/(1024**2):.2f} MB")
else:
    print("WARNING: CUDA unavailable. Running on CPU.")"""
    cells.append(make_cell("code", c2))

    # Cell 3: Drive Mount & Path Configuration
    c3 = """# [Cell 3] Google Drive Mount & Directory Configuration
from google.colab import drive
drive.mount('/content/drive')

# Configure paths (Update PROJECT_ROOT to your Google Drive dissertation directory)
PROJECT_ROOT = '/content/drive/MyDrive/Dissertation_Project'
DATA_DIR = os.path.join(PROJECT_ROOT, 'data/processed')
PHASE3_DIR = os.path.join(DATA_DIR, 'phase3')
CONFIG_DIR = os.path.join(PROJECT_ROOT, 'configs/phase_3')
MODEL_DIR = os.path.join(PROJECT_ROOT, 'models/phase_3')

os.makedirs(MODEL_DIR, exist_ok=True)

# Mandatory Artifact Paths
P_TRAIN = os.path.join(PHASE3_DIR, 'train_p3_subset.parquet')
P_VAL = os.path.join(PHASE3_DIR, 'val_p3_subset.parquet')
P_CAL = os.path.join(DATA_DIR, 'cal_clean_m2.parquet')
P_SCALER = os.path.join(CONFIG_DIR, 'phase3_feature_scalers.json')
P_WEIGHTER = os.path.join(CONFIG_DIR, 'phase3_tail_weighter.json')

print("Verifying partition and configuration file presence...")
for p in [P_TRAIN, P_VAL, P_CAL, P_SCALER, P_WEIGHTER]:
    assert os.path.exists(p), f"Missing required file: {p}"
    size_mb = os.path.getsize(p) / (1024 * 1024)
    print(f"  [OK] {os.path.basename(p):<35} ({size_mb:.2f} MB)")"""
    cells.append(make_cell("code", c3))

    # Cell 4: Dataset & Normalization
    c4 = """# [Cell 4] Frozen Normalization & PyTorch Dataset Pipeline
# -------------------------------------------------------------
# 1. Load Frozen Scaler and Tail Weighter Parameters
# -------------------------------------------------------------
with open(P_SCALER, 'r') as f:
    scaler_data = json.load(f)
canonical_features = scaler_data['feature_order']
medians_np = np.array([scaler_data['features'][f]['median'] for f in canonical_features], dtype='float32')
scales_np = np.array([scaler_data['features'][f]['scale'] for f in canonical_features], dtype='float32')

with open(P_WEIGHTER, 'r') as f:
    weighter_data = json.load(f)
weighter_centroids = np.array(weighter_data['centroids'], dtype='float32')  # (10, 73)
mu_d = float(weighter_data['statistics']['mu_d'])
sigma_d = float(weighter_data['statistics']['sigma_d'])
q90 = float(weighter_data['statistics']['q90'])
gamma_stiff = float(weighter_data['metadata']['gamma_tail_stiffness'])

CLASS_MAP = {
    'BENIGN': 0,
    'FTP-BRUTE': 1,
    'DOS-SLOWLORIS': 2,
    'DOS-SLOWHTTPTEST': 3,
    'DOS-GOLDENEYE': 4,
    'WEB': 5,
    'BOT': 6
}

class Phase3FlowDataset(Dataset):
    \"\"\"
    PyTorch Dataset for Phase 3 S-BTW-PCO:
    - Applies frozen robust feature scaling [-5.0, 5.0] on canonical 73 features.
    - Evaluates detached benign-tail weight w(x) in [1.0, 5.0] for benign flows.
    - Strictly excludes tree probabilities from input tensor.
    \"\"\"
    def __init__(self, parquet_path, canonical_features, medians, scales, centroids, mu_d, sigma_d, q90, gamma):
        print(f"Loading dataset from {parquet_path}...")
        df = pq.read_table(parquet_path).to_pandas()
        self.n_rows = len(df)
        
        # 1. Feature normalization
        X_raw = df[canonical_features].to_numpy(dtype='float32')
        self.X = np.clip((X_raw - medians) / scales, -5.0, 5.0).astype(np.float32)
        
        # 2. Integer Labels (0 = BENIGN, 1..6 = Attacks)
        self.y = df['norm_label'].map(CLASS_MAP).to_numpy(dtype=np.int64)
        
        # 3. Detached Benign Tail Weights
        is_benign = (self.y == 0)
        # Compute core distances in chunks
        chunk_size = 50000
        d_list = []
        for i in range(0, self.n_rows, chunk_size):
            chunk = self.X[i:i+chunk_size]
            dists = np.linalg.norm(chunk[:, np.newaxis, :] - centroids[np.newaxis, :, :], axis=2).min(axis=1)
            d_list.append(dists)
        core_dists = np.concatenate(d_list)
        
        excess = np.maximum(0.0, (core_dists - mu_d) / sigma_d) * (core_dists > q90)
        self.w = np.where(is_benign, np.clip(1.0 + gamma * excess, 1.0, 5.0), 1.0).astype(np.float32)
        
        print(f"  Loaded {self.n_rows:,} flows. Features: {self.X.shape[1]}. Benign flows: {is_benign.sum():,}.")
        
    def __len__(self):
        return self.n_rows
        
    def __getitem__(self, idx):
        return (
            torch.from_numpy(self.X[idx]),
            torch.tensor(self.y[idx], dtype=torch.long),
            torch.tensor(self.w[idx], dtype=torch.float32)
        )

# Instantiate Training and Validation Datasets
train_dataset = Phase3FlowDataset(P_TRAIN, canonical_features, medians_np, scales_np, weighter_centroids, mu_d, sigma_d, q90, gamma_stiff)
val_dataset = Phase3FlowDataset(P_VAL, canonical_features, medians_np, scales_np, weighter_centroids, mu_d, sigma_d, q90, gamma_stiff)

BATCH_SIZE = 1024
train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True, drop_last=True, num_workers=2, pin_memory=True)
val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False, drop_last=False, num_workers=2, pin_memory=True)
print(f"Train batches per epoch: {len(train_loader):,}")
print(f"Val batches per epoch:   {len(val_loader):,}")"""
    cells.append(make_cell("code", c4))

    # Cell 5: Decoupled Projector Architecture
    c5 = """# [Cell 5] Decoupled Hyperspherical Projector (Solution B: Exactly 6,944 Parameters)
class DecoupledProjector(nn.Module):
    \"\"\"
    Auxiliary projection network g_theta: R^73 -> S^31.
    Trained strictly on robust-scaled flow features.
    Parameter census:
      - Linear 1 (73 -> 64): 73 * 64 + 64 = 4,736
      - LayerNorm 1 (64):    64 * 2 = 128
      - Linear 2 (64 -> 32): 64 * 32 + 32 = 2,080
      Total trainable parameters: exactly 6,944.
    \"\"\"
    def __init__(self, in_features=73, hidden_dim=64, embed_dim=32, dropout=0.10):
        super(DecoupledProjector, self).__init__()
        self.linear1 = nn.Linear(in_features, hidden_dim, bias=True)
        self.act = nn.Mish()
        self.ln = nn.LayerNorm(hidden_dim, eps=1e-5)
        self.dropout = nn.Dropout(p=dropout)
        self.linear2 = nn.Linear(hidden_dim, embed_dim, bias=True)
        
    def forward(self, x):
        z1 = self.act(self.linear1(x))
        z2 = self.dropout(self.ln(z1))
        z3 = self.linear2(z2)
        # Unit Hypersphere Projection ||h||_2 = 1
        h = F.normalize(z3, p=2, dim=-1)
        return h

# Instantiate and verify exact parameter census
model = DecoupledProjector().to(device)

total_params = sum(p.numel() for p in model.parameters())
trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)

print("=" * 60)
print(f"Model Architecture:\n{model}")
print("-" * 60)
print(f"Total Parameters:     {total_params:,}")
print(f"Trainable Parameters: {trainable_params:,}")
print("=" * 60)

assert trainable_params == 6944, f"FATAL: Expected exactly 6,944 trainable parameters, got {trainable_params}!"
print("[PASS] Parameter Census Certified: Exactly 6,944 parameters.")"""
    cells.append(make_cell("code", c5))

    # Cell 6: S-BTW-PCO Loss Formulation
    c6 = """# [Cell 6] S-BTW-PCO Loss Function with Running EMA Centroid & Detached Weights
class SBTWPCOLoss(nn.Module):
    \"\"\"
    Supervised Benign-Tail-Weighted Paired-Consistency Objective:
      L_total = L_pair + beta * L_tail
    \"\"\"
    def __init__(self, beta=0.25, margin=1.50, embed_dim=32, ema_momentum=0.99):
        super(SBTWPCOLoss, self).__init__()
        self.beta = beta
        self.margin = margin
        self.ema_momentum = ema_momentum
        
        # Running EMA Benign Centroid (Initialized on S^31, updated without gradients)
        self.register_buffer('c_ema', F.normalize(torch.randn(embed_dim), p=2, dim=0))
        
    def forward(self, embeddings, labels, weights):
        \"\"\"
        embeddings: (B, 32) on S^31
        labels:     (B,) class integers (0 = Benign, 1..6 = Attacks)
        weights:    (B,) tail weights (gradient detached)
        \"\"\"
        B = embeddings.size(0)
        
        # 1. Pairwise Distances & Masks
        # Euclidean chordal distance matrix: D_ij = ||h_i - h_j||_2
        diff = embeddings.unsqueeze(1) - embeddings.unsqueeze(0)  # (B, B, 32)
        dist_sq = torch.sum(diff ** 2, dim=-1)                   # (B, B)
        dist = torch.sqrt(torch.clamp(dist_sq, min=1e-8))        # (B, B)
        
        # Pair Types
        is_benign = (labels == 0)
        same_class = (labels.unsqueeze(1) == labels.unsqueeze(0)) # (B, B)
        benign_benign = is_benign.unsqueeze(1) & is_benign.unsqueeze(0)
        attack_same = same_class & (~benign_benign)
        diff_class = ~same_class
        
        # Symmetric Pair Weights W_ij = (w_i + w_j) / 2
        w_detached = weights.detach()
        W_pair = 0.5 * (w_detached.unsqueeze(1) + w_detached.unsqueeze(0))
        
        # Component Losses
        loss_benign = W_pair * dist_sq
        loss_attack = 1.0 * dist_sq
        loss_diff = torch.clamp(self.margin - dist, min=0.0) ** 2
        
        # Aggregate Pair Loss
        pair_loss_matrix = torch.where(benign_benign, loss_benign,
                           torch.where(attack_same, loss_attack, loss_diff))
        
        L_pair = torch.sum(pair_loss_matrix) / (B * B)
        
        # 2. Benign Tail Variance Regularizer (L_tail)
        c_target = self.c_ema.detach()  # Stop gradient on EMA target
        if is_benign.sum() > 0:
            h_benign = embeddings[is_benign]
            w_b = w_detached[is_benign]
            
            # Cosine similarity to EMA centroid
            cos_sim = torch.sum(h_benign * c_target.unsqueeze(0), dim=-1)  # in [-1, 1]
            tail_term = (1.0 - cos_sim) ** 2
            L_tail = torch.sum(w_b * tail_term) / is_benign.sum()
        else:
            L_tail = torch.tensor(0.0, device=embeddings.device)
            
        L_total = L_pair + self.beta * L_tail
        
        return L_total, L_pair, L_tail
        
    @torch.no_grad()
    def update_ema_centroid(self, embeddings, labels):
        \"\"\"Updates running EMA centroid using benign batch embeddings.\"\"\"
        is_benign = (labels == 0)
        if is_benign.sum() > 0:
            batch_centroid = torch.mean(embeddings[is_benign], dim=0)
            raw = self.ema_momentum * self.c_ema + (1.0 - self.ema_momentum) * batch_centroid
            self.c_ema = F.normalize(raw, p=2, dim=0)

criterion = SBTWPCOLoss(beta=0.25, margin=1.50, embed_dim=32, ema_momentum=0.99).to(device)
print("S-BTW-PCO loss formulation initialized.")"""
    cells.append(make_cell("code", c6))

    # Cell 7: Gradient & Loss Sanity Check
    c7 = """# [Cell 7] MANDATORY PRE-TRAINING GRADIENT & LOSS SANITY CHECK
# -------------------------------------------------------------
# RESTRICTION: No optimizer.step() is called! This verifies:
#   1. Model forward pass and normalization ||h||_2 == 1.0
#   2. Loss calculation without NaN/Inf
#   3. Gradient backpropagation to all 6,944 parameters
#   4. Gradient zeroing without weight updates
# -------------------------------------------------------------
model.train()
optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)

# Fetch a single mini-batch
dummy_x, dummy_y, dummy_w = next(iter(train_loader))
dummy_x = dummy_x.to(device)
dummy_y = dummy_y.to(device)
dummy_w = dummy_w.to(device)

print(f"Sanity Batch Input Shape:   {dummy_x.shape}")
print(f"Sanity Batch Labels Shape:  {dummy_y.shape}")
print(f"Sanity Batch Weights Shape: {dummy_w.shape}")

# 1. Forward Pass
embeddings = model(dummy_x)
norms = torch.norm(embeddings, p=2, dim=-1)
print(f"Embedding Norm Check: Min={norms.min().item():.5f}, Max={norms.max().item():.5f}")
assert torch.allclose(norms, torch.ones_like(norms), atol=1e-4), "L2 Normalization invariant violated!"

# 2. Loss Computation
loss_total, loss_pair, loss_tail = criterion(embeddings, dummy_y, dummy_w)
print(f"Sanity Forward Loss:")
print(f"  L_total: {loss_total.item():.4f}")
print(f"  L_pair:  {loss_pair.item():.4f}")
print(f"  L_tail:  {loss_tail.item():.4f}")

assert not torch.isnan(loss_total), "NaN detected in total loss!"
assert not torch.isinf(loss_total), "Inf detected in total loss!"

# 3. Backward Pass & Gradient Verification
optimizer.zero_grad()
loss_total.backward()

zero_grad_params = []
nan_grad_params = []
for name, param in model.named_parameters():
    if param.grad is None or torch.all(param.grad == 0):
        zero_grad_params.append(name)
    if param.grad is not None and torch.isnan(param.grad).any():
        nan_grad_params.append(name)
    grad_norm = param.grad.norm().item() if param.grad is not None else 0.0
    print(f"  Param: {name:<20} Shape: {str(list(param.shape)):<15} Grad Norm: {grad_norm:.6f}")

assert len(zero_grad_params) == 0, f"Unconnected parameters with zero grad: {zero_grad_params}"
assert len(nan_grad_params) == 0, f"NaN gradients detected: {nan_grad_params}"

# 4. Zero Gradients WITHOUT Calling optimizer.step()
optimizer.zero_grad()
print("=" * 70)
print("[PASS] GRADIENT AND LOSS SANITY CHECK STRICTLY CERTIFIED.")
print("  All 6,944 parameters receive non-zero, finite gradients.")
print("  Zero weights updated. Training pipeline verified and ready.")
print("=" * 70)"""
    cells.append(make_cell("code", c7))

    # Cell 8: Training & Validation Execution Loop
    c8 = """# [Cell 8] S-BTW-PCO Training Loop with Early Stopping & Validation Monitoring
# -------------------------------------------------------------
# Execute only when explicit training authorization is granted!
# -------------------------------------------------------------
EPOCHS = 25
PATIENCE = 5
MIN_DELTA = 0.0001
BEST_MODEL_PATH = os.path.join(MODEL_DIR, 'projector_theta_best.pt')

optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS, eta_min=1e-6)

history = {
    'train_loss': [], 'train_pair': [], 'train_tail': [],
    'val_loss': [], 'val_pair': [], 'val_tail': [],
    'lr': []
}

best_val_loss = float('inf')
patience_counter = 0

print("=== BEGINNING S-BTW-PCO TRAINING (25 EPOCHS MAX) ===")
start_time = time.time()

for epoch in range(1, EPOCHS + 1):
    # ------------------
    # Training Phase
    # ------------------
    model.train()
    running_loss, running_pair, running_tail = 0.0, 0.0, 0.0
    n_train_batches = 0
    
    for batch_x, batch_y, batch_w in train_loader:
        batch_x = batch_x.to(device, non_blocking=True)
        batch_y = batch_y.to(device, non_blocking=True)
        batch_w = batch_w.to(device, non_blocking=True)
        
        optimizer.zero_grad()
        embeddings = model(batch_x)
        loss, l_pair, l_tail = criterion(embeddings, batch_y, batch_w)
        loss.backward()
        
        # Gradient clipping for numerical stability
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        optimizer.step()
        
        # Update running EMA centroid under torch.no_grad()
        criterion.update_ema_centroid(embeddings, batch_y)
        
        running_loss += loss.item()
        running_pair += l_pair.item()
        running_tail += l_tail.item()
        n_train_batches += 1
        
    train_loss = running_loss / n_train_batches
    train_pair = running_pair / n_train_batches
    train_tail = running_tail / n_train_batches
    
    # ------------------
    # Validation Phase
    # ------------------
    model.eval()
    val_loss, val_pair, val_tail = 0.0, 0.0, 0.0
    n_val_batches = 0
    
    with torch.no_grad():
        for batch_x, batch_y, batch_w in val_loader:
            batch_x = batch_x.to(device, non_blocking=True)
            batch_y = batch_y.to(device, non_blocking=True)
            batch_w = batch_w.to(device, non_blocking=True)
            
            embeddings = model(batch_x)
            v_loss, v_pair, v_tail = criterion(embeddings, batch_y, batch_w)
            
            val_loss += v_loss.item()
            val_pair += v_pair.item()
            val_tail += v_tail.item()
            n_val_batches += 1
            
    val_loss = val_loss / n_val_batches
    val_pair = val_pair / n_val_batches
    val_tail = val_tail / n_val_batches
    
    current_lr = scheduler.get_last_lr()[0]
    scheduler.step()
    
    # Record history
    history['train_loss'].append(train_loss)
    history['train_pair'].append(train_pair)
    history['train_tail'].append(train_tail)
    history['val_loss'].append(val_loss)
    history['val_pair'].append(val_pair)
    history['val_tail'].append(val_tail)
    history['lr'].append(current_lr)
    
    print(f"Epoch [{epoch:02d}/{EPOCHS:02d}] LR: {current_lr:.6f} | "
          f"Train Loss: {train_loss:.4f} (Pair: {train_pair:.4f}, Tail: {train_tail:.4f}) | "
          f"Val Loss: {val_loss:.4f} (Pair: {val_pair:.4f}, Tail: {val_tail:.4f})")
    
    # Early Stopping Check
    if val_loss < (best_val_loss - MIN_DELTA):
        best_val_loss = val_loss
        patience_counter = 0
        torch.save(model.state_dict(), BEST_MODEL_PATH)
        print(f"  --> Saved new best checkpoint to {BEST_MODEL_PATH} (Val Loss: {best_val_loss:.4f})")
    else:
        patience_counter += 1
        print(f"  --> No improvement. Early stopping patience: {patience_counter}/{PATIENCE}")
        if patience_counter >= PATIENCE:
            print(f"=== Early stopping triggered at epoch {epoch} ===")
            break

total_train_time = time.time() - start_time
print(f"Training completed in {total_train_time/60:.2f} minutes.")
print(f"Best Validation Loss: {best_val_loss:.4f}")"""
    cells.append(make_cell("code", c8))

    # Cell 9: Post-Training Global Reference Centroid Computation
    c9 = """# [Cell 9] Post-Training Global Benign Reference Centroid Computation
# -------------------------------------------------------------
# Evaluated strictly AFTER projection network weights theta* are frozen.
# Reference centroid c_train is computed strictly on Phase 3 training benign flows (400,000 flows).
# -------------------------------------------------------------
print("Loading best projector checkpoint...")
model.load_state_dict(torch.load(BEST_MODEL_PATH))
model.eval()

# Compute mean representation across all 400,000 benign training flows
print("Computing global benign reference centroid c_train...")
benign_embeddings = []

with torch.no_grad():
    for batch_x, batch_y, _ in DataLoader(train_dataset, batch_size=2048, shuffle=False):
        is_benign = (batch_y == 0)
        if is_benign.sum() > 0:
            h = model(batch_x[is_benign].to(device))
            benign_embeddings.append(h.cpu())
            
all_benign_h = torch.cat(benign_embeddings, dim=0)  # (400000, 32)
c_train_raw = torch.mean(all_benign_h, dim=0)       # (32,)
c_train = F.normalize(c_train_raw, p=2, dim=0)      # Unit norm on S^31

print(f"Benign training flows aggregated: {all_benign_h.shape[0]:,}")
print(f"Reference centroid c_train norm:  {torch.norm(c_train, p=2).item():.5f}")

# Serialize reference centroid
C_TRAIN_PATH = os.path.join(MODEL_DIR, 'phase3_reference_centroid.pt')
torch.save(c_train, C_TRAIN_PATH)
print(f"Saved frozen reference centroid to {C_TRAIN_PATH}")"""
    cells.append(make_cell("code", c9))

    # Cell 10: Frozen Conformal Calibration
    c10 = """# [Cell 10] Frozen Conformal Threshold Calibration on cal_clean_m2
# -------------------------------------------------------------
# Calibration Partition: Official UNB CIC-IDS2017 Clean Calibration Windows
# Total flows: 204,453 pure benign flows (14 operational windows, 0 attacks)
# Nominal Significance Level: alpha = 0.001 (FAR target <= 0.10%)
# Conformal Order Statistic Index: k* = ceil(204454 * 0.999) = 204250 (0-based index: 204249)
# Strict Rejection Rule: s(x) > tau*
# -------------------------------------------------------------
print(f"Reading pure benign calibration partition from {P_CAL}...")
df_cal = pq.read_table(P_CAL).to_pandas()
n_cal = len(df_cal)
print(f"Calibration flows loaded: {n_cal:,} flows.")
assert n_cal == 204453, f"Expected 204,453 calibration flows, got {n_cal}!"

# Transform calibration features using frozen scaler
X_cal_raw = df_cal[canonical_features].to_numpy(dtype='float32')
X_cal_scaled = np.clip((X_cal_raw - medians_np) / scales_np, -5.0, 5.0)

# Compute non-conformity scores: s(x) = 1.0 - <h_theta*(x), c_train>
cal_scores = []
c_train_dev = c_train.to(device)

with torch.no_grad():
    for i in range(0, n_cal, 2048):
        batch = torch.from_numpy(X_cal_scaled[i:i+2048]).to(device)
        h = model(batch)
        # Cosine similarity to c_train
        cos_sim = torch.sum(h * c_train_dev.unsqueeze(0), dim=-1)
        s = 1.0 - cos_sim
        cal_scores.append(s.cpu().numpy())
        
scores_arr = np.concatenate(cal_scores)
print(f"Non-conformity scores computed: {len(scores_arr):,}")
print(f"  Min score:  {scores_arr.min():.6f}")
print(f"  Mean score: {scores_arr.mean():.6f}")
print(f"  Max score:  {scores_arr.max():.6f}")

# Sort scores ascending
sorted_scores = np.sort(scores_arr)

ALPHA = 0.001
k_star_1based = math.ceil((n_cal + 1) * (1.0 - ALPHA)) # 204250
k_star_0based = k_star_1based - 1                       # 204249

tau_star = float(sorted_scores[k_star_0based])
print("=" * 70)
print(f"CONFORMAL CALIBRATION VERDICT:")
print(f"  Total Calibration Points (N):          {n_cal:,}")
print(f"  Nominal Significance (alpha):          {ALPHA}")
print(f"  Order Statistic Rank (k*):             {k_star_1based} (0-based: {k_star_0based})")
print(f"  Calibrated Decision Threshold (tau*):  {tau_star:.6f}")
print("=" * 70)

# Empirical Calibration Set False Alarm Rate
# Under strict inequality s(x) > tau*, at most N - k* = 204,453 - 204,250 = 203 flows can exceed threshold.
cal_alarms = (scores_arr > tau_star).sum()
cal_far = (cal_alarms / n_cal) * 100.0
print(f"Empirical FAR on cal_clean_m2: {cal_alarms} / {n_cal:,} ({cal_far:.4f}%) [Theoretical bound: <= 203 flows / 0.10%]")
assert cal_alarms <= (n_cal - k_star_1based), f"Empirical rejections ({cal_alarms}) exceed theoretical maximum of 203 flows!"

# Save Calibration Manifest
CAL_MANIFEST_PATH = os.path.join(MODEL_DIR, 'phase3_conformal_threshold.json')
cal_manifest = {
    'creation_timestamp': time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    'calibration_dataset': 'cal_clean_m2.parquet',
    'calibration_flows': n_cal,
    'alpha': ALPHA,
    'k_star_1based': k_star_1based,
    'k_star_0based': k_star_0based,
    'tau_star': tau_star,
    'empirical_cal_far_pct': cal_far,
    'rejection_rule': 's(x) > tau_star'
}
with open(CAL_MANIFEST_PATH, 'w') as f:
    json.dump(cal_manifest, f, indent=2)
print(f"Saved calibration manifest to {CAL_MANIFEST_PATH}")"""
    cells.append(make_cell("code", c10))

    # Cell 11: Evaluation Firewall Warning
    c11 = """# [Cell 11] Independent Evaluation Firewall Warning
# -------------------------------------------------------------
# GOVERNANCE NOTICE:
# At this point:
#   1. Projector weights theta* are permanently frozen.
#   2. Reference centroid c_train is permanently frozen.
#   3. Conformal threshold tau* is permanently frozen.
#
# Only NOW may the evaluation firewalls be opened to run the downstream
# inference-only evaluation on:
#   - test_2018_afternoon.parquet (Closed-set 7-class Macro-F1 & Benign FAR)
#   - test_benign_2017.parquet (Production continuous benign FAR & window breach V_test)
#   - stress_feb20_loic_http.parquet (Zero-day volumetric HTTP flood catch rate)
#   - stress_feb21_hoic_udp.parquet (Zero-day multi-threaded flood catch rate)
#   - holdout_hulk_openworld.parquet (Quarantined saturation variant catch rate)
# -------------------------------------------------------------
print("Phase 3 S-BTW-PCO Projector Training & Conformal Calibration pipeline complete.")"""
    cells.append(make_cell("markdown", c11))

    notebook = {
        "cells": cells,
        "metadata": {
            "colab": {
                "name": "Phase3_Projector_Training_COLAB.ipynb",
                "provenance": []
            },
            "kernelspec": {
                "display_name": "Python 3",
                "name": "python3"
            },
            "language_info": {
                "name": "python"
            },
            "accelerator": "GPU"
        },
        "nbformat": 4,
        "nbformat_minor": 0
    }

    os.makedirs(os.path.dirname(OUT_NOTEBOOK), exist_ok=True)
    with open(OUT_NOTEBOOK, "w", encoding="utf-8") as f:
        json.dump(notebook, f, indent=2)
    print(f"Successfully generated {OUT_NOTEBOOK} ({len(cells)} cells).")


if __name__ == "__main__":
    build_notebook()

