"""
Unit Tests
-----------
Tests each agent in isolation using mock inputs.
Run: python -m pytest tests/test_pipeline.py -v
"""

import pytest
from unittest.mock import patch, MagicMock


# ── Classifier Tests ──────────────────────────────────────────────────────────

class TestClassifier:

    @patch("app.classifier.classifier_llm")
    def test_refund_classification(self, mock_llm):
        mock_llm.return_value.content = "refund"
        from app.classifier import classify_email
        result = classify_email("I want to return my order and get a refund")
        assert result == "refund"

    @patch("app.classifier.classifier_llm")
    def test_technical_issue_classification(self, mock_llm):
        mock_llm.return_value.content = "technical_issue"
        from app.classifier import classify_email
        result = classify_email("The app crashes every time I log in")
        assert result == "technical_issue"

    @patch("app.classifier.classifier_llm")
    def test_invalid_category_falls_back_to_other(self, mock_llm):
        mock_llm.return_value.content = "something_random"
        from app.classifier import classify_email
        result = classify_email("Random email text")
        assert result == "other"


# ── Retriever Tests ───────────────────────────────────────────────────────────

class TestRetriever:

    def test_retrieve_returns_list(self):
        mock_vectorstore = MagicMock()
        mock_doc = MagicMock()
        mock_doc.page_content = "Refunds processed within 5 business days"
        mock_vectorstore.similarity_search.return_value = [mock_doc]

        from app.retriever import retrieve_context
        result = retrieve_context(mock_vectorstore, "I want a refund")

        assert isinstance(result, list)
        assert len(result) > 0
        assert "Refunds" in result[0]


# ── Responder Tests ───────────────────────────────────────────────────────────

class TestResponder:

    @patch("app.responder.responder_llm")
    def test_generate_reply_returns_string(self, mock_llm):
        mock_llm.return_value.content = "Thank you for contacting us..."
        from app.responder import generate_reply
        result = generate_reply(
            email_text="I want a refund",
            context=["Refunds processed in 5 business days"],
            category="refund"
        )
        assert isinstance(result, str)
        assert len(result) > 0


# ── Reviewer Tests ────────────────────────────────────────────────────────────

class TestReviewer:

    @patch("app.reviewer.reviewer_llm")
    def test_approved_response(self, mock_llm):
        mock_llm.return_value.content = "APPROVED"
        from app.reviewer import review_response
        result = review_response("This is a great polite response.")
        assert "APPROVED" in result

    @patch("app.reviewer.reviewer_llm")
    def test_improved_response(self, mock_llm):
        mock_llm.return_value.content = "Dear customer, we apologize..."
        from app.reviewer import review_response
        result = review_response("Bad response.")
        assert "APPROVED" not in result
        assert len(result) > 0


# ── Action Agent Tests ────────────────────────────────────────────────────────

class TestActionAgent:

    def test_refund_action(self):
        from app.action_agent import handle_action
        result = handle_action("refund")
        assert "refund" in result.lower() or "REF" in result

    def test_technical_action(self):
        from app.action_agent import handle_action
        result = handle_action("technical_issue")
        assert "technical" in result.lower() or "TKT" in result

    def test_product_query_no_action(self):
        from app.action_agent import handle_action
        result = handle_action("product_query")
        assert "no backend action" in result.lower()
