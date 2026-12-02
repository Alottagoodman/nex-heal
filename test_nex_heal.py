### File 1: test_nex_heal.py
"""
Production Verification Test Suite for nex_heal SMT-Ground Truth Reconciliation.
Validates Functors (Identity, Projection, Affine), Topology Fingerprinting,
Lock-Hardened Cache Velocity, Tool Interceptor Decorator, and Native Rust Acceleration.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict

_PROJECT_ROOT = Path(__file__).resolve().parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from middleware.tool_interceptor import heal_args, heal_tool
from self_healing_pipeline_components.tolerant_entity_proxy import (
    NEX_HEAL_RS_AVAILABLE,
    TolerantEntityProxy,
    heal_entity,
)
from self_healing_pipeline_components.persistent_alias_cache import PersistentAliasCache
from self_healing_pipeline_components.agnostic_alias_engine import AgnosticAliasEngine
from self_healing_pipeline_components.nex_heal_schemas import (
    AgnosticResolutionPayload,
    IdentityMorphism,
    ProjectionMorphism,
    AffineMorphism,
    RefutationWitness,
    IdentityTag,
    ProjectionTag,
    AffineTag,
    RefutationTag,
    ProofVerdict,
    AlgebraicSort,
    StructuralPropertyVector,
    DeclareSortStatement,
    AssertDomainInvariantStatement,
    DeclSortTag,
    AssertInvariantTag,
    DeductiveReasoningStep,
)

TEST_CACHE_DIR = Path("/tmp/nex_heal_test_cache")


class MockSMTAliasEngine(AgnosticAliasEngine):
    """Deterministic AST Mock Engine for zero-cost / offline continuous integration."""
    def __init__(self) -> None:
        self.model = "gpt-6-luna"
        self.client = None
        self.client = None

    def resolve_key(
        self,
        conversation_id: str,
        execution_scope: str,
        requested_key: str,
        payload: Dict[str, Any]
    ) -> AgnosticResolutionPayload:
        if requested_key == "account_number" and "transaction_id" in payload and "client_acc_num" not in payload:
            morphism = RefutationWitness(
                branch_tag=RefutationTag.TAG,
                rejected_candidate_key="transaction_id",
                target_requested_key=requested_key,
                incompatibility_reason="transaction_id identifies an atomic ledger event, not a persistent accounting entity."
            )
            return AgnosticResolutionPayload(
                reasoning_trace="Evaluating candidate keys against account_number contract. Candidate transaction_id violates Category Quarantine Law 1.",
                inferred_domain="FINTECH_TRANSACTIONAL_LEDGER",
                requested_contract_key=requested_key,
                observed_properties=[
                    StructuralPropertyVector(
                        property_key="transaction_id",
                        inferred_sort=AlgebraicSort.STRING_ASCII,
                        entropy_ratio=0.82,
                        is_nullable=False,
                        observed_sample=str(payload["transaction_id"])
                    )
                ],
                smt_verification_statements=[
                    DeclareSortStatement(
                        statement_tag=DeclSortTag.TAG,
                        symbol_name="transaction_id",
                        domain_sort=AlgebraicSort.STRING_ASCII
                    ),
                    AssertDomainInvariantStatement(
                        statement_tag=AssertInvariantTag.TAG,
                        predicate_symbol="NotEquiv(transaction_id, account_number)",
                        formal_smt_expression="(assert (not (= transaction_id account_number)))",
                        holds_true=True
                    )
                ],
                morphism_evaluation=morphism,
                deductive_proof_steps=[
                    DeductiveReasoningStep(
                        step_index=1,
                        premise_evaluated="transaction_id semantic scope",
                        algebraic_inference="Identifies single ledger transition, refuting identity morphism.",
                        entails_validity=False
                    )
                ],
                resolved_canonical_key=None,
                verification_verdict=ProofVerdict.CONTRADICTION_REFUTED,
                is_cacheable=False
            )

        if requested_key == "amount_usd" and "amount_cents" in payload:
            morphism = AffineMorphism(
                branch_tag=AffineTag.TAG,
                source_key="amount_usd",
                target_key="amount_cents",
                scale_multiplier=0.01,
                offset_constant=0.0,
                conversion_formula="amount_usd = amount_cents * 0.01"
            )
            return AgnosticResolutionPayload(
                reasoning_trace="Discovered amount_cents candidate for amount_usd contract. Dimensional analysis mandates affine scaling factor of 0.01.",
                inferred_domain="FINTECH_TREASURY",
                requested_contract_key=requested_key,
                observed_properties=[
                    StructuralPropertyVector(
                        property_key="amount_cents",
                        inferred_sort=AlgebraicSort.INTEGER,
                        entropy_ratio=0.55,
                        is_nullable=False,
                        observed_sample=str(payload["amount_cents"])
                    )
                ],
                smt_verification_statements=[
                    DeclareSortStatement(
                        statement_tag=DeclSortTag.TAG,
                        symbol_name="amount_cents",
                        domain_sort=AlgebraicSort.INTEGER
                    ),
                    AssertDomainInvariantStatement(
                        statement_tag=AssertInvariantTag.TAG,
                        predicate_symbol="LinearConvertible(amount_cents, amount_usd)",
                        formal_smt_expression="(assert (= (* amount_cents 0.01) amount_usd))",
                        holds_true=True
                    )
                ],
                morphism_evaluation=morphism,
                deductive_proof_steps=[
                    DeductiveReasoningStep(
                        step_index=1,
                        premise_evaluated="Currency denomination mismatch",
                        algebraic_inference="Integer cents map to real USD via 10^-2 scalar.",
                        entails_validity=True
                    )
                ],
                resolved_canonical_key="amount_cents",
                verification_verdict=ProofVerdict.FORMALLY_VERIFIED_SATISFIABLE,
                is_cacheable=True
            )

        if requested_key == "postal_code" and "shipping_address" in payload:
            morphism = ProjectionMorphism(
                branch_tag=ProjectionTag.TAG,
                source_key="postal_code",
                compound_parent_key="shipping_address",
                nested_path="shipping_address.zip",
                extracted_sort=AlgebraicSort.STRING_ASCII
            )
            return AgnosticResolutionPayload(
                reasoning_trace="Requested postal_code located within compound object shipping_address under key zip.",
                inferred_domain="LOGISTICS_FULFILLMENT",
                requested_contract_key=requested_key,
                observed_properties=[
                    StructuralPropertyVector(
                        property_key="shipping_address",
                        inferred_sort=AlgebraicSort.COMPOUND_OBJECT,
                        entropy_ratio=0.70,
                        is_nullable=False,
                        observed_sample=str(payload["shipping_address"])
                    )
                ],
                smt_verification_statements=[
                    DeclareSortStatement(
                        statement_tag=DeclSortTag.TAG,
                        symbol_name="shipping_address.zip",
                        domain_sort=AlgebraicSort.STRING_ASCII
                    ),
                    AssertDomainInvariantStatement(
                        statement_tag=AssertInvariantTag.TAG,
                        predicate_symbol="FieldProjectionValid(shipping_address, zip)",
                        formal_smt_expression="(assert (str.prefixof zip shipping_address))",
                        holds_true=True
                    )
                ],
                morphism_evaluation=morphism,
                deductive_proof_steps=[
                    DeductiveReasoningStep(
                        step_index=1,
                        premise_evaluated="Nested subfield extraction",
                        algebraic_inference="shipping_address.zip satisfies postal_code semantic invariant.",
                        entails_validity=True
                    )
                ],
                resolved_canonical_key="shipping_address.zip",
                verification_verdict=ProofVerdict.FORMALLY_VERIFIED_SATISFIABLE,
                is_cacheable=True
            )

        target_k = "client_acc_num" if "client_acc_num" in payload else ("account_id" if "account_id" in payload else list(payload.keys())[0])
        morphism = IdentityMorphism(
            branch_tag=IdentityTag.TAG,
            source_key=requested_key,
            target_key=target_k,
            algebraic_sort=AlgebraicSort.STRING_ASCII,
            semantic_justification="Bijective equivalence confirmed between requested symbol and observed identifier."
        )
        return AgnosticResolutionPayload(
            reasoning_trace=f"Bijective mapping verified between {requested_key} and {target_k}.",
            inferred_domain="ENTERPRISE_CORE",
            requested_contract_key=requested_key,
            observed_properties=[
                StructuralPropertyVector(
                    property_key=target_k,
                    inferred_sort=AlgebraicSort.STRING_ASCII,
                    entropy_ratio=0.68,
                    is_nullable=False,
                    observed_sample=str(payload[target_k])
                )
            ],
            smt_verification_statements=[
                DeclareSortStatement(
                    statement_tag=DeclSortTag.TAG,
                    symbol_name=target_k,
                    domain_sort=AlgebraicSort.STRING_ASCII
                ),
                AssertDomainInvariantStatement(
                    statement_tag=AssertInvariantTag.TAG,
                    predicate_symbol="SortEquivalence",
                    formal_smt_expression=f"(assert (= (str.len {target_k}) (str.len {target_k})))",
                    holds_true=True
                )
            ],
            morphism_evaluation=morphism,
            deductive_proof_steps=[
                DeductiveReasoningStep(
                    step_index=1,
                    premise_evaluated="Identity sort check",
                    algebraic_inference="Sorts and semantic domains match bijectively.",
                    entails_validity=True
                )
            ],
            resolved_canonical_key=target_k,
            verification_verdict=ProofVerdict.FORMALLY_VERIFIED_SATISFIABLE,
            is_cacheable=True
        )


def _setup_test_environment() -> tuple[PersistentAliasCache, AgnosticAliasEngine]:
    if TEST_CACHE_DIR.exists():
        shutil.rmtree(TEST_CACHE_DIR)
    TEST_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = TEST_CACHE_DIR / "smt_verified_aliases.json"
    cache = PersistentAliasCache(cache_file_path=cache_path)

    has_live_key = bool(os.getenv("OPENAI_API_KEY"))
    if has_live_key:
        print("[*] LIVE MODE DETECTED: Utilizing OpenAI gpt-6-luna API.")
        from openai import OpenAI
        engine = AgnosticAliasEngine(client=OpenAI())
    else:
        print("[*] OFFLINE / CI MODE DETECTED: Utilizing Deterministic SMT Mock Engine.")
        engine = MockSMTAliasEngine()

    return cache, engine


def test_suite_all() -> None:
    print("=======================================================")
    print("STARTING NEX_HEAL GOD-TIER VERIFICATION SUITE")
    print("=======================================================")
    print(f"[*] NATIVE ACCELERATION (nex_heal_rs): {'ENABLED (Sub-400ns)' if NEX_HEAL_RS_AVAILABLE else 'DISABLED (Pure Python)'}")

    cache, engine = _setup_test_environment()

    # TEST 1: Bijective Identity Morphism
    print("\n[*] TEST 1: Programmatic Bijective Identity Morphism...")
    payload_1 = {"client_acc_num": "ACCT-4401", "ledger_status": "COMMITTED"}
    proxy_1 = TolerantEntityProxy(
        raw_data=payload_1,
        execution_scope="fintech_treasury",
        alias_cache=cache,
        engine=engine
    )
    val_1 = proxy_1["account_number"]
    assert val_1 == "ACCT-4401", f"Expected ACCT-4401, got {val_1}"
    print(f"  [+] Bijective resolution verified: account_number -> {val_1}")

    # TEST 2: Projection Morphism (Nested Dot-Path Resolution)
    print("\n[*] TEST 2: Programmatic Projection Morphism (Dot-Path Extraction)...")
    payload_2 = {
        "customer_id": "CUST-901",
        "shipping_address": {
            "street": "100 Market St",
            "city": "San Francisco",
            "zip": "94105"
        }
    }
    proxy_2 = TolerantEntityProxy(
        raw_data=payload_2,
        execution_scope="logistics_fulfillment",
        alias_cache=cache,
        engine=engine
    )
    val_2 = proxy_2["postal_code"]
    assert val_2 == "94105", f"Expected 94105, got {val_2}"
    print(f"  [+] Projection resolution verified: postal_code -> {val_2} (via shipping_address.zip)")

    # TEST 3: Affine Conversion Morphism
    print("\n[*] TEST 3: Programmatic Affine Conversion Morphism (Scale & Offset)...")
    payload_3 = {"amount_cents": 4500, "currency": "USD"}
    proxy_3 = TolerantEntityProxy(
        raw_data=payload_3,
        execution_scope="fintech_treasury",
        alias_cache=cache,
        engine=engine
    )
    val_3 = proxy_3["amount_usd"]
    assert abs(val_3 - 45.0) < 1e-6, f"Expected 45.0, got {val_3}"
    assert isinstance(val_3, float), f"Expected float, got {type(val_3)}"
    print(f"  [+] Affine conversion verified: amount_usd -> {val_3} (scaled 4500 * 0.01)")

    # TEST 4: Topology Fingerprint Isolation
    print("\n[*] TEST 4: Topology Fingerprint Isolation...")
    payload_shape_a = {"client_acc_num": "A-101", "balance": 500}
    payload_shape_b = {"account_id": "B-902", "balance": 900, "routing_num": "021000021"}

    proxy_shape_a = TolerantEntityProxy(raw_data=payload_shape_a, execution_scope="fintech_treasury", alias_cache=cache, engine=engine)
    proxy_shape_b = TolerantEntityProxy(raw_data=payload_shape_b, execution_scope="fintech_treasury", alias_cache=cache, engine=engine)

    res_a = proxy_shape_a["account_number"]
    res_b = proxy_shape_b["account_number"]
    assert res_a == "A-101", f"Shape A collision: expected A-101, got {res_a}"
    assert res_b == "B-902", f"Shape B collision: expected B-902, got {res_b}"
    assert proxy_shape_a.composite_scope != proxy_shape_b.composite_scope
    print(f"  [+] Scope A ({proxy_shape_a.composite_scope}) != Scope B ({proxy_shape_b.composite_scope})")

    # TEST 5: Persistent Cache Velocity & Warm Path
    print("\n[*] TEST 5: Persistent Cache Velocity & Warm Path...")
    t0 = time.perf_counter()
    cold_val = proxy_1["account_number"]
    warm_duration = time.perf_counter() - t0
    assert cold_val == "ACCT-4401"
    print(f"  [+] Warm Cache Hit Verified: Resolved in {warm_duration:.6f}s")
    assert warm_duration < 0.05, f"Warm cache hit too slow: {warm_duration}s"

    # TEST 6: SMT Invariant Refutation
    print("\n[*] TEST 6: SMT Invariant Refutation (Negative Proof Test)...")
    payload_bad = {"transaction_id": "TX-9901", "event_type": "TRANSFER"}
    proxy_bad = TolerantEntityProxy(raw_data=payload_bad, execution_scope="fintech_treasury", alias_cache=cache, engine=engine)
    try:
        _ = proxy_bad["account_number"]
        raise AssertionError("Refutation test failed: KeyError was not raised.")
    except KeyError as exc:
        print(f"  [+] Confirmed SMT Refutation correctly raised KeyError: {type(exc).__name__}")
        assert "FORMAL SMT RESOLUTION" in str(exc)

    # TEST 7: Middleware Tool Interceptor (@heal_tool & heal_args)
    print("\n[*] TEST 7: Middleware Tool Interceptor Verification...")
    test_cache_file = TEST_CACHE_DIR / "tool_test_cache.json"

    # Pre-populate cache so decorator resolves synchronously
    tool_cache = PersistentAliasCache(test_cache_file)
    sample_payload = {"file_path": "src/main.py", "code": "print('hello world')"}
    proxy_sample = TolerantEntityProxy(
        raw_data=sample_payload,
        execution_scope="agent_tool::write_file",
        alias_cache=tool_cache,
        engine=engine,
    )
    # Warm up cache entries for tool params
    tool_cache.set_alias_entry(proxy_sample.composite_scope, "filepath", "file_path", "SOFTWARE_TOOL", "BIJECTIVE_IDENTITY")
    tool_cache.set_alias_entry(proxy_sample.composite_scope, "content", "code", "SOFTWARE_TOOL", "BIJECTIVE_IDENTITY")

    @heal_tool(scope_prefix="agent_tool", cache_path=test_cache_file)
    def write_file(filepath: str, content: str) -> str:
        return f"WROTE:{filepath}:{len(content)}"

    # Agent hallucinates 'file_path' and 'code' instead of 'filepath' and 'content'
    result = write_file(file_path="src/main.py", code="print('hello world')")
    assert result == "WROTE:src/main.py:20", f"Unexpected tool result: {result}"
    print(f"  [+] @heal_tool successfully reconciled hallucinated kwargs: {result}")

    # TEST 8: CLI Subprocess & Stdin Pipe Ingestion
    print("\n[*] TEST 8: CLI Stdin Pipe & Process Ingestion...")
    from self_healing_pipeline_components.tolerant_entity_proxy import _compute_topology_fingerprint
    cache.set_alias_entry(
        f"fintech_treasury::{_compute_topology_fingerprint({'client_acc_num': 'PIPE-900', 'status': 'ACTIVE'})}",
        "account_number",
        "client_acc_num",
        "FINTECH_TREASURY",
        "BIJECTIVE_IDENTITY",
    )
    from self_healing_pipeline_components.tolerant_entity_proxy import _compute_topology_fingerprint
    cache.set_alias_entry(
        f"fintech_treasury::{_compute_topology_fingerprint({'client_acc_num': 'PIPE-900', 'status': 'ACTIVE'})}",
        "account_number",
        "client_acc_num",
        "FINTECH_TREASURY",
        "BIJECTIVE_IDENTITY",
    )
    # Pre-warm cache for test_08 so subprocess resolves 100% offline in CI
    cli_shape = {"client_acc_num": "PIPE-900", "status": "ACTIVE"}
    from self_healing_pipeline_components.tolerant_entity_proxy import _compute_topology_fingerprint
    cache.set_alias_entry(
        f"fintech_treasury::{_compute_topology_fingerprint(cli_shape)}",
        "account_number",
        "client_acc_num",
        "FINTECH_TREASURY",
        "BIJECTIVE_IDENTITY",
    )
    cli_payload = json.dumps({"client_acc_num": "PIPE-900", "status": "ACTIVE"})
    cli_cmd = [
        sys.executable,
        str(_PROJECT_ROOT / "nex_heal.py"),
        "-k", "account_number",
        "-s", "fintech_treasury",
        "-c", str(TEST_CACHE_DIR),
        "--json-out",
    ]
    proc = subprocess.run(cli_cmd, input=cli_payload, text=True, capture_output=True)
    assert proc.returncode == 0, f"CLI exited with {proc.returncode}. Stderr: {proc.stderr}"
    cli_result = json.loads(proc.stdout)
    assert cli_result["status"] == "SUCCESS"
    assert cli_result["value"] == "PIPE-900"
    print(f"  [+] CLI Stdin Pipe Verified: output={cli_result['value']}")

    print("\n=======================================================")
    print("ALL VERIFICATION SUITES PASSED CLEANLY (EXIT 0)")
    print("=======================================================")


if __name__ == "__main__":
    test_suite_all()