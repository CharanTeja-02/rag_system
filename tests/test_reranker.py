"""The cross-encoder integration requires model weights and is opt-in."""
import os
import pytest


@pytest.mark.skipif(os.getenv("RUN_MODEL_TESTS") != "1", reason="Set RUN_MODEL_TESTS=1 to download and run model tests")
def test_cross_encoder_orders_relevant_text_first():
    from backend.app.services.reranker import Reranker
    ranked = Reranker().rerank("What is photosynthesis?", [
        {"document_id": "a", "chunk_id": 0, "text": "Photosynthesis converts sunlight into chemical energy."},
        {"document_id": "b", "chunk_id": 0, "text": "The train timetable changes next week."},
    ])
    assert ranked[0]["document_id"] == "a"
