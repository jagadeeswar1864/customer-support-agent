"""
Responder Agent
----------------
Generates a professional, polite customer support reply
using the email content, retrieved knowledge base context,
and the classified category.

Why use context + category together?
  Context gives the factual information to answer correctly.
  Category tells the tone and urgency — a complaint needs
  more empathy than a product query.

Key rule: Answer ONLY from what's in the knowledge base context.
If the answer isn't there, say support will follow up.
Never make up policies or promises.
"""

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from typing import List

responder_llm = ChatOpenAI(model="gpt-4o", temperature=0.3)
# temperature=0.3 — slight creativity for natural tone,
# but not so high that it invents information

CATEGORY_TONE = {
    "refund": "empathetic and reassuring — acknowledge their frustration, confirm the refund process clearly",
    "complaint": "highly empathetic and apologetic — validate their experience, take ownership",
    "product_query": "helpful and informative — answer clearly and concisely",
    "technical_issue": "calm and solution-focused — acknowledge the issue, provide clear next steps",
    "other": "friendly and professional — acknowledge their message, offer to help further"
}

RESPONDER_PROMPT = ChatPromptTemplate.from_template("""
You are a professional customer support representative.

Respond to the customer email below. Use ONLY the information from
the knowledge base context provided. If the answer is not in the context,
tell the customer that a support specialist will follow up within 24 hours.

Tone: {tone}

─────────────────────────────
KNOWLEDGE BASE CONTEXT:
{context}
─────────────────────────────

CUSTOMER EMAIL:
{email_text}
─────────────────────────────

Write a reply that is:
- Polite and professional
- Under 150 words
- Addresses the customer's specific concern
- Ends with a helpful closing line

Reply:
""")


def generate_reply(email_text: str, context: List[str], category: str) -> str:
    """
    Generates a grounded customer support reply.

    Args:
        email_text : Customer's original email body
        context    : Relevant knowledge base chunks from Retriever
        category   : Classified intent from Classifier

    Returns:
        Draft reply string (goes to Review Agent next)
    """
    # Get the right tone for this category
    tone = CATEGORY_TONE.get(category, CATEGORY_TONE["other"])

    # Format context chunks into readable block
    context_block = "\n".join(f"- {chunk}" for chunk in context)

    chain = RESPONDER_PROMPT | responder_llm
    result = chain.invoke({
        "email_text": email_text,
        "context": context_block,
        "tone": tone
    })

    return result.content.strip()
