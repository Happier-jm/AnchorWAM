"""T5 text-embedding cache for evaluation instructions, read by `EVALUATION.text_cache_dir` of the LIBERO evaluation
so that the evaluation workers run without the text encoder.

Usage: python scripts/precompute_prompts.py --prompts <instructions.txt> --out <cache dir>
       (one instruction per line; single GPU; run from the repository root with PYTHONPATH=src:.)
"""
import argparse
import hashlib
import os
import re
import uuid
from pathlib import Path

import torch

from fastwam.models.wan22.helpers.loader import _load_registered_model, _resolve_configs
from fastwam.models.wan22.wan_video_text_encoder import HuggingfaceTokenizer

DEFAULT_PROMPT = "A video recorded from a robot's point of view executing the following instruction: {task}"
MODEL_ID = "Wan-AI/Wan2.2-TI2V-5B"
TOKENIZER_MODEL_ID = "Wan-AI/Wan2.1-T2V-1.3B"
CONTEXT_LEN = 128


def _enc_id(model_id):
    return re.sub(r"[^a-z0-9]+", "", str(model_id).split("/")[-1].lower()) or "textenc"


def _atomic_save(payload, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.parent / f".{path.name}.tmp.{uuid.uuid4().hex}"
    torch.save(payload, str(tmp))
    os.replace(tmp, path)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--prompts", required=True, help="text file, one instruction per line")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    tasks = {l.strip() for l in open(a.prompts) if l.strip()}
    prompts = sorted({DEFAULT_PROMPT.format(task=t) for t in tasks})
    enc_id = _enc_id(MODEL_ID)
    path = lambda pr: out / f"{hashlib.sha256(pr.encode()).hexdigest()}.t5_len{CONTEXT_LEN}.{enc_id}.pt"
    todo = [pr for pr in prompts if not path(pr).exists()]
    print(f"{len(prompts)} prompts, {len(todo)} to encode -> {out}")
    if not todo:
        return
    _, text_cfg, _, tok_cfg = _resolve_configs(model_id=MODEL_ID, tokenizer_model_id=TOKENIZER_MODEL_ID,
                                               redirect_common_files=True)
    text_cfg.download_if_necessary()
    tok_cfg.download_if_necessary()
    enc = _load_registered_model(text_cfg.path, "wan_video_text_encoder", torch_dtype=torch.bfloat16, device="cuda").eval()
    tok = HuggingfaceTokenizer(name=tok_cfg.path, seq_len=CONTEXT_LEN, clean="whitespace")
    with torch.no_grad():
        for i in range(0, len(todo), 32):
            batch = todo[i:i + 32]
            ids, mask = tok(batch, return_mask=True, add_special_tokens=True)
            ctx = enc(ids.cuda(), mask.cuda().bool())
            for j, pr in enumerate(batch):
                _atomic_save({"context": ctx[j].to("cpu", torch.bfloat16).contiguous(), "mask": mask[j].bool().contiguous()},
                             path(pr))


if __name__ == "__main__":
    main()
