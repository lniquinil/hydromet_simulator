"""precompute.py - Results computed offline by scripts/precompute_presets.py."""

import hashlib
import json
import os

import pandas as pd

from engine import ENGINE_VERSION

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'precomputed')


def chave(tipo, params, quimica, alvo, database, perda_max_pct) -> str:
    """Hash of every input plus the engine version, so stale files never match."""
    corpo = json.dumps([
        ENGINE_VERSION, tipo, alvo, database, round(float(perda_max_pct), 6),
        {k: round(float(v), 6) for k, v in params.items()},
        {k: round(float(v), 6) for k, v in quimica.items()},
    ], sort_keys=True)
    return hashlib.sha256(corpo.encode()).hexdigest()[:20]


def ler(k):
    """Return (metadata dict, DataFrame), or None when not precomputed."""
    pq, js = (os.path.join(PASTA, k + ext) for ext in ('.parquet', '.json'))
    if not (os.path.exists(pq) and os.path.exists(js)):
        return None
    with open(js, encoding='utf-8') as f:
        return json.load(f), pd.read_parquet(pq)


def gravar(k, meta, df):
    """Save one result."""
    os.makedirs(PASTA, exist_ok=True)
    df.to_parquet(os.path.join(PASTA, k + '.parquet'), index=False)
    with open(os.path.join(PASTA, k + '.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False)
