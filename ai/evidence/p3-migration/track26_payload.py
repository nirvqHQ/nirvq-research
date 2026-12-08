"""Synthetic AI checkpoint payload for Track 26 (shared by both parts).

Deterministic, fully synthetic: a checkpoint *manifest* document whose
tensor entries carry only shapes/dtypes and SHA-256 digests derived from
the tensor names. No real model weights, no real training data, no real
keys or entropy are used anywhere.
"""
import hashlib
import json

TENSORS = [
    ("model.embed_tokens.weight", [32000, 512]),
    ("model.layers.0.self_attn.q_proj.weight", [512, 512]),
    ("model.layers.0.self_attn.k_proj.weight", [512, 512]),
    ("model.layers.0.mlp.gate_proj.weight", [1376, 512]),
    ("model.layers.1.self_attn.q_proj.weight", [512, 512]),
    ("model.layers.1.mlp.down_proj.weight", [512, 1376]),
    ("model.norm.weight", [512]),
    ("lm_head.weight", [32000, 512]),
]


def _fake_digest(name: str) -> str:
    return hashlib.sha256(("track26-synthetic-tensor:" + name).encode()).hexdigest()


def build_checkpoint_payload() -> bytes:
    doc = {
        "document_type": "SYNTHETIC AI MODEL CHECKPOINT MANIFEST — TRACK 26",
        "synthetic": True,
        "warning": ("Fully synthetic checkpoint payload for the NIRVQ-AI "
                    "paper proof tracks. Tensor entries are metadata plus "
                    "name-derived digests only — no real weights, no real "
                    "training data, no real keys."),
        "model": {
            "name": "synthetic-transformer-track26",
            "architecture": "decoder-only transformer (synthetic config)",
            "num_layers": 2,
            "hidden_size": 512,
            "vocab_size": 32000,
            "dtype": "float32",
        },
        "training": {
            "global_step": 42000,
            "epoch": 3,
            "optimizer": "AdamW (synthetic state digests only)",
            "learning_rate": 0.0002,
            "loss_last_window": 1.8731,
        },
        "tensors": [
            {"name": name, "shape": shape, "dtype": "float32",
             "sha256": _fake_digest(name)}
            for name, shape in TENSORS
        ],
        "optimizer_state_sha256": _fake_digest("optimizer-state"),
        "rng_state_sha256": _fake_digest("rng-state"),
        "purpose": ("NIRVQ-AI paper, Track 26: migration (P-AI-3) and "
                    "failure proofs (P-AI-4) over a sealed AI checkpoint "
                    "payload."),
    }
    return json.dumps(doc, indent=2, sort_keys=True).encode("utf-8")
