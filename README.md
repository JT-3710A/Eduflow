# 🎓 EduFlow - AI Study Companion

An AI-powered study companion that helps students learn smarter using **RAG (Retrieval Augmented Generation)** and **Agent Orchestration** architecture.

> 🚧 **Status:** Demo Project - Actively in development

---

## 🔥 Features

- 📄 **Document Upload** - Upload PDF/TXT study materials
- 💬 **AI Tutor (Chat Agent)** - Ask questions, get answers from YOUR documents using RAG
- 📝 **Quiz Generator (Quiz Agent)** - AI-generated MCQ questions from your study material
- ✅ **Instant Feedback** - Get immediate evaluation on quiz answers
- 🔍 **Gap Analysis** *(Work in Progress)* - Identify weak topics with personalized suggestions

---

## 🤖 Architecture - Agent Orchestration

EduFlow uses specialized AI agents coordinated by a central orchestrator:

```
┌─────────────────────────────────────────┐
│           Central Orchestrator           │
│              (app.py)                    │
└───────────────┬───────────────────────────┘
                 │
     ┌───────────┼───────────┐
     │           │           │
┌────▼────┐ ┌────▼────┐ ┌────▼────┐
│  Chat   │ │  Quiz   │ │   Gap   │
│  Agent  │ │  Agent  │ │  Agent  │
└────┬────┘ └────┬────┘ └────┬────┘
     │           │           │
     └───────────┼───────────┘
                 │
        ┌────────▼────────┐
        │  Knowledge Base  │
        │  (FAISS + HF)    │
        └────────┬────────┘
                 │
        ┌────────▼────────┐
        │   Local LLM      │
        │  (LM Studio)     │
        └──────────────────┘
```

### How it works:

1. **Knowledge Base** (Core Component)
   - Chunks documents (700 chars, 100 overlap)
   - Creates embeddings using HuggingFace (`all-MiniLM-L6-v2`)
   - Stores vectors in FAISS index
   - Provides semantic search to all agents

2. **Chat Agent**
   - Receives user query
   - Searches Knowledge Base via FAISS similarity search
   - Sends context + query to LLM
   - Returns answer based ONLY on uploaded documents

3. **Quiz Agent**
   - Searches Knowledge Base for topic context
   - LLM generates MCQ question with 4 options
   - Evaluates user's answer
   - Saves result to progress database

4. **Gap Detector Agent** *(Coming Soon)*
   - Analyzes quiz performance from progress database
   - Identifies topics with accuracy below threshold
   - Generates personalized improvement suggestions

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Flask |
| Frontend | React.js |
| AI Framework | LangChain |
| Vector Store | FAISS |
| Embeddings | HuggingFace (`all-MiniLM-L6-v2`) |
| LLM | Local model via LM Studio |
| Database | JSON file storage |
| Pattern | RAG + Agent Orchestration + ReAct |

---

## 📂 Project Structure

```
EduFlow/
├── backend/
│   ├── models/          # KnowledgeBase, LLM, Database
│   ├── services/        # Chat, Quiz, Gap services
│   ├── routes/          # API endpoints
│   ├── app.py           # Main Flask app (orchestrator)
│   └── config.py        # Configuration
│
├── frontend/
│   └── src/
│       ├── components/  # React components
│       ├── services/    # API client
│       └── styles/      # CSS files
│
├── docs/                 # Documentation
├── tests/                # Unit tests
└── requirements.txt      # Python dependencies
```

---

## ⚙️ Setup Instructions

### Prerequisites
- Python 3.10+
- Node.js 18+
- [LM Studio](https://lmstudio.ai/) installed

### 1. LM Studio Setup
```
1. Download and open LM Studio
2. Download an instruct model (e.g., mistral-7b-instruct)
3. Load the model
4. Start local server on port 1234
```

### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt
```

Create `.env` file (copy from `.env.example`) and update:
```
LM_STUDIO_URL=http://YOUR_LOCAL_IP:1234/v1
LM_STUDIO_MODEL=your-model-name
```

Run the server:
```bash
python app.py
```
Backend runs at: `http://localhost:8000`

### 3. Frontend Setup
```bash
cd frontend
npm install
npm start
```
Frontend runs at: `http://localhost:3000`

---

## 🧠 Key Design Decisions

- **Single LLM instance** shared across all agents (efficient memory usage)
- **Local LLM** instead of cloud APIs (privacy + zero cost)
- **FAISS** for fast, offline vector similarity search
- **Separation of concerns** - each agent handles one responsibility
- **JSON storage** for simplicity (no database server required)

---

## 🚧 Roadmap / Coming Soon

- [ ] Gap Detection Agent with personalized suggestions
- [ ] Performance Dashboard with progress charts
- [ ] Voice Interaction Agent (voice Q&A and voice quizzes)
- [ ] Spaced Repetition System for smart quiz scheduling
- [ ] Multiple document support
- [ ] User authentication
- [ ] Frontend UI/UX improvements + dark mode
- [ ] Cloud deployment

---

## 📚 What This Project Demonstrates

- Building RAG systems from scratch
- Multi-agent orchestration patterns
- Vector databases & embeddings
- LangChain + ReAct agent pattern
- Full-stack AI application development
- Local LLM integration

---

## 🤝 Contributing

This is a learning/demo project. Feedback, suggestions, and collaboration are welcome! Feel free to open an issue or pull request.

---

## ⭐ Show Your Support

If you find this project useful or interesting, give it a star!