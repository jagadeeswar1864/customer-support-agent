"""
Main Pipeline Orchestrator
---------------------------
Runs the full customer support agentic workflow:
  Fetch Emails → Classify → Retrieve Context → Generate Reply →
  Review Reply → Trigger Action → Send Reply

Run: python app/main.py
"""

from app.email_ingest import fetch_emails
from app.classifier import classify_email
from app.retriever import load_knowledge_base, retrieve_context
from app.responder import generate_reply
from app.reviewer import review_response
from app.action_agent import handle_action
from app.email_sender import send_email


def run_pipeline():
    """
    Processes all unread support emails end to end.
    Each email goes through all 6 agents in sequence.
    """
    print("=" * 55)
    print("  CUSTOMER SUPPORT AGENT — STARTING PIPELINE")
    print("=" * 55)

    # Step 1: Load knowledge base into FAISS vector store once
    # (loaded once at startup, reused for all emails)
    print("\n[1/7] Loading knowledge base into FAISS...")
    vectorstore = load_knowledge_base()
    print("  Knowledge base ready.")

    # Step 2: Fetch unread emails from inbox
    print("\n[2/7] Fetching unread emails...")
    emails = fetch_emails()
    print(f"  Found {len(emails)} unread email(s)")

    if not emails:
        print("\nNo emails to process. Exiting.")
        return

    # Step 3–7: Process each email through the full pipeline
    for i, email in enumerate(emails, 1):
        print(f"\n{'─'*55}")
        print(f"  Processing email {i}/{len(emails)}")
        print(f"  From    : {email['from']}")
        print(f"  Subject : {email['subject']}")
        print(f"{'─'*55}")

        try:
            # Step 3: Classify email intent
            print("\n[3/7] Classifying intent...")
            category = classify_email(email["body"])
            print(f"  Category: {category}")

            # Step 4: Retrieve relevant knowledge base context
            print("\n[4/7] Retrieving context from knowledge base...")
            context = retrieve_context(vectorstore, email["body"])
            print(f"  Retrieved {len(context)} relevant chunk(s)")

            # Step 5: Generate reply using LLM
            print("\n[5/7] Generating reply...")
            reply = generate_reply(email["body"], context, category)
            print(f"  Reply generated ({len(reply.split())} words)")

            # Step 6: Review reply for quality
            print("\n[6/7] Reviewing reply quality...")
            reviewed_reply = review_response(reply)
            if "APPROVED" in reviewed_reply:
                print("  Review: APPROVED — reply is good as is")
                final_reply = reply
            else:
                print("  Review: IMPROVED — reviewer rewrote the reply")
                final_reply = reviewed_reply

            # Step 7: Trigger category-specific action
            print("\n[7/7] Triggering action...")
            action = handle_action(category)
            print(f"  Action: {action}")

            # Step 8: Send reply to customer
            print("\n  Sending reply...")
            send_email(
                to_address=email["from"],
                subject=f"Re: {email['subject']}",
                body=final_reply
            )
            print(f"  ✓ Reply sent to {email['from']}")

        except Exception as e:
            # Log error but continue processing remaining emails
            print(f"  ✗ Error processing email: {e}")
            continue

    print(f"\n{'='*55}")
    print(f"  Pipeline complete — {len(emails)} email(s) processed")
    print(f"{'='*55}")


if __name__ == "__main__":
    run_pipeline()
