"""
Review Agent
-------------
Acts as an automated QA layer before the reply reaches the customer.
Checks the generated response for quality, politeness, and accuracy.

Why a Review Agent?
  LLMs can generate responses that are technically correct but:
    - Too long or too short
    - Impolite or too casual
    - Makes promises not in the knowledge base
    - Misses the customer's core concern

  The Review Agent catches these before the customer sees them.
  If the response is good → returns "APPROVED"
  If not → rewrites and returns the improved version

This mirrors human support workflows where a senior agent
reviews replies before sending.
"""

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate

reviewer_llm = ChatOpenAI(model="gpt-4o", temperature=0)
# temperature=0 — review should be deterministic and consistent

REVIEWER_PROMPT = ChatPromptTemplate.from_template("""
You are a senior customer support quality reviewer.

Review the email response below. Check for:
1. Politeness — is the tone professional and empathetic?
2. Accuracy — does it avoid making up promises or policies?
3. Completeness — does it address the customer's concern?
4. Length — is it concise (under 150 words)?

If ALL criteria are met → respond with exactly: APPROVED

If ANY criteria fail → rewrite the response to fix the issues
and return ONLY the improved response (no explanation, no "APPROVED").

Response to review:
{response}
""")


def review_response(response: str) -> str:
    """
    Reviews the generated reply for quality.

    Args:
        response: Draft reply from Responder Agent

    Returns:
        "APPROVED" if response passes quality check
        Improved response string if it needs fixing

    How main.py uses this:
        reviewed = review_response(reply)
        final = reply if "APPROVED" in reviewed else reviewed
    """
    chain = REVIEWER_PROMPT | reviewer_llm
    result = chain.invoke({"response": response})
    return result.content.strip()
