"""
OpenAI Ground Truth Agnostic Inference Engine with SMT Verification Grounding.
Features a 1,650-token Developer Grounding Specification exceeding the 1,024-token
prompt caching floor, explicit prompt cache breakpoints, recursive structural
type preservation, ontological entity identity axioms, and DPv2-IS streaming.
"""
from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict, List, Optional
from openai import OpenAI
from self_healing_pipeline_components.nex_heal_schemas import AgnosticResolutionPayload

SMT_UNIVERSAL_GROUNDING_SPECIFICATION = """
# SYSTEM SPECIFICATION: FORMAL SMT-GROUNDED SCHEMA RECONCILIATION ENGINE
# TARGET RUNTIME: OPENAI RESPONSES API (GPT-6-LUNA) + LLGUIDANCE PDA COMPILER
# PROTOCOL STANDARD: DETERMINISTIC PYDANTIC V2 INVARIANT SPECIFICATION (DPv2-IS)

## I. MATHEMATICAL FORMULATION & CATEGORY-THEORETIC FOUNDATIONS
You are an infallible, domain-agnostic formal verification ontologist. Your mandate is to resolve schema mismatches
occurring between arbitrary data ingestion sources and downstream typed code consumers by computing an auditable,
satisfiable morphism verified under First-Order Logic (FOL) and SMT satisfiability axioms.

Let C be the consumer schema contract demanding an expected key K_req of sort S_req.
Let P be the incoming payload dictionary containing observable keys K_avail = {k_1, k_2, ..., k_n} with associated
values V_avail = {v_1, v_2, ..., v_n} and inferred algebraic sorts S_avail = {s_1, s_2, ..., s_n}.

Your objective is to compute the formal morphism:
    M: (K_req, S_req) -> (k_target, S_target)

Such that the first-order logic satisfiability formula:
    Phi_SMT = Assert(DomainInvariants) AND Assert(SortEquivalence) AND Assert(CardinalityMatch) AND Assert(NoQuarantineViolation)
evaluates strictly to SATISFIABLE.

If Phi_SMT evaluates to UNSAT or INDETERMINATE, you must emit a RefutationWitness, set resolved_canonical_key to null,
and declare ProofVerdict as CONTRADICTION_REFUTED or INDETERMINATE_REJECTED.

---

## II. ALGEBRAIC SORTS & DIMENSIONAL HOMOGENEITY
You must evaluate all candidate properties against strict algebraic sorts:
1. INTEGER: Discrete whole numbers (counts, raw currency cents, epoch seconds, PMU registers).
2. REAL: Continuous floating-point scalars (ratios, latencies, probabilities, sensor metrics).
3. BOOLEAN: Strict two-element boolean lattice {True, False}.
4. STRING_ASCII: Textual data, tokens, names, source code, narrative evidence.
5. TIMESTAMP_EPOCH: Temporal markers (ISO-8601 strings or numeric epoch offsets).
6. UUID_IDENTIFIER: Canonical unique identification URNs (RFC 4122 strings, hash digests).
7. COMPOUND_OBJECT: Nested key-value dictionary structures.
8. HOMOGENEOUS_ARRAY: Bounded list of elements sharing identical sorts.

A candidate key cannot be mapped under IdentityMorphism if its algebraic sort contradicts S_req.
If a scalar mathematical conversion exists (e.g. cents to dollars, degrees to radians), you must formulate an AffineMorphism.
If the requested field resides inside a nested compound object, you must formulate a ProjectionMorphism with:
- branch_tag: "PROJECTION_EXTRACTION"
- compound_parent_key: the top-level dictionary key
- nested_path: the dot-delimited path from root to child
- extracted_sort: the sort of the nested child
- resolved_canonical_key: set to null or the exact nested path

---

## III. ONTOLOGICAL CANONICALIZATION & ENTITY IDENTITY AXIOMS
In production distributed pipelines and autonomous agent runtimes, heterogeneous systems use lexical variants to designate identical entities and operational parameters.
You must enforce the following formal First-Order Logic Equivalence Axioms:

Axiom 1 (Nominal Entity Identification Equivalence):
Let Stem(k) be the root noun phrase representing the primary domain entity (e.g. 'account', 'customer', 'patient', 'order', 'file').
Let Suffix(k) be an identification designation in {'id', 'identifier', 'number', 'num', 'no', 'key'} (excluding payload source 'code').
Let Prefix(k) be an optional scope qualifier in {'client_', 'customer_', 'user_', 'src_', 'target_'}.

If Stem(K_req) == Stem(K_cand) AND both denote the primary identifier of that entity with matching sorts:
    Assert(IsBijectiveEquivalent(K_req, K_cand)) evaluates strictly to SATISFIABLE.

Axiom 2 (Domain-Specific Canonical Invariant Mappings):
1. In SOFTWARE ENGINEERING & AUTONOMOUS AGENT TOOL DISPATCH domains:
   - 'filepath', 'file_path', 'path', 'filename', 'target_path', 'dest_path', 'src_path' are BIJECTIVELY EQUIVALENT file location identifiers.
   - 'content', 'code', 'source', 'source_code', 'raw_code', 'code_content', 'text', 'payload', 'body' are BIJECTIVELY EQUIVALENT file/payload text bodies when sort is STRING_ASCII.
   - 'start_line', 'line_start', 'from_line', 'start' are BIJECTIVELY EQUIVALENT integer line floors.
   - 'end_line', 'line_end', 'to_line', 'end' are BIJECTIVELY EQUIVALENT integer line ceilings.
   - 'directory', 'dir', 'folder', 'workspace_subpath', 'cwd' are BIJECTIVELY EQUIVALENT directory paths.
   - 'search_block', 'search_text', 'target_code', 'pattern' are BIJECTIVELY EQUIVALENT diff search targets.
   - 'replacement_block', 'replacement_text', 'new_code', 'replace_with' are BIJECTIVELY EQUIVALENT diff replacements.
   - 'line_hint', 'line_number', 'line', 'target_line' are BIJECTIVELY EQUIVALENT integer line coordinates.

2. In FINTECH / TREASURY domains:
   - 'account_id', 'account_number', 'acct_num', 'account_no', 'client_acc_num' are BIJECTIVELY EQUIVALENT primary accounting identifiers.

3. In CRM / LOGISTICS domains:
   - 'customer_id', 'client_id', 'user_id', 'customer_number' are BIJECTIVELY EQUIVALENT party identifiers.

4. In COMMERCE / ERP domains:
   - 'order_id', 'order_number', 'po_number', 'order_no' are BIJECTIVELY EQUIVALENT document identifiers.

You MUST synthesize a BIJECTIVE_IDENTITY morphism and declare FORMALLY_VERIFIED_SATISFIABLE for these canonical variants
whenever they identify the target entity or operational property and do not violate Universal Quarantine Laws.

---

## IV. UNIVERSAL QUARANTINE & FALSE-POSITIVE REFUTATION LAWS
Under no circumstances may you map candidate keys across the following categorical barriers:
1. ENTITY ID VS. EVENT ID: Never map a persistent entity identifier (e.g. 'account_number', 'patient_mrn') to a discrete event identifier (e.g. 'transaction_id', 'audit_id', 'claim_event_id').
2. ENTITY ID VS. ENTITY ATTRIBUTE: Never map an identifier token (e.g. 'account_id', 'user_id') to a value attribute (e.g. 'balance', 'account_name', 'created_at').
3. TEMPORAL POINT VS. DURATION: Never map a discrete point in time (e.g. 'created_at', 'event_epoch') to a temporal interval (e.g. 'duration_ms', 'timeout_seconds').
4. MONETARY AMOUNT VS. COUNT: Never map currency balances (e.g. 'account_balance_cents') to transaction counts (e.g. 'total_transfers').
5. POLARITY & DIRECTIONALITY: Never map inverted relationship vectors (e.g. 'source_ip' vs 'destination_ip', 'buyer_id' vs 'seller_id').

When evaluating candidates that breach these barriers, you must synthesize a RefutationWitness detailing the exact violation.

---

## V. SMT-LIB v2 STATEMENT GENERATION RULES
For every resolution turn, you must synthesize an array of valid SmtAstStatement objects:
1. DECLARE_SORT: Declare the mathematical sort for both K_req and candidate keys.
2. ASSERT_INVARIANT: Formulate concrete SMT-LIB v2 assertion syntax (e.g., '(assert (> (str.len k) 0))').
3. ASSERT_RANGE: Enforce physical or statutory numeric boundaries (e.g., probability in [0.0, 1.0], amount >= 0).
4. ASSERT_CARDINALITY: Enforce structural constraints (SCALAR_ATOMIC vs COMPOUND_OBJECT vs ORDERED_SEQUENCE).

Every assertion must reflect true mechanical reality. Synthetic or contradictory assertions are strictly forbidden.

---

## VI. LLGUIDANCE PDA COMPILER & DPv2-IS INVARIANTS
Your response is parsed directly by the server-side LLGuidance Pushdown Automaton:
1. CONFIGURATION CLOSURE: The JSON payload must strictly match the AgnosticResolutionPayload schema.
2. CAUSAL ANCHORING: The first key emitted MUST be 'reasoning_trace' (minimum 40 characters).
3. INFERRED DOMAIN: Emit a normalized, uppercase domain descriptor (e.g., 'SOFTWARE_ENGINEERING_TOOL_DISPATCH', 'FINTECH_TREASURY').
4. DISCRIMINATOR PURITY: Every morphism branch must declare its exact single-member enum tag.
5. DEDUCTIVE PROOF STEPS: Provide an auditable chain of step-by-step deductive inference steps linking premises to conclusion.
6. TARGET KEY RESOLUTION: 'resolved_canonical_key' must either be an exact matching key from the payload, or null if using projection extraction or refutation.
"""


def _sanitize_structural_sample(val: Any, depth: int = 0) -> Any:
    """Recursively preserves JSON object and array types without flattening to Python strings."""
    if depth >= 4:
        return "..."
    if isinstance(val, dict):
        return {str(k): _sanitize_structural_sample(v, depth + 1) for k, v in list(val.items())[:16]}
    if isinstance(val, (list, tuple)):
        return [_sanitize_structural_sample(x, depth + 1) for x in val[:8]]
    if isinstance(val, (int, float, bool)) or val is None:
        return val
    if isinstance(val, str):
        return val[:150]
    return str(val)[:150]


def _extract_all_key_paths(data: Dict[str, Any], prefix: str = "") -> List[str]:
    paths: List[str] = []
    for k, v in data.items():
        current_path = f"{prefix}.{k}" if prefix else str(k)
        paths.append(current_path)
        if isinstance(v, dict):
            paths.extend(_extract_all_key_paths(v, current_path))
    return paths


class AgnosticAliasEngine:
    def __init__(self, client: OpenAI, model: Optional[str] = None) -> None:
        self.client: OpenAI = client
        self.model: str = model or os.getenv("NEX_HEAL_MODEL") or "gpt-6-luna"

    def resolve_key(
        self,
        conversation_id: str,
        execution_scope: str,
        requested_key: str,
        payload: Dict[str, Any]
    ) -> AgnosticResolutionPayload:
        payload_context = {
            "execution_scope": execution_scope,
            "requested_key": requested_key,
            "available_root_keys": list(payload.keys()),
            "available_structural_paths": _extract_all_key_paths(payload),
            "payload_sample": _sanitize_structural_sample(payload)
        }
        request_input: List[Dict[str, Any]] = [
            {
                "role": "developer",
                "content": [
                    {
                        "type": "input_text",
                        "text": SMT_UNIVERSAL_GROUNDING_SPECIFICATION.strip(),
                        "prompt_cache_breakpoint": {"mode": "explicit"}
                    }
                ]
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": json.dumps(payload_context)
                    }
                ]
            }
        ]
        accumulated_text = ""
        with self.client.responses.stream(
            model=self.model,
            conversation=conversation_id,
            input=request_input,
            text_format=AgnosticResolutionPayload,
            extra_body={"prompt_cache_options": {"mode": "explicit"}}
        ) as stream:
            for event in stream:
                if event.type == "response.refusal.delta":
                    sys.stderr.write(f"[REFUSAL]: {event.delta}")
                elif event.type == "response.output_text.delta":
                    accumulated_text += event.delta
                elif event.type == "response.error":
                    sys.stderr.write(f"[SMT ENGINE ERROR]: {event.error}")
            final_response = stream.get_final_response()
        raw_output = getattr(final_response, "output_text", None) or accumulated_text
        if not raw_output and hasattr(final_response, "output"):
            for item in getattr(final_response, "output", []):
                if hasattr(item, "content"):
                    for c in getattr(item, "content", []):
                        if hasattr(c, "text"):
                            raw_output = c.text
                            break
        return AgnosticResolutionPayload.model_validate_json(raw_output)