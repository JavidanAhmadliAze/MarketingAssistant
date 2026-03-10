# tests/test_ml_models.py

import pytest
from backend.services.audit import model, _predict_sync

class TestABSAModel:

    def test_does_not_crash_on_normal_input(self):
        result = _predict_sync(["great product"])
        assert result is not None
        assert len(result) == 1

    def test_output_structure(self):
        result = _predict_sync(["amazing skincare"])
        assert "text" in result[0]
        assert "predictions" in result[0]

    def test_positive_sentiment_detected(self):
        result = _predict_sync(["this is absolutely amazing"])
        labels = [p["polarity"] for p in result[0]["predictions"]]
        assert "positive" in labels

    def test_negative_sentiment_detected(self):
        result = _predict_sync(["terrible product waste of money"])
        labels = [p["polarity"] for p in result[0]["predictions"]]
        assert "negative" in labels

    def test_handles_empty_string(self):
        result = _predict_sync([""])
        assert result is not None

    def test_batch_processing(self):
        texts = ["great product"] * 20  # more than batch_size=16
        result = _predict_sync(texts)
        assert len(result) == 20

    def test_confidence_scores_valid(self):
        result = _predict_sync(["excellent moisturizer"])
        for pred in result[0]["predictions"]:
            assert 0.0 <= pred["score"] <= 1.0
