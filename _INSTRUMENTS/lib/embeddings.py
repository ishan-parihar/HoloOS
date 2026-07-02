#!/usr/bin/env python3
"""
EmbeddingGemma-300M ONNX (Q4) wrapper for semantic search.

Provides text → 768-dim normalized vector embeddings.
"""

import numpy as np

_session = None
_tokenizer = None
_model_loaded = False
_DIM = 768
_MODEL_REPO = "onnx-community/embeddinggemma-300m-ONNX"
_ONNX_FILE = "onnx/model_q4.onnx"
_TOKENIZER_FILES = [
    "tokenizer.json",
    "tokenizer.model",
    "tokenizer_config.json",
    "config.json",
    "generation_config.json",
]


def _load():
    global _session, _tokenizer, _model_loaded
    if _model_loaded:
        return

    from pathlib import Path
    import os
    import shutil
    import onnxruntime as ort
    from transformers import AutoTokenizer

    instruments_dir = Path(__file__).resolve().parent.parent
    cache_dir = instruments_dir / ".onnx-cache"
    cache_dir.mkdir(exist_ok=True)

    onnx_path = cache_dir / "model_q4.onnx"
    data_path = cache_dir / "model_q4.onnx_data"
    
    if not onnx_path.exists() or not data_path.exists():
        print(f"Downloading EmbeddingGemma Q4 ONNX (~200MB)...")
        from huggingface_hub import hf_hub_download
        for fname in (_ONNX_FILE, _ONNX_FILE + "_data"):
            hf_hub_download(
                repo_id=_MODEL_REPO,
                filename=fname,
                local_dir=str(cache_dir),
                local_dir_use_symlinks=False,
            )
        src_dir = cache_dir / "onnx"
        if src_dir.exists():
            for src_file in src_dir.glob("*"):
                dst = cache_dir / src_file.name
                shutil.move(str(src_file), str(dst))
            shutil.rmtree(str(src_dir), ignore_errors=True)

    tokenizer_dir = cache_dir / "tokenizer"
    tokenizer_dir.mkdir(exist_ok=True)
    for fname in _TOKENIZER_FILES:
        dst = tokenizer_dir / fname
        if not dst.exists():
            from huggingface_hub import hf_hub_download
            hf_hub_download(
                repo_id=_MODEL_REPO,
                filename=fname,
                local_dir=str(tokenizer_dir),
                local_dir_use_symlinks=False,
            )

    print("Loading EmbeddingGemma ONNX model...")
    opts = ort.SessionOptions()
    opts.inter_op_num_threads = 1
    opts.intra_op_num_threads = os.cpu_count() or 1
    opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    _session = ort.InferenceSession(str(onnx_path), opts, providers=["CPUExecutionProvider"])
    _tokenizer = AutoTokenizer.from_pretrained(str(tokenizer_dir), trust_remote_code=True)
    _model_loaded = True
    print("Ready.")


def _mean_pool(last_hidden_state: np.ndarray, attention_mask: np.ndarray) -> np.ndarray:
    mask = attention_mask[:, :, None].astype(np.float32)
    summed = np.sum(last_hidden_state * mask, axis=1)
    counts = np.maximum(mask.sum(axis=1), 1e-9)
    return summed / counts


def _normalize(vec: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(vec)
    if norm < 1e-9:
        return vec
    return vec / norm


def embed_query(text: str) -> np.ndarray:
    """Returns normalized 768-dim float32 vector for input text."""
    _load()
    enc = _tokenizer(
        text, max_length=512, padding="longest",
        truncation=True, return_tensors="np",
    )
    outputs = _session.run(None, {
        "input_ids": enc["input_ids"].astype(np.int64),
        "attention_mask": enc["attention_mask"].astype(np.int64),
    })
    pooled = _mean_pool(outputs[0], enc["attention_mask"])
    return _normalize(pooled[0]).astype(np.float32)


def embed_batch(texts: list[str]) -> list[np.ndarray]:
    """Returns list of normalized 768-dim float32 vectors."""
    _load()
    enc = _tokenizer(
        texts, max_length=512, padding="longest",
        truncation=True, return_tensors="np",
    )
    outputs = _session.run(None, {
        "input_ids": enc["input_ids"].astype(np.int64),
        "attention_mask": enc["attention_mask"].astype(np.int64),
    })
    pooled = _mean_pool(outputs[0], enc["attention_mask"])
    return [_normalize(v).astype(np.float32) for v in pooled]


def dimensions() -> int:
    return _DIM
