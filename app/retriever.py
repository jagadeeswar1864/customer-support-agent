"""
Retriever Agent
----------------
Loads the company knowledge base into FAISS and retrieves
the most relevant context for each customer query.

Why FAISS over Pinecone here?
  Knowledge base is small and rarely changes (company FAQs, policies).
  FAISS runs locally — no API cost, no network latency.
  For a dynamic, large-scale doc store → use Pinecone (like in IDA project).

How RAG works here:
  1. Knowledge base text → split into chunks → embed with OpenAI
  2. Customer email → embed → find closest matching chunks
  3. Top 3 chunks passed to Responder as context
"""

from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from typing import List
import os

KNOWLEDGE_BASE_PATH = os.path.join(
    os.path.dirname(__file__), "..", "data", "knowledge_base.txt"
)
TOP_K = 3   # number of relevant chunks to retrieve per query


def load_knowledge_base() -> FAISS:
    """
    Reads knowledge_base.txt, splits into chunks, embeds them,
    and loads into FAISS vector store.

    Called ONCE at startup — reused for all emails.
    """
    with open(KNOWLEDGE_BASE_PATH, "r") as f:
        raw_text = f.read()

    # Split into chunks — knowledge base entries are short
    # so chunk size is smaller than document RAG
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=200,
        chunk_overlap=20,
        separators=["\n\n", "\n", ". "]
    )
    chunks = splitter.split_text(raw_text)

    print(f"  Loaded {len(chunks)} knowledge base chunks")

    # Embed and store in FAISS
    embeddings = OpenAIEmbeddings(model="text-embedding-ada-002")
    vectorstore = FAISS.from_texts(chunks, embeddings)

    return vectorstore


def retrieve_context(vectorstore: FAISS, query: str) -> List[str]:
    """
    Retrieves the top-k most relevant knowledge base entries
    for a given customer email query.

    Args:
        vectorstore : Loaded FAISS index
        query       : Customer email body

    Returns:
        List of relevant text chunks to pass to Responder

    Example:
        Query:   "I want to return my order"
        Returns: ["Refunds are processed within 5 business days...",
                  "To initiate a refund, contact support@..."]
    """
    docs = vectorstore.similarity_search(query, k=TOP_K)
    return [doc.page_content for doc in docs]
