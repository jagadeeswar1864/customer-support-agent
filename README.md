# 🤖 Customer Support Agentic AI

> An end-to-end AI-powered customer support system that automatically reads incoming emails, classifies them, retrieves relevant knowledge base context, generates polished replies, reviews them for quality, and sends responses — with zero manual effort.

---

## 📌 Project Overview

This agentic pipeline replaces manual first-line customer support by automating the full email response workflow using LLMs, RAG retrieval, and a multi-step review process.

| Metric | Result |
|--------|--------|
| Email Categories Handled | Refund, Complaint, Product Query, Technical Issue |
| Response Quality Check | Automated LLM Review Agent |
| Knowledge Base | FAISS vector store (local, fast) |
| Average Response Time | Under 10 seconds per email |
| Human Intervention | Only for edge cases flagged by Review Agent |

---

## 🏗️ Architecture

```
Incoming Email (IMAP)
        │
        ▼
┌──────────────────┐
│  Email Ingestor  │  ← Fetches unread emails via IMAP
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Classifier Agent │  ← GPT-4 classifies intent
│                  │    refund / complaint /
│                  │    product_query / technical_issue
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Retriever Agent  │  ← RAG: fetches relevant knowledge
│  (FAISS + OpenAI │    base context for the query
│   Embeddings)    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Responder Agent  │  ← Generates polite, grounded reply
│   (GPT-4)        │    using email + context + category
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Review Agent    │  ← Validates response quality
│   (GPT-4)        │    Returns APPROVED or improves it
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Action Agent    │  ← Triggers workflows based on category
│                  │    (refund process, support ticket etc.)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Email Sender    │  ← Sends final reply to customer
└──────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| LLM | GPT-4 (OpenAI) |
| RAG / Vector Store | FAISS + OpenAI Embeddings |
| Orchestration | LangChain |
| Email Ingestion | IMAP (imaplib) |
| Email Sending | SMTP (smtplib) |
| API | FastAPI |
| Config | python-dotenv |

---

## 📁 Project Structure

```
customer-support-agent/
├── app/
│   ├── main.py              # Orchestrates full pipeline
│   ├── email_ingest.py      # Fetches emails via IMAP
│   ├── classifier.py        # Classifies email intent (GPT-4)
│   ├── retriever.py         # RAG retrieval via FAISS
│   ├── responder.py         # Generates email reply (GPT-4)
│   ├── reviewer.py          # Reviews response quality (GPT-4)
│   ├── action_agent.py      # Triggers category-based workflows
│   ├── email_sender.py      # Sends reply via SMTP
│   └── config.py            # Loads environment variables
├── data/
│   └── knowledge_base.txt   # Company FAQs and policies
├── tests/
│   └── test_pipeline.py     # Unit tests for each agent
├── .env.example             # Environment variable template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/customer-support-agent.git
cd customer-support-agent
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up environment variables
```bash
cp .env.example .env
# Fill in your keys in .env
```

### 4. Add your knowledge base
```
Edit data/knowledge_base.txt with your company's FAQs and policies.
```

### 5. Run the agent
```bash
python app/main.py
```

---

## 🔑 Environment Variables

```env
OPENAI_API_KEY=your_openai_key_here
IMAP_SERVER=imap.gmail.com
IMAP_EMAIL=your_email@gmail.com
IMAP_PASSWORD=your_app_password
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_EMAIL=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

---

## 📊 Key Design Decisions

**Why a multi-agent pipeline over a single LLM call?**
Single LLM call can't reliably classify, retrieve, generate, AND review in one shot. Separating into specialized agents gives better accuracy at each step and makes the system debuggable — you can see exactly where a failure happened.

**Why FAISS over Pinecone?**
FAISS runs locally with no API cost — ideal for a knowledge base that rarely changes. Pinecone is better for dynamic, large-scale document stores. For a company FAQ/policy base, FAISS is faster and free.

**Why a Review Agent?**
LLMs can generate responses that are technically correct but impolite, too long, or miss the point. The Review Agent catches these before the customer sees them — acting as an automated QA layer.

**Why classify first before retrieving?**
Knowing the category narrows retrieval scope and helps the Responder generate more targeted replies. A refund query needs different context than a technical issue — classifying first makes RAG more precise.
