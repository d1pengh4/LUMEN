"""Matched-protocol enrichment gate; higher CNNaffinity ranks first."""
def control_gate(rows, threshold=.70):
    import numpy as np
    if len(rows) != 60 or any(row['label'] not in (0, 1) for row in rows):
        raise ValueError('Expected exactly 60 binary-labeled controls')
    active = np.array([row['cnnaffinity'] for row in rows if row['label'] == 1], dtype=float)
    decoy = np.array([row['cnnaffinity'] for row in rows if row['label'] == 0], dtype=float)
    if len(active) != 20 or len(decoy) != 40 or not np.isfinite(np.r_[active, decoy]).all():
        raise ValueError('Incomplete or nonfinite control classes')
    differences = active[:, None] - decoy[None, :]
    auc = float(((differences > 0) + .5 * (differences == 0)).mean())
    return {'control_auc': auc, 'control_auc_threshold': threshold, 'control_gate_passed': auc >= threshold}
