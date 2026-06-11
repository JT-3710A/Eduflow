# EduFlow Multi-Notebook System — Full Code Walkthrough

> **Goal of this document**: Understand *every file*, *why* it was written the way it was,
> and *how all pieces connect*. Not just what the code does — but the reasoning behind each decision.

---

## The Big Picture First

Before reading any file, understand the **data flow**:

```
Browser (React)
    │
    │  HTTP request (Axios)  e.g. POST /api/chat  { message, notebook_id }
    ▼
Flask Backend (app.py)
    │
    │  get_notebook_services(notebook_id)
    ▼
Per-Notebook Services Cache (_notebook_instances dict)
    │
    ├── KnowledgeBase  →  reads FAISS index from  notebooks/<id>/faiss_index/
    ├── ProgressDatabase  →  reads JSON from     notebooks/<id>/progress.json
    ├── ChatService    →  uses KB + LLM
    ├── QuizService    →  uses KB + LLM + DB
    └── GapService     →  uses KB + LLM + DB
```

**The key insight**: Each notebook gets its OWN set of all services and databases.
They never share data. That's the entire point of the multi-notebook system.

---

## Part 1 — BACKEND FILES

---

### FILE 1: `backend/config.py`
**Path**: [config.py](file:///e:/Modified%20Eduflow/backend/config.py)

#### What it is
A single Python class that holds ALL configuration values for the entire app.

#### Key Code
```python
class Config:
    LM_STUDIO_BASE_URL = os.getenv("LM_STUDIO_URL", "http://192.168.1.66:1234/v1")
    FAISS_INDEX_PATH   = os.path.join(BASE_DIR, "faiss_index")
    EMBEDDING_MODEL    = "sentence-transformers/all-MiniLM-L6-v2"
    FLASK_PORT         = 8000
    CORS_ORIGINS       = "http://localhost:3000"
```

#### Why this pattern?
- **Without config.py**: You'd have `"http://192.168.1.66:1234/v1"` written in 4-5 different files.
  If the IP changes, you'd have to hunt down every file.
- **With config.py**: Change ONE line → updates the whole project.
- `os.getenv("LM_STUDIO_URL", "default")` means: check if an environment variable exists first,
  fall back to the hardcoded default. This is standard 12-factor app practice.

#### What it does NOT do
`config.py` never changes at runtime. It's read-only. It's just a lookup table.

---

### FILE 2: `backend/models/notebook_manager.py`
**Path**: [notebook_manager.py](file:///e:/Modified%20Eduflow/backend/models/notebook_manager.py)

#### What it is
The "database" for notebook metadata. It knows about every notebook that exists — their names,
IDs, and where their data lives on disk.

#### Key Code: The `__init__` and `_load`
```python
NOTEBOOKS_BASE_DIR = os.path.join(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")),
    "notebooks"
)
```
**Breaking this down**:
- `__file__` = the current file = `e:\Modified Eduflow\backend\models\notebook_manager.py`
- `os.path.dirname(__file__)` = `e:\Modified Eduflow\backend\models\`
- `"..", ".."` = go up 2 levels = `e:\Modified Eduflow\`
- `"notebooks"` = append folder = `e:\Modified Eduflow\notebooks\`

This is called a **relative path anchor** — the code always finds its directory no matter
where you run it from. This is why we use `os.path.abspath` instead of hardcoding `e:\`.

#### Key Code: Path helpers
```python
def get_faiss_path(self, notebook_id):
    return os.path.join(NOTEBOOKS_BASE_DIR, notebook_id, "faiss_index")

def get_documents_path(self, notebook_id):
    return os.path.join(NOTEBOOKS_BASE_DIR, notebook_id, "documents")

def get_progress_path(self, notebook_id):
    return os.path.join(NOTEBOOKS_BASE_DIR, notebook_id, "progress.json")
```
**Why these helpers exist**: Instead of every other file computing `notebooks/<id>/faiss_index`
by hand (and making typos), they call `notebook_manager.get_faiss_path(id)`. One source of truth.

#### Key Code: Storage format
The notebook list is stored as a plain JSON file:
```json
[
  {
    "id": "a1b2c3d4",
    "name": "Biology Chapter 5",
    "created_at": "2026-06-08T10:00:00",
    "document_count": 2
  }
]
```
**Why JSON and not a real database?** This is a local study app. JSON is portable, human-readable,
no setup required. SQLite would be overkill here.

#### Key Code: `create_notebook`
```python
def create_notebook(self, name):
    notebook_id = str(uuid.uuid4())[:8]   # 8-char unique ID like "a1b2c3d4"
    notebook = { 'id': notebook_id, 'name': name, ... }
    Path(self.get_faiss_path(notebook_id)).mkdir(parents=True, exist_ok=True)
    Path(self.get_documents_path(notebook_id)).mkdir(parents=True, exist_ok=True)
    self.notebooks.append(notebook)
    self._save()
    return notebook
```
**What happens step by step**:
1. Generate a random 8-char ID (uuid4 = universally unique, collision probability is astronomically low)
2. Create the physical folders on disk immediately
3. Add to the in-memory list
4. Write the JSON file to disk
5. Return the new notebook dict so the caller can use it right away

#### Key Code: Singleton
```python
notebook_manager = NotebookManager()  # ← this line is at the bottom
```
The class is instantiated **once** at import time. Every file that does
`from models.notebook_manager import notebook_manager` gets the **same object**.
This is the **Singleton pattern** — one instance shared across the whole app.

---

### FILE 3: `backend/routes/notebook_routes.py`
**Path**: [notebook_routes.py](file:///e:/Modified Eduflow/backend/routes/notebook_routes.py)

#### What it is
The HTTP API layer for notebook operations. It handles the HTTP details
(parsing JSON, returning status codes) and delegates logic to `notebook_manager`.

#### Key Code: Blueprint
```python
notebook_bp = Blueprint('notebooks', __name__, url_prefix='/api/notebooks')
```
**What is a Blueprint?** Think of it as a mini Flask app. You define routes on it,
then "register" it with the main app. This lets you split routes across multiple files.

- `'notebooks'` = internal name for this blueprint
- `url_prefix='/api/notebooks'` = all routes in this file are automatically prefixed

So `@notebook_bp.route('')` becomes `/api/notebooks`
And `@notebook_bp.route('/<notebook_id>')` becomes `/api/notebooks/<notebook_id>`

#### Key Code: HTTP verbs on same URL
```python
@notebook_bp.route('', methods=['GET'])   # GET  /api/notebooks → list all
def list_notebooks(): ...

@notebook_bp.route('', methods=['POST'])  # POST /api/notebooks → create new
def create_notebook(): ...
```
**REST principle**: Same URL, different HTTP method = different action.
This is standard REST API design — `GET` reads, `POST` creates, `DELETE` removes.

#### Key Code: Cache eviction on delete
```python
def delete_notebook(notebook_id):
    try:
        from app import _notebook_instances
        if notebook_id in _notebook_instances:
            del _notebook_instances[notebook_id]
    except Exception:
        pass
    notebook_manager.delete_notebook(notebook_id)
```
**Why the cache eviction?** When a notebook is deleted, its services (KnowledgeBase, etc.)
are still sitting in RAM in `_notebook_instances`. If we delete the files but don't clear the
cache, the old in-memory FAISS data would still be returned. We must evict the cache entry first.

The `try/except: pass` is intentional — if for some reason the import fails, we still proceed
with the deletion. Never let cache cleanup crash the actual delete.

---

### FILE 4: `backend/app.py`
**Path**: [app.py](file:///e:/Modified%20Eduflow/backend/app.py)

#### What it is
The **heart** of the backend. It creates the Flask app, connects all pieces,
and houses the most important new function: `get_notebook_services()`.

#### Key Code: Shared LLM
```python
llm = LMStudioModel(
    base_url=Config.LM_STUDIO_BASE_URL,
    ...
)
```
**Why is LLM shared and not per-notebook?** The LLM (LM Studio) is a remote server.
It doesn't store any notebook data — it's stateless. There's no reason to create
a separate LLM connection per notebook. All notebooks use the same AI model.

#### Key Code: The Cache Dict
```python
_notebook_instances = {}
```
**What this stores**:
```python
{
  "a1b2c3d4": {
    "knowledge_base": KnowledgeBase(...),
    "progress_database": ProgressDatabase(...),
    "chat_service": ChatService(...),
    "quiz_service": QuizService(...),
    "gap_service": GapService(...)
  },
  "b5c6d7e8": {
    ...  # completely separate objects for a different notebook
  }
}
```
This dict lives in RAM for the entire lifetime of the Flask server process.

#### Key Code: `get_notebook_services` — The Most Important Function
```python
def get_notebook_services(notebook_id: str) -> dict | None:
    if notebook_id not in _notebook_instances:           # 1. Check cache
        nb = notebook_manager.get_notebook(notebook_id)
        if not nb:
            return None                                  # 2. Notebook doesn't exist? Return None

        kb = KnowledgeBase(                              # 3. Create KB pointing to this notebook's folder
            index_path=notebook_manager.get_faiss_path(notebook_id),
            model_name=Config.EMBEDDING_MODEL
        )
        db = ProgressDatabase(                           # 4. Create DB pointing to this notebook's file
            db_path=notebook_manager.get_progress_path(notebook_id)
        )
        _notebook_instances[notebook_id] = {             # 5. Store in cache
            'knowledge_base': kb,
            'progress_database': db,
            'chat_service': ChatService(knowledge_base=kb, llm=llm),
            'quiz_service': QuizService(knowledge_base=kb, llm=llm, progress_database=db),
            'gap_service': GapService(knowledge_base=kb, llm=llm, progress_database=db),
        }

    return _notebook_instances[notebook_id]              # 6. Return from cache
```

**This is the Lazy Initialization pattern:**
- Services are NOT created at startup for every notebook.
- They're created the FIRST TIME you access a notebook, then cached.
- Second request to the same notebook = instant (from cache, no disk I/O).

**Why pass `kb` and `db` into the services?**
Each service (ChatService, QuizService, GapService) needs a knowledge base and database.
By passing the notebook-specific `kb` and `db`, those services automatically work with
the right notebook's data. The services themselves don't need to know about notebooks at all.

#### Key Code: `/api/chat` endpoint
```python
@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json()
    notebook_id = data.get('notebook_id')      # ← new field
    message     = data.get('message')

    services = get_notebook_services(notebook_id)
    if not services:
        return jsonify({"success": False, "message": "Notebook not found"}), 404

    result = services['chat_service'].chat(user_message=message, ...)
    return jsonify(result), 200
```
Before: chat used a global `chat_service`.  
After: chat gets the notebook-specific `chat_service` from the cache.
The `chat_service` object inside the cache already points to the right FAISS index.

---

### FILE 5: `backend/routes/documents_routes.py`
**Path**: [documents_routes.py](file:///e:/Modified Eduflow/backend/routes/documents_routes.py)

#### What it is
Handles file upload, status checking, and resetting — all scoped to a specific notebook.

#### Key Code: `upload_document`
```python
notebook_id = request.form.get('notebook_id')   # ← from FormData, not JSON
```
**Why `request.form` instead of `request.get_json()`?**
File uploads use `multipart/form-data` format, not JSON. Regular text fields in a multipart
form are accessed via `request.form`, and the file itself via `request.files`.

```python
upload_folder = notebook_manager.get_documents_path(notebook_id)
os.makedirs(upload_folder, exist_ok=True)
file_path = os.path.join(upload_folder, filename)
file.save(file_path)
```
The file is saved to `notebooks/<id>/documents/` — not the global documents folder.

```python
services = get_notebook_services(notebook_id)
result = services['knowledge_base'].add_documents(file_path)
```
The document is indexed into THIS notebook's FAISS index specifically.
`services['knowledge_base']` points to `notebooks/<id>/faiss_index/`.

#### Key Code: `reset_knowledge_base`
```python
from app import _notebook_instances     # ← import the cache directly

if notebook_id in _notebook_instances:
    _notebook_instances[notebook_id]['knowledge_base'].vectorstore = None
    _notebook_instances[notebook_id]['knowledge_base'].retriever = None
```
**Why set vectorstore to None instead of deleting the cache entry?**
We need to clear the in-memory FAISS data but keep the service objects alive.
If we deleted the whole cache entry, the next request would recreate all services from scratch,
which could cause issues if the FAISS directories don't exist yet (they were just wiped).
Resetting only the vectorstore is safer — the KnowledgeBase object remains, just empty.

---

### FILE 6 & 7: `backend/routes/quiz_routes.py` and `gap_routes.py`
**Paths**: [quiz_routes.py](file:///e:/Modified Eduflow/backend/routes/quiz_routes.py) | [gap_routes.py](file:///e:/Modified Eduflow/backend/routes/gap_routes.py)

#### The Pattern (identical in both)
```python
# For POST routes (JSON body):
notebook_id = data.get('notebook_id')

# For GET routes (URL query params):
notebook_id = request.args.get('notebook_id')

# Then always:
services = get_notebook_services(notebook_id)
if not services:
    return jsonify({"success": False, "message": "Notebook not found"}), 404

result = services['quiz_service'].generate_quiz(...)
```

**Why `request.args` for GET?**
GET requests can't have a body (by HTTP convention). Data is passed in the URL:
`/api/quiz/history?notebook_id=a1b2c3d4`
`request.args` reads those `?key=value` pairs.

**The key understanding**: The route files are just **thin HTTP adapters**.
They extract data from the request, call the right service method, and wrap the result in JSON.
All actual logic lives in the service layer (`chat_services.py`, `quiz_service.py`, etc.).

---

## Part 2 — FRONTEND FILES

---

### FILE 8: `frontend/src/services/api.js`
**Path**: [api.js](file:///e:/Modified Eduflow/frontend/src/services/api.js)

#### What it is
The single file that handles ALL communication between React and Flask.
Think of it as the frontend's "phone book" — every API call is defined here.

#### Key Code: Axios Client
```javascript
const apiClient = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: { 'Content-Type': 'application/json' },
});
```
**Why a shared client?** You configure it once (base URL, headers, interceptors) and every
call inherits those settings. You don't repeat `'http://localhost:8000/api'` everywhere.

#### Key Code: Interceptor
```javascript
apiClient.interceptors.response.use(
  res => res,                                        // Success: pass through
  err => {
    console.error('API Error:', err.response?.data); // Failure: log and re-throw
    return Promise.reject(err);
  }
);
```
An interceptor "intercepts" every response. On error, it logs it. Then it re-throws
so the calling component's `catch` block still fires. This is centralized error logging.

#### Key Code: Notebook CRUD
```javascript
getNotebooks: () =>
  apiClient.get('/notebooks').then(r => r.data.notebooks),

createNotebook: (name) =>
  apiClient.post('/notebooks', { name }).then(r => r.data.notebook),

deleteNotebook: (id) =>
  apiClient.delete(`/notebooks/${id}`).then(r => r.data),
```
**The `.then(r => r.data.notebooks)` pattern**: Axios wraps responses in `{ data, status, headers, ... }`.
We use `.then()` to immediately extract only the data we care about, so callers get a clean result.

#### Key Code: notebookId threading
```javascript
// BEFORE (global):
chat: (message) =>
  apiClient.post('/chat', { message })

// AFTER (per-notebook):
chat: (message, notebookId) =>
  apiClient.post('/chat', { message, notebook_id: notebookId })
```
The `notebook_id` field is added to every request body/params. The backend uses this to route
to the right notebook's services. This is the frontend's half of the notebook scoping contract.

---

### FILE 9: `frontend/src/pages/HomePage.jsx`
**Path**: [HomePage.jsx](file:///e:/Modified Eduflow/frontend/src/pages/HomePage.jsx)

#### What it is
The landing page. It shows all notebooks in a grid, lets you create new ones, and navigate
into a specific notebook. Like the Google NotebookLM home page.

#### Key Code: useEffect for loading
```javascript
useEffect(() => { fetchNotebooks(); }, []);
```
- `useEffect` runs after the component renders to the screen.
- The empty `[]` dependency array means "run once on mount" (equivalent to `componentDidMount`).
- We fetch notebooks immediately when the page loads.

#### Key Code: Navigate on create
```javascript
const handleCreate = async (e) => {
  const nb = await api.createNotebook(newName.trim());
  navigate(`/notebook/${nb.id}`);   // ← immediately open the new notebook
};
```
After creating, we automatically go into the new notebook. The user doesn't have to click again.
`navigate` is from `react-router-dom` — it changes the URL without a page reload.

#### Key Code: stopPropagation
```javascript
const handleDelete = async (e, id) => {
  e.stopPropagation();   // ← crucial!
  ...
};

<div onClick={() => navigate(`/notebook/${nb.id}`)}>   {/* opens notebook */}
  <button onClick={e => handleDelete(e, nb.id)}>        {/* deletes notebook */}
```
**Why stopPropagation?** The delete button is INSIDE the card div. When you click the button,
the click event "bubbles up" to the card div — which would open the notebook AND delete it.
`stopPropagation()` stops the event from bubbling up. Only the button's handler fires.

---

### FILE 10: `frontend/src/App.jsx`
**Path**: [App.jsx](file:///e:/Modified Eduflow/frontend/src/App.jsx)

#### Key Code: Two Routes
```jsx
<Route path="/"                     element={<HomePage />} />
<Route path="/notebook/:notebookId" element={<Layout />} />
```
**How `:notebookId` works**: The colon makes it a URL parameter.
- URL `/notebook/a1b2c3d4` → `:notebookId` = `"a1b2c3d4"`
- URL `/notebook/b5c6d7e8` → `:notebookId` = `"b5c6d7e8"`

Any component inside this route can call `useParams()` to get the value.

---

### FILE 11: `frontend/src/components/layout/Layout.jsx`
**Path**: [Layout.jsx](file:///e:/Modified Eduflow/frontend/src/components/layout/Layout.jsx)

#### Key Code
```jsx
const Layout = () => {
  const { notebookId } = useParams();   // ← extract from URL
  return (
    <div className="app-shell">
      <SourcesPanel notebookId={notebookId} />   {/* ← pass as prop */}
      <WorkspacePanel notebookId={notebookId} /> {/* ← pass as prop */}
    </div>
  );
};
```

**The Prop Drilling pattern**: Layout gets `notebookId` from the URL, then passes it
down to children as props. This is the simplest way to share data in React.

**Why not use Context?** For a 3-level tree (Layout → Panel → View), prop drilling is fine.
Context would add complexity without benefit here.

---

### FILE 12: `frontend/src/components/layout/SourcesPanel.jsx`
**Path**: [SourcesPanel.jsx](file:///e:/Modified Eduflow/frontend/src/components/layout/SourcesPanel.jsx)

#### Key Code: Accept and use notebookId prop
```jsx
const SourcesPanel = ({ notebookId }) => {       // ← destructured from props
  useEffect(() => {
    if (!notebookId) return;
    fetchNotebook();
    fetchDocuments();
  }, [notebookId]);                               // ← re-run when notebook changes
```
**Why `[notebookId]` in useEffect dependency array?** If the user navigates from
`/notebook/a1b2c3` to `/notebook/b5c6d7`, React re-renders `SourcesPanel` with the new
prop. The `useEffect` with `[notebookId]` detects the change and re-fetches data.
With `[]` it would only run once and show stale data.

#### Key Code: Upload scoping
```javascript
formData.append('notebook_id', notebookId);  // ← attach notebook ID to the upload
await api.uploadDocuments(formData);
```
This is how we tell the backend which notebook to index the file into.
Without this, the backend wouldn't know which FAISS folder to write to.

#### Key Code: Back button
```jsx
<button className="back-home-btn" onClick={() => navigate('/')}>
  ← My Notebooks
</button>
```
Simple navigation back to the home page. The `navigate('/')` call from `react-router-dom`
changes the URL to `/` and renders `<HomePage />` without a full page reload.

---

### FILE 13: `frontend/src/components/layout/WorkspacePanel.jsx`
**Path**: [WorkspacePanel.jsx](file:///e:/Modified Eduflow/frontend/src/components/layout/WorkspacePanel.jsx)

#### Key Code: Forward notebookId to views
```jsx
const WorkspacePanel = ({ notebookId }) => {
  ...
  {activeTab === 'chat'     && <AITutor     notebookId={notebookId} />}
  {activeTab === 'quiz'     && <QuizArena   notebookId={notebookId} />}
  {activeTab === 'progress' && <ProgressHub notebookId={notebookId} />}
};
```
WorkspacePanel is purely a "pass-through" — it receives `notebookId` and forwards it.
Its own job is just managing which tab is active.

**The `&&` short-circuit pattern**: `condition && <Component />` only renders the component
when the condition is true. This conditionally mounts/unmounts components, not just hides them.
When `activeTab` changes, the old tab's component is **unmounted** (destroyed) and the new one is mounted.

---

### FILE 14: `frontend/src/components/views/AITutor.jsx`
**Path**: [AITutor.jsx](file:///e:/Modified Eduflow/frontend/src/components/views/AITutor.jsx)

#### Key Code: Reset on notebook switch
```javascript
useEffect(() => {
  setMessages([
    { role: 'ai', content: "Hello! I'm your EduFlow AI Tutor..." }
  ]);
  setInput('');
}, [notebookId]);   // ← fires every time notebookId changes
```
When you switch notebooks, the chat history from the previous notebook should NOT appear.
This effect clears the messages whenever `notebookId` changes. Clean slate for each notebook.

#### Key Code: Chat with notebook scope
```javascript
const response = await api.chat(userMessage.content, notebookId);
```
The `notebookId` goes into the POST body → backend routes to the right chat_service →
that chat_service uses the right FAISS index → AI answers from the right documents.

---

### FILE 15: `frontend/src/components/views/QuizArena.jsx`
**Path**: [QuizArena.jsx](file:///e:/Modified Eduflow/frontend/src/components/views/QuizArena.jsx)

#### Key Code: notebook_id in evaluateQuiz
```javascript
const response = await api.evaluateQuiz({
  question:       quiz.question,
  options:        quiz.options,
  user_answer:    selectedAnswer,
  correct_answer: quiz.correct_answer,
  topic:          topic,
  notebook_id:    notebookId,    // ← needed to save result to correct progress.json
});
```
When an answer is submitted, the backend saves the result to `notebooks/<id>/progress.json`.
Without `notebook_id`, it wouldn't know which file to write to.

---

### FILE 16: `frontend/src/components/views/ProgressHub.jsx`
**Path**: [ProgressHub.jsx](file:///e:/Modified Eduflow/frontend/src/components/views/ProgressHub.jsx)

#### Key Code: Reload on notebook switch
```javascript
useEffect(() => {
  if (!notebookId) return;
  fetchAnalysis();
}, [notebookId]);   // ← refetch whenever notebook changes
```
Same pattern as AITutor — reload data when you switch notebooks.
The gap analysis is notebook-specific (reads from `notebooks/<id>/progress.json`).

---

## Part 3 — HOW IT ALL CONNECTS

### The Request Lifecycle (Upload → Chat)

**Step 1: User uploads a PDF**
```
SourcesPanel.jsx
  → formData.append('notebook_id', notebookId)
  → api.uploadDocuments(formData)
  → POST /api/documents/upload
```

**Step 2: Backend receives it**
```
documents_routes.py
  → notebook_id = request.form.get('notebook_id')  → "a1b2c3d4"
  → upload_folder = notebooks/a1b2c3d4/documents/
  → file.save(file_path)
  → services = get_notebook_services("a1b2c3d4")
  → services['knowledge_base'].add_documents(file_path)
  → FAISS index built at notebooks/a1b2c3d4/faiss_index/
```

**Step 3: User asks a question**
```
AITutor.jsx
  → api.chat("What is photosynthesis?", "a1b2c3d4")
  → POST /api/chat  { message: "...", notebook_id: "a1b2c3d4" }
```

**Step 4: Backend answers**
```
app.py  /api/chat
  → services = get_notebook_services("a1b2c3d4")
    → returns cached KnowledgeBase pointing to notebooks/a1b2c3d4/faiss_index/
  → services['chat_service'].chat("What is photosynthesis?")
    → KnowledgeBase.search() → finds relevant chunks in THIS notebook's FAISS
    → LLM generates answer based on those chunks
  → returns { success: true, response: "Photosynthesis is..." }
```

---

## Key Patterns Used — Summary

| Pattern | Where | Why |
|---------|-------|-----|
| **Singleton** | `notebook_manager = NotebookManager()` | One shared instance across all files |
| **Lazy Init Cache** | `_notebook_instances` dict in app.py | Create services on first access, not at startup |
| **Blueprint** | `notebook_bp`, `documents_bp`, etc. | Split routes across files cleanly |
| **Prop Drilling** | Layout → Panel → View | Pass `notebookId` down the component tree |
| **useEffect deps** | `useEffect(() => {...}, [notebookId])` | Re-run side effects when notebook changes |
| **Short-circuit render** | `activeTab === 'chat' && <AITutor />` | Conditionally mount/unmount components |
| **stopPropagation** | Delete button inside card | Prevent click from bubbling to parent |
| **REST conventions** | GET/POST/DELETE same URL | Standard REST API design |
| **Interceptors** | `apiClient.interceptors.response` | Centralized error logging |

---

## File Dependency Map

```
config.py
    └── used by: app.py

notebook_manager.py  (Singleton)
    └── used by: app.py, notebook_routes.py, documents_routes.py

app.py  (Flask app + _notebook_instances cache + get_notebook_services)
    ├── registers: notebook_bp, documents_bp, quiz_bp, gap_bp
    └── exports: get_notebook_services, _notebook_instances
        └── used by: documents_routes.py, quiz_routes.py, gap_routes.py

api.js  (Frontend API layer)
    └── used by: HomePage.jsx, SourcesPanel.jsx, AITutor.jsx, QuizArena.jsx, ProgressHub.jsx

App.jsx  (Router)
    ├── route "/" → HomePage.jsx
    └── route "/notebook/:id" → Layout.jsx
            ├── SourcesPanel.jsx  (notebookId prop)
            └── WorkspacePanel.jsx  (notebookId prop)
                    ├── AITutor.jsx     (notebookId prop)
                    ├── QuizArena.jsx   (notebookId prop)
                    └── ProgressHub.jsx (notebookId prop)
```
