"""Edge-case tests for LLM evidence grounding (app/llm/grounding.py).

Complements test_llm_grounding.py: duplicate citations, partially grounded
verdicts, and confidence clamping. No LLM or database required.
"""
from pathlib import Path
import sys
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.llm.grounding import (
    derive_deterministic_confidence,
    sanitize_verdicts_grounding,
    validate_evidence_citations,
)
from app.llm.schemas import EvidenceVerdict
from app.schemas.hypotheses import HypothesisScore


def _score(final):
    return HypothesisScore(
        temporal_fit=0, causal_fit=0, evidence_support=0,
        system_dependency_fit=0, change_proximity=0,
        contradictory_evidence_penalty=0, unexplained_symptoms_penalty=0,
        final_score=final,
    )


class TestCitationValidationEdges:
    def test_duplicates_collapse_preserving_first_seen_order(self):
        a, b, fake = uuid4(), uuid4(), uuid4()
        valid, invalid = validate_evidence_citations(
            [b, fake, a, b, fake, a], {a, b}
        )
        assert valid == [b, a]
        assert invalid == [fake]

    def test_empty_claims_and_empty_context(self):
        assert validate_evidence_citations([], {uuid4()}) == ([], [])
        fake = uuid4()
        assert validate_evidence_citations([fake], set()) == ([], [fake])


class TestSanitizeVerdictsEdges:
    def test_partially_grounded_verdict_keeps_type_and_valid_ids(self):
        real, fake = uuid4(), uuid4()
        verdicts = [EvidenceVerdict(
            question="Q", evidence_ids_cited=[real, fake],
            verdict="supports", reasoning="Grounded in telemetry.",
        )]
        sanitized, rejected = sanitize_verdicts_grounding(verdicts, {real})
        assert sanitized[0].verdict == "supports"
        assert sanitized[0].evidence_ids_cited == [real]
        assert sanitized[0].reasoning == "Grounded in telemetry."
        assert rejected == [fake]

    def test_ungrounded_inconclusive_verdict_is_left_alone(self):
        fake = uuid4()
        verdicts = [EvidenceVerdict(
            question="Q", evidence_ids_cited=[fake],
            verdict="inconclusive", reasoning="Not enough evidence.",
        )]
        sanitized, rejected = sanitize_verdicts_grounding(verdicts, set())
        assert sanitized[0].verdict == "inconclusive"
        assert sanitized[0].evidence_ids_cited == []
        assert sanitized[0].reasoning == "Not enough evidence."
        assert rejected == [fake]


class TestDeterministicConfidenceEdges:
    def test_exact_formula(self):
        # 80 + min(12, 2*3) - 1*20 - 1*10 = 56
        assert derive_deterministic_confidence(_score(80.0), 1, 1, 2) == 56.0

    def test_diversity_bonus_is_capped_and_result_clamps_at_100(self):
        assert derive_deterministic_confidence(_score(98.0), 0, 0, 10) == 100.0

    def test_heavy_penalties_clamp_at_zero(self):
        assert derive_deterministic_confidence(_score(10.0), 2, 3, 0) == 0.0
