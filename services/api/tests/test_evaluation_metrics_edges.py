"""Edge-case tests for pure evaluation metrics (app/evaluation/metrics.py).

Complements test_evaluation_metrics.py: boundary bucketing, duplicate and
distractor-overlap handling, and rounding. No database or LLM required.
"""
from pathlib import Path
import sys
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.evaluation.metrics import (
    confidence_calibration,
    evidence_precision,
    hallucination_rate,
    top_k_accuracy,
)
from app.schemas.hypotheses import Hypothesis, HypothesisScore, HypothesisStatus
from app.schemas.incidents import GroundTruth


class TestEvidencePrecisionEdges:
    def test_duplicate_citations_count_once(self):
        e1, e2 = uuid4(), uuid4()
        assert evidence_precision([e1, e1, e1], {e1, e2}) == 1.0
        assert evidence_precision([e1, e1, e2], {e1}) == 0.5

    def test_distractor_overlap_is_removed_from_relevant(self):
        e1, e2 = uuid4(), uuid4()
        # e2 is listed as both relevant and distractor: it must not score
        assert evidence_precision([e1, e2], {e1, e2}, {e2}) == 0.5

    def test_string_and_uuid_ids_are_equivalent(self):
        e1 = uuid4()
        assert evidence_precision([str(e1)], {e1}) == 1.0
        assert evidence_precision([e1], {str(e1)}) == 1.0


class TestConfidenceCalibrationBoundaries:
    def test_bucket_lower_bounds_are_inclusive(self):
        calib = confidence_calibration(
            [(50.0, True), (70.0, True), (90.0, True), (100.0, False)]
        )
        assert calib["0-50%"]["total_predictions"] == 0
        assert calib["50-70%"]["total_predictions"] == 1
        assert calib["70-90%"]["total_predictions"] == 1
        assert calib["90-100%"]["total_predictions"] == 2
        assert calib["90-100%"]["accuracy"] == 0.5

    def test_empty_buckets_report_none_not_zero(self):
        calib = confidence_calibration([])
        for bucket in calib.values():
            assert bucket["total_predictions"] == 0
            assert bucket["accuracy"] is None
            assert bucket["average_confidence"] is None


class TestHallucinationAndTopKEdges:
    def test_hallucination_rate_rounds_to_four_places(self):
        assert hallucination_rate(3, 1) == 0.3333
        assert hallucination_rate(3, 3) == 1.0

    def test_top_k_with_zero_k_never_matches(self):
        gt = GroundTruth(
            root_cause="Deployment of checkout-service caused database exhaustion",
            causal_chain=[],
        )
        hyp = Hypothesis(
            id=uuid4(),
            incident_id=uuid4(),
            title="Bad deployment to checkout-service",
            description="deployment database exhaustion",
            status=HypothesisStatus.CANDIDATE,
            score=HypothesisScore(
                temporal_fit=0, causal_fit=0, evidence_support=0,
                system_dependency_fit=0, change_proximity=0,
                contradictory_evidence_penalty=0,
                unexplained_symptoms_penalty=0, final_score=0,
            ),
        )
        assert top_k_accuracy([hyp], gt, "bad_deployment_db_exhaustion", k=0) is False
        assert top_k_accuracy([hyp], gt, "bad_deployment_db_exhaustion", k=1) is True
        assert top_k_accuracy([], gt, "bad_deployment_db_exhaustion", k=3) is False
