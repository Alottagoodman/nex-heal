### File 1: self_healing_pipeline_components/nex_heal_schemas.py
"""
Mission-Critical SMT-Ground Truth Schemas for Universal Runtime Reconciliation.
Enforces the Deterministic Pydantic v2 Invariant Specification (DPv2-IS) and
the Anti-Metadata Deadlock Law (Submodel Exemplar Ban).
"""
from __future__ import annotations

from enum import Enum
from typing import Annotated, List, Literal, Union
from pydantic import BaseModel, ConfigDict, Field

OPENAI_STRICT_CONFIG = ConfigDict(extra="forbid", json_schema_extra={"additionalProperties": False})

# =====================================================================
# I. ALGEBRAIC SORTS & SINGLE-MEMBER DISCRIMINATOR ENUMS
# =====================================================================

class AlgebraicSort(str, Enum):
    INTEGER = "INTEGER"
    REAL = "REAL"
    BOOLEAN = "BOOLEAN"
    STRING_ASCII = "STRING_ASCII"
    TIMESTAMP_EPOCH = "TIMESTAMP_EPOCH"
    UUID_IDENTIFIER = "UUID_IDENTIFIER"
    COMPOUND_OBJECT = "COMPOUND_OBJECT"
    HOMOGENEOUS_ARRAY = "HOMOGENEOUS_ARRAY"

class SmtComparisonOperator(str, Enum):
    EQ = "EQ"
    NEQ = "NEQ"
    LE = "LE"
    GE = "GE"
    LT = "LT"
    GT = "GT"

class ProofVerdict(str, Enum):
    FORMALLY_VERIFIED_SATISFIABLE = "FORMALLY_VERIFIED_SATISFIABLE"
    CONTRADICTION_REFUTED = "CONTRADICTION_REFUTED"
    INDETERMINATE_REJECTED = "INDETERMINATE_REJECTED"

class IdentityTag(str, Enum):
    TAG = "BIJECTIVE_IDENTITY"

class ProjectionTag(str, Enum):
    TAG = "PROJECTION_EXTRACTION"

class AffineTag(str, Enum):
    TAG = "AFFINE_CONVERSION"

class RefutationTag(str, Enum):
    TAG = "IRRECONCILABLE_REFUTATION"

class DeclSortTag(str, Enum):
    TAG = "DECLARE_SORT"

class AssertInvariantTag(str, Enum):
    TAG = "ASSERT_INVARIANT"

class AssertRangeTag(str, Enum):
    TAG = "ASSERT_RANGE"

class AssertCardinalityTag(str, Enum):
    TAG = "ASSERT_CARDINALITY"

# =====================================================================
# II. STRUCTURAL TELEMETRY PRIMITIVES (SCALAR EXEMPLARS ONLY)
# =====================================================================

class StructuralPropertyVector(BaseModel):
    model_config = OPENAI_STRICT_CONFIG
    property_key: Annotated[str, Field(..., pattern=r"^[a-zA-Z0-9_\-\.]{1,128}$", description="Observed key identifier in payload.", json_schema_extra={"example": "client_acc_num"})]
    inferred_sort: Annotated[AlgebraicSort, Field(..., description="Inferred mathematical sort of observed property.")]
    entropy_ratio: Annotated[float, Field(..., ge=0.0, le=1.0, description="Normalized lexical/information entropy ratio.", json_schema_extra={"example": 0.74})]
    is_nullable: Annotated[bool, Field(..., description="True if null/None was observed or permissible.", json_schema_extra={"example": False})]
    observed_sample: Annotated[str, Field(..., min_length=1, max_length=200, description="String representation of sample value.", json_schema_extra={"example": "ACCT-99042"})]

# =====================================================================
# III. POLYMORPHIC MORPHISM BRANCHES (ANTI-CONST COMPLIANT)
# =====================================================================

class IdentityMorphism(BaseModel):
    model_config = OPENAI_STRICT_CONFIG
    branch_tag: Annotated[IdentityTag, Field(..., description="Discriminator confirming 1:1 bijective identity.")]
    source_key: Annotated[str, Field(..., min_length=1, max_length=128, description="Target key requested by consumer code.", json_schema_extra={"example": "account_number"})]
    target_key: Annotated[str, Field(..., min_length=1, max_length=128, description="Matching key discovered in incoming payload.", json_schema_extra={"example": "client_acc_num"})]
    algebraic_sort: Annotated[AlgebraicSort, Field(..., description="Shared invariant algebraic sort.")]
    semantic_justification: Annotated[str, Field(..., min_length=20, max_length=500, description="Deductive derivation confirming bijective semantic equivalence.", json_schema_extra={"example": "Both symbols denote the unique customer accounting identifier within ledger scope."})]

class ProjectionMorphism(BaseModel):
    model_config = OPENAI_STRICT_CONFIG
    branch_tag: Annotated[ProjectionTag, Field(..., description="Discriminator confirming structural subfield extraction.")]
    source_key: Annotated[str, Field(..., min_length=1, max_length=128, description="Target key requested by consumer code.", json_schema_extra={"example": "postal_code"})]
    compound_parent_key: Annotated[str, Field(..., min_length=1, max_length=128, description="Compound container key holding the requested data.", json_schema_extra={"example": "shipping_address"})]
    nested_path: Annotated[str, Field(..., min_length=1, max_length=128, description="Dot-delimited path to child property relative to root.", json_schema_extra={"example": "shipping_address.zip"})]
    extracted_sort: Annotated[AlgebraicSort, Field(..., description="Sort of the nested property.")]

class AffineMorphism(BaseModel):
    model_config = OPENAI_STRICT_CONFIG
    branch_tag: Annotated[AffineTag, Field(..., description="Discriminator confirming linear mathematical conversion.")]
    source_key: Annotated[str, Field(..., min_length=1, max_length=128, description="Target key requested by consumer code.", json_schema_extra={"example": "amount_usd"})]
    target_key: Annotated[str, Field(..., min_length=1, max_length=128, description="Matching key discovered in incoming payload.", json_schema_extra={"example": "amount_cents"})]
    scale_multiplier: Annotated[float, Field(..., description="Multiplicative scalar constant.", json_schema_extra={"example": 0.01})]
    offset_constant: Annotated[float, Field(..., description="Additive scalar constant.", json_schema_extra={"example": 0.0})]
    conversion_formula: Annotated[str, Field(..., min_length=5, max_length=150, description="Mathematical formulation of transform.", json_schema_extra={"example": "amount_usd = amount_cents * 0.01"})]

class RefutationWitness(BaseModel):
    model_config = OPENAI_STRICT_CONFIG
    branch_tag: Annotated[RefutationTag, Field(..., description="Discriminator confirming irreconcilable refutation.")]
    rejected_candidate_key: Annotated[str, Field(..., min_length=1, max_length=128, description="Payload key evaluated and rejected.", json_schema_extra={"example": "transaction_id"})]
    target_requested_key: Annotated[str, Field(..., min_length=1, max_length=128, description="Target key requested by consumer code.", json_schema_extra={"example": "account_number"})]
    incompatibility_reason: Annotated[str, Field(..., min_length=20, max_length=500, description="Proof of why candidate fails category or type invariants.", json_schema_extra={"example": "transaction_id identifies an atomic ledger event, not a persistent accounting entity."})]

MorphismUnion = Union[IdentityMorphism, ProjectionMorphism, AffineMorphism, RefutationWitness]

# =====================================================================
# IV. SMT-LIB FIRST-ORDER LOGIC STATEMENTS
# =====================================================================

class DeclareSortStatement(BaseModel):
    model_config = OPENAI_STRICT_CONFIG
    statement_tag: Annotated[DeclSortTag, Field(..., description="Discriminator confirming sort declaration.")]
    symbol_name: Annotated[str, Field(..., pattern=r"^[a-zA-Z0-9_\-\.]{1,128}$", description="Symbol identifier.", json_schema_extra={"example": "client_acc_num"})]
    domain_sort: Annotated[AlgebraicSort, Field(..., description="Declared SMT domain sort.")]

class AssertDomainInvariantStatement(BaseModel):
    model_config = OPENAI_STRICT_CONFIG
    statement_tag: Annotated[AssertInvariantTag, Field(..., description="Discriminator confirming domain assertion.")]
    predicate_symbol: Annotated[str, Field(..., min_length=3, max_length=128, description="First-order logic predicate.", json_schema_extra={"example": "IsNonEmptyString(client_acc_num)"})]
    formal_smt_expression: Annotated[str, Field(..., min_length=5, max_length=300, description="SMT-LIB v2 assertion syntax.", json_schema_extra={"example": "(assert (> (str.len client_acc_num) 0))"})]
    holds_true: Annotated[bool, Field(..., description="True if assertion holds unconditionally.", json_schema_extra={"example": True})]

class AssertRangeBoundStatement(BaseModel):
    model_config = OPENAI_STRICT_CONFIG
    statement_tag: Annotated[AssertRangeTag, Field(..., description="Discriminator confirming range bound assertion.")]
    symbol_name: Annotated[str, Field(..., pattern=r"^[a-zA-Z0-9_\-\.]{1,128}$", description="Constrained symbol.", json_schema_extra={"example": "amount_cents"})]
    operator: Annotated[SmtComparisonOperator, Field(..., description="SMT-LIB comparison operator.")]
    bound_threshold: Annotated[float, Field(..., description="Scalar threshold value.", json_schema_extra={"example": 0.0})]

class AssertCardinalityStatement(BaseModel):
    model_config = OPENAI_STRICT_CONFIG
    statement_tag: Annotated[AssertCardinalityTag, Field(..., description="Discriminator confirming cardinality constraint.")]
    symbol_name: Annotated[str, Field(..., pattern=r"^[a-zA-Z0-9_\-\.]{1,128}$", description="Constrained symbol.", json_schema_extra={"example": "payload_records"})]
    expected_cardinality: Annotated[Literal["SCALAR_ATOMIC", "ORDERED_SEQUENCE", "UNORDERED_MAP"], Field(..., description="Cardinality structure.")]
    cardinality_matches: Annotated[bool, Field(..., description="True if observed cardinality matches requirement.", json_schema_extra={"example": True})]

SmtAstStatement = Union[DeclareSortStatement, AssertDomainInvariantStatement, AssertRangeBoundStatement, AssertCardinalityStatement]

# =====================================================================
# V. DEDUCTIVE PROOF STEPS
# =====================================================================

class DeductiveReasoningStep(BaseModel):
    model_config = OPENAI_STRICT_CONFIG
    step_index: Annotated[int, Field(..., ge=1, le=20, description="1-indexed sequence number in proof.", json_schema_extra={"example": 1})]
    premise_evaluated: Annotated[str, Field(..., min_length=10, max_length=300, description="Active premise or axiom under test.", json_schema_extra={"example": "Evaluating client_acc_num against account_number contract."})]
    algebraic_inference: Annotated[str, Field(..., min_length=15, max_length=500, description="Logical conclusion derived strictly from premise.", json_schema_extra={"example": "Both symbols exhibit STRING_ASCII sorts and match regex ^ACCT-[0-9]+$."})]
    entails_validity: Annotated[bool, Field(..., description="True if step affirms mapping validity.", json_schema_extra={"example": True})]

# =====================================================================
# VI. ROOT RESOLUTION PAYLOAD (ZERO SUBMODEL EXEMPLARS)
# =====================================================================

class AgnosticResolutionPayload(BaseModel):
    model_config = OPENAI_STRICT_CONFIG
    reasoning_trace: Annotated[str, Field(..., min_length=40, max_length=2000, description="Exhaustive deductive planning trace establishing domain induction, sort bounds, and SMT satisfiability.", json_schema_extra={"example": "Inducting domain ontology from observed payload topology. Synthesizing SMT assertions verifying sort compatibility between account_number and client_acc_num."})]
    inferred_domain: Annotated[str, Field(..., pattern=r"^[A-Z0-9_]{3,64}$", description="Dynamically discovered domain classification.", json_schema_extra={"example": "FINTECH_TRANSACTIONAL_LEDGER"})]
    requested_contract_key: Annotated[str, Field(..., min_length=1, max_length=128, description="Target key requested by consumer code.", json_schema_extra={"example": "account_number"})]
    observed_properties: Annotated[List[StructuralPropertyVector], Field(..., min_length=1, max_length=32, description="Normalized structural telemetry of available payload keys.")]
    smt_verification_statements: Annotated[List[SmtAstStatement], Field(..., min_length=2, max_length=32, description="Ordered SMT-LIB AST statements establishing proof satisfiability.")]
    morphism_evaluation: Annotated[MorphismUnion, Field(..., description="The chosen polymorphic morphism branch or refutation witness.")]
    deductive_proof_steps: Annotated[List[DeductiveReasoningStep], Field(..., min_length=1, max_length=12, description="Auditable chain of deductive inference steps.")]
    resolved_canonical_key: Annotated[Union[str, None], Field(..., description="The exact matching key from payload to return, or null if refutation/projection/unsatisfiable.", json_schema_extra={"example": "client_acc_num"})]
    verification_verdict: Annotated[ProofVerdict, Field(..., description="Final formal verification status.")]
    is_cacheable: Annotated[bool, Field(..., description="True if mapping represents an immutable universal invariant safe for persistent disk caching.", json_schema_extra={"example": True})]

AgnosticResolutionResult = AgnosticResolutionPayload

StructuralPropertyVector.model_rebuild()
IdentityMorphism.model_rebuild()
ProjectionMorphism.model_rebuild()
AffineMorphism.model_rebuild()
RefutationWitness.model_rebuild()
DeclareSortStatement.model_rebuild()
AssertDomainInvariantStatement.model_rebuild()
AssertRangeBoundStatement.model_rebuild()
AssertCardinalityStatement.model_rebuild()
DeductiveReasoningStep.model_rebuild()
AgnosticResolutionPayload.model_rebuild()