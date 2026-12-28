"""Unit tests for the pure cosine_similarity helper in embeddings/provider.py.

No database, model, or network access required.
"""
import math

import pytest

from app.embeddings.provider import cosine_similarity


class TestCosineSimilarity:
    def test_identical_vectors_score_one(self):
        assert cosine_similarity([1.0, 2.0, 3.0], [1.0, 2.0, 3.0]) == pytest.approx(1.0)

    def test_opposite_vectors_score_minus_one(self):
        assert cosine_similarity([1.0, 0.0], [-1.0, 0.0]) == pytest.approx(-1.0)

    def test_orthogonal_vectors_score_zero(self):
        assert cosine_similarity([1.0, 0.0], [0.0, 1.0]) == pytest.approx(0.0)

    def test_scale_invariance(self):
        base = cosine_similarity([3.0, 4.0], [4.0, 3.0])
        scaled = cosine_similarity([30.0, 40.0], [0.4, 0.3])
        assert scaled == pytest.approx(base)
        assert base == pytest.approx(24.0 / 25.0)

    def test_zero_vector_returns_zero_not_nan(self):
        result = cosine_similarity([0.0, 0.0], [1.0, 1.0])
        assert result == 0.0
        assert not math.isnan(result)

    def test_empty_vectors_return_zero(self):
        assert cosine_similarity([], []) == 0.0
