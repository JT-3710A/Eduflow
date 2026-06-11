# EduFlow API Documentation

Base URL: http://localhost:5000/api

## Quiz

### POST /quiz/generate
Generate quiz questions for a topic.

**Request body:**
`json
{ "topic": "Machine Learning", "num_questions": 5 }
`

**Response:**
`json
{ "quiz": "Q1: What is supervised learning?..." }
`

---

## Search

### GET /search/?q={query}
Semantic search over uploaded documents.

**Response:**
`json
{ "results": [0, 3, 7], "query": "neural networks" }
`

---

## Gap Analysis

### POST /gap/analyze
Identify knowledge gaps from quiz results.

**Request body:**
`json
{ "quiz_results": [{"topic": "Math", "score": 0.4}] }
`

**Response:**
`json
{ "weak_topics": ["Math"], "strong_topics": [], "weak_count": 1, "total": 1 }
`

---

## Documents

### POST /documents/upload
Upload a document file (PDF, TXT, DOCX, MD).

### GET /documents/list
List all uploaded documents.
