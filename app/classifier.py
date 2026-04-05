"""
Classifier Agent
-----------------
Reads the customer email and classifies it into one of five categories.

Why classify first?
  Knowing the intent before retrieval makes RAG more precise.
  A refund query needs different knowledge base context than a technical issue.
  Classification also triggers the right downstream action (refund workflow,
  support ticket, etc.)

Categories:
  refund          → customer wants money back
  complaint       → customer is unhappy about something
  product_query   → question about product features or pricing
  technical_issue → something is broken or not working
  other           → anything that doesn't fit above
"""

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate

# gpt-4o-mini for classification — fast and cheap, task is simple
classifier_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

CLASSIFIER_PROMPT = ChatPromptTemplate.from_template("""
You are a customer support classifier.

Read the customer email below and classify it into EXACTLY ONE of these categories:
- refund
- complaint
- product_query
- technical_issue
- other

Rules:
- Return ONLY the category name, nothing else
- No explanation, no punctuation, just the category word

Customer Email:
{email_text}

Category:
""")


def classify_email(email_text: str) -> str:
    """
    Classifies a customer email into a support category.

    Args:
        email_text: Raw email body text

    Returns:
        One of: "refund", "complaint", "product_query",
                "technical_issue", "other"

    Example:
        Input:  "I want to return my order and get my money back"
        Output: "refund"
    """
    valid_categories = {
        "refund", "complaint", "product_query", "technical_issue", "other"
    }

    chain = CLASSIFIER_PROMPT | classifier_llm
    result = chain.invoke({"email_text": email_text})
    category = result.content.strip().lower()

    # Fallback if LLM returns unexpected output
    if category not in valid_categories:
        category = "other"

    return category
