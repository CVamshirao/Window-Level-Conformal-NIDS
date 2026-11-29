import os
import re
import numpy as np
import pandas as pd

models = {
    'PhaseB_2026': 'deliverables/phase_B/models/lightgbm_c1_seed_2026/model.txt',
    'PhaseB_2027': 'deliverables/phase_B/models/lightgbm_c1_seed_2027/model.txt',
    'PhaseB_2028': 'deliverables/phase_B/models/lightgbm_c1_seed_2028/model.txt',
}

def parse_lgbm_model(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Feature names
    m_feat = re.search(r'feature_names=(.*)', content)
    feat_names = m_feat.group(1).strip().split(' ') if m_feat else []
    
    # Tree count
    trees = content.split('Tree=')
    header = trees[0]
    tree_blocks = trees[1:]
    
    tree_stats = []
    feature_split_counts = {fn: 0 for fn in feat_names}
    feature_split_gains = {fn: 0.0 for fn in feat_names}
    
    for i, tb in enumerate(tree_blocks):
        lines = tb.strip().split('\n')
        t_id = i
        class_id = t_id % 7
        iteration = t_id // 7
        
        num_leaves = 0
        splits = []
        gains = []
        
        for l in lines:
            if l.startswith('num_leaves='):
                num_leaves = int(l.split('=')[1])
            elif l.startswith('split_feature='):
                splits = [int(x) for x in l.split('=')[1].strip().split(' ') if x]
            elif l.startswith('split_gain='):
                gains = [float(x) for x in l.split('=')[1].strip().split(' ') if x]
        
        # update feature counts
        for sf, sg in zip(splits, gains):
            if 0 <= sf < len(feat_names):
                fn = feat_names[sf]
                feature_split_counts[fn] += 1
                feature_split_gains[fn] += sg
                
        tree_stats.append({
            'tree_index': t_id,
            'iteration': iteration,
            'class_id': class_id,
            'num_leaves': num_leaves,
            'num_splits': len(splits)
        })
        
    return feat_names, pd.DataFrame(tree_stats), feature_split_counts, feature_split_gains

for name, p in models.items():
    feat_names, df_trees, f_counts, f_gains = parse_lgbm_model(p)
    print(f"=== {name} ({p}) ===")
    print(f"Total trees: {len(df_trees)}, Total iterations: {len(df_trees)//7}")
    print("Leaves per class mean:")
    print(df_trees.groupby('class_id')['num_leaves'].agg(['count', 'mean', 'min', 'max']))
    
    # Top 5 features by split count
    top_split = sorted(f_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    print("Top 5 features by split count:", top_split)

