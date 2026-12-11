"""PEFT/LoRA fine-tuning path for domain-specific reconciliation LLMs.

This module documents the optional fine-tune workflow. Install with:

    pip install -e ".[lora]"

Then prepare a JSONL dataset of (context, resolution) pairs from
`reconciliation_runs.agent_trace` exports and run:

    python -m reconciliation_agent.lora --dataset ./data/traces.jsonl
"""

from __future__ import annotations

import argparse
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LoRA fine-tune helper for reconciliation agent")
    parser.add_argument("--dataset", type=Path, required=True, help="JSONL training file")
    parser.add_argument("--base-model", default="meta-llama/Llama-3.2-1B-Instruct")
    parser.add_argument("--output", type=Path, default=Path("./checkpoints/reconciliation-lora"))
    parser.add_argument("--epochs", type=int, default=3)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if not args.dataset.exists():
        raise SystemExit(f"Dataset not found: {args.dataset}")

    try:
        import peft  # noqa: F401
        import torch  # noqa: F401
        from transformers import AutoModelForCausalLM, AutoTokenizer  # noqa: F401
    except ImportError as exc:
        raise SystemExit(
            'LoRA dependencies missing. Install with: pip install -e ".[lora]"'
        ) from exc

    print(f"LoRA training scaffold ready.")
    print(f"  base model: {args.base_model}")
    print(f"  dataset:    {args.dataset}")
    print(f"  output:     {args.output}")
    print(f"  epochs:     {args.epochs}")
    print("Plug in your training loop or export traces from reconciliation_runs.")


if __name__ == "__main__":
    main()
