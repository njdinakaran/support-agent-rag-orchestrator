# 📘 Support Agent — RAG-Based Ticket Triage System

## 🏁 Hackathon Project

This project was built as part of the **HackerRank Orchestrate Hackathon (May 2026)**.

Official hackathon repository:
[https://github.com/interviewstreet/hackerrank-orchestrate-may26](https://github.com/interviewstreet/hackerrank-orchestrate-may26)

---

## 📌 Overview

This system is a terminal-based AI support agent that processes and triages real-world support tickets across multiple platforms:

* HackerRank
* Claude
* Visa

It generates structured responses using a hybrid AI architecture combining:

* Retrieval-Augmented Generation (RAG)
* Embedding-based semantic search
* Rule-based classification + safety detection
* Gemini 2.5 Flash for response generation
* Structured logging for full decision traceability

---

## 🧠 Data Pipeline (Offline Preparation)

Before the agent runs at inference time, the following preprocessing pipeline is executed:

### 1. Data Preprocessing

* Raw support articles are cleaned (remove markdown noise, headers, and metadata)
* Related articles are extracted and optionally retained for context expansion
* Structured JSON format is created for each document

### 2. Chunking Strategy

* Documents are split into semantically meaningful chunks
* Chunk size is controlled to stay within model token limits
* Each chunk preserves context (title + body + related metadata)

### 3. Embedding Generation

* Each chunk is converted into vector embeddings using a foundation model
* Embeddings are stored in `data/embeddings/embeddings.json`
* This enables fast semantic retrieval during inference

### 4. Retrieval Preparation

* Embeddings are indexed for cosine similarity search
* Ensures relevant context is retrieved for each incoming ticket

---

## 🧠 Key Idea

The goal was not just to build an LLM wrapper, but to design a **reliable decision system under constraints**:

* Avoid hallucinated responses
* Escalate risky or ambiguous tickets
* Ensure grounded answers using provided corpus only
* Maintain full transparency through logs

---

## ⚙️ System Architecture

```
Support Ticket
      ↓
Preprocessing (CSV ingestion)
      ↓
Rule-based Classification (intent + safety detection)
      ↓
Embedding-based Retrieval (RAG)
      ↓
Confidence Scoring
      ↓
Gemini 2.5 Flash Response Generation
      ↓
Escalation Decision Engine
      ↓
Structured Output CSV
      ↓
Logging (full execution trace)
```

---

## 🔐 Safety & Escalation Logic

The system includes a safety-first layer that escalates tickets when:

* Identity / access / security risks are detected
* Requests involve refunds, hacking, or deletion
* Retrieval confidence is low
* Query is ambiguous or out-of-scope

This ensures the system avoids unsafe or hallucinated responses.

---

## 📦 Key Components

### 1. Classification Layer

* bug → broken functionality
* product_issue → usage confusion
* feature_request → new capability request
* invalid → out-of-scope request

---

### 2. Retrieval (RAG)

* Uses precomputed embeddings
* Performs semantic similarity search over support corpus
* Grounds responses in real documentation

---

### 3. Response Generation

* Model: Gemini 2.5 Flash
* Input: ticket + retrieved context
* Output: concise support response

---

### 4. Logging System

All execution traces are stored in:

```
data/logs/log.txt
```

Logs include:

* ticket processing steps
* classification results
* retrieval confidence
* final decision (replied / escalated)

---

## 📁 Project Structure

```
code/
├── main.py
├── logger.py
├── agent.py (optional modular logic)

data/
├── embeddings/
├── logs/

support_tickets/
├── support_tickets.csv
├── output.csv
```

---

## 🚀 Setup Instructions

### 1. Install dependencies

```bash
pip install google-genai python-dotenv numpy pandas
```

---

### 2. Add environment variables

Create a `.env` file:

```
GEMINI_API_KEY=your_api_key_here
```

---

### 3. Run the project

```bash
cd code
python main.py
```

---

## 📊 Output Format

The system generates:

```
support_tickets/output.csv
```

Columns:

* issue
* subject
* company
* response
* product_area
* status
* request_type
* justification

---

## 🧪 Design Decisions

### Why hybrid (rules + LLM)?

* Rules ensure safety and determinism
* LLM ensures natural language responses

---

### Why RAG?

* Prevents hallucination
* Grounds responses in provided corpus
* Improves consistency across domains

---

### Why logging?

* Required for debugging and evaluation
* Provides full decision traceability
* Improves transparency during AI judge review

---

## ⚠️ Limitations

* Simple embedding similarity (no reranking)
* Fixed escalation thresholds
* No long-term memory across tickets

---

## 📈 Future Improvements

* Add vector DB (FAISS / Pinecone)
* Improve retrieval with reranking model
* Dynamic confidence calibration
* Better multilingual support
* Fine-tuned classification model

---

## 🏁 Summary

This system demonstrates a production-style approach to building LLM-powered agents by focusing on:

* Safety-first escalation design
* Grounded RAG-based responses
* Transparent decision logging
* Deterministic + LLM hybrid architecture

Built under tight hackathon constraints as a system design challenge rather than just an LLM integration exercise.
