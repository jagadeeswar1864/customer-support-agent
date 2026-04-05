"""
Action Agent
-------------
Triggers backend workflows based on the classified email category.
Runs in parallel with email sending — fires and forgets.

In production this would integrate with:
  - Refund system (Stripe, Razorpay API)
  - Ticketing system (Jira, Zendesk, Freshdesk)
  - CRM (Salesforce, HubSpot)
  - Escalation system (PagerDuty for critical issues)

Currently implemented as stubs — replace with real API calls
based on your company's tooling.
"""

from datetime import datetime


def handle_action(category: str) -> str:
    """
    Triggers the appropriate backend action for the email category.

    Args:
        category: Classified email intent from Classifier Agent

    Returns:
        Action status message for logging

    Example:
        Input:  "refund"
        Output: "Refund workflow triggered — ticket #REF-20260403-1423"
    """
    timestamp = datetime.now().strftime("%Y%m%d-%H%M")

    if category == "refund":
        ticket_id = f"REF-{timestamp}"
        # TODO: Call refund API here
        # refund_api.create_request(ticket_id)
        return f"Refund workflow triggered — ticket {ticket_id}"

    elif category == "complaint":
        ticket_id = f"CMP-{timestamp}"
        # TODO: Create priority complaint ticket in Zendesk/Jira
        # zendesk.create_ticket(ticket_id, priority="high")
        return f"Complaint logged — priority ticket {ticket_id} created"

    elif category == "technical_issue":
        ticket_id = f"TKT-{timestamp}"
        # TODO: Create engineering ticket in Jira
        # jira.create_issue(ticket_id, team="engineering")
        return f"Technical ticket {ticket_id} assigned to engineering team"

    elif category == "product_query":
        # No backend action needed — just an informational reply
        return "Product query — no backend action required"

    else:
        # Log unrecognized categories for manual review
        return f"Category '{category}' logged for manual review"
