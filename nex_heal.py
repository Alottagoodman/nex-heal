"""
Production Orchestrator Shell & CLI for SMT-Verified Self-Healing Payloads.
Pure Orchestrator: strictly under 150 LOC. Supports pipes, files, and inline JSON.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional

_PROJECT_ROOT = str(Path(__file__).resolve().parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from middleware.tool_interceptor import heal_tool
from self_healing_pipeline_components.agnostic_alias_engine import AgnosticAliasEngine
from self_healing_pipeline_components.persistent_alias_cache import PersistentAliasCache
from self_healing_pipeline_components.tolerant_entity_proxy import (
    NEX_HEAL_RS_AVAILABLE,
    TolerantEntityProxy,
    heal_entity,
)

__version__ = "0.2.0"
__all__ = [
    "AgnosticAliasEngine",
    "NEX_HEAL_RS_AVAILABLE",
    "PersistentAliasCache",
    "TolerantEntityProxy",
    "heal_args",
    "heal_entity",
    "heal_tool",
    "main",
]


def heal_args(
    raw_args: Any,
    scope: str = "default_tool",
    cache_path: Optional[Path] = None,
    model: Optional[str] = None,
) -> TolerantEntityProxy:
    if isinstance(raw_args, str):
        try:
            payload = json.loads(raw_args)
        except Exception:
            payload = {"raw_payload": raw_args}
    else:
        payload = dict(raw_args)
    return heal_entity(raw_payload=payload, scope=scope, cache_path=cache_path, model=model)


def _load_input_payload(args: argparse.Namespace) -> Dict[str, Any]:
    if args.payload:
        return json.loads(args.payload)
    if args.file:
        with open(args.file, "r", encoding="utf-8") as handle:
            return json.load(handle)
    if not sys.stdin.isatty():
        stdin_content = sys.stdin.read().strip()
        if stdin_content:
            return json.loads(stdin_content)
    raise ValueError("No input payload provided via --payload, --file, or piped stdin.")


def main() -> int:
    parser = argparse.ArgumentParser(description="nex_heal: Production SMT-Verified Self-Healing Telemetry & Schema Engine.")
    parser.add_argument("-k", "--key", type=str, required=True, help="Target dictionary key to query/heal.")
    parser.add_argument("-p", "--payload", type=str, default=None, help="Raw inline JSON string payload.")
    parser.add_argument("-f", "--file", type=Path, default=None, help="Path to input JSON payload file.")
    parser.add_argument("-s", "--scope", type=str, default="default_runtime", help="Domain execution scope.")
    parser.add_argument("-c", "--cache-dir", type=Path, default=Path("/tmp/nex_heal_cache"), help="Cache root dir.")
    parser.add_argument("-m", "--model", type=str, default=None, help="Target OpenAI model override (default: gpt-6-luna).")
    parser.add_argument("--json-out", action="store_true", help="Emit output wrapped in structured JSON format.")
    try:
        args = parser.parse_args()
        payload = _load_input_payload(args)
    except Exception as err:
        sys.stderr.write(f"[INPUT CONFIG FAULT]: {err}\n")
        return 2
    try:
        cache_file = args.cache_dir / "smt_verified_aliases.json"
        proxy = heal_entity(raw_payload=payload, scope=args.scope, cache_path=cache_file, model=args.model)
        resolved_value = proxy[args.key]
        if args.json_out:
            print(json.dumps({"status": "SUCCESS", "key": args.key, "value": resolved_value}, indent=2))
        else:
            print(resolved_value)
        return 0
    except KeyError as err:
        sys.stderr.write(f"[SMT REFUTATION]: {err}\n")
        return 1
    except Exception as err:
        sys.stderr.write(f"[CRITICAL RUNTIME FAULT]: {err}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())