# EduFlow Backend Architecture & Code Walkthrough

This document is a comprehensive, study-friendly walkthrough of the **EduFlow (Multi-Notebook Edition)** backend. It explains the purpose, logic, and key lines of code for each module to help you understand the system and explain it to your teacher.

---

## 🏗️ The Big Picture: Retrieval-Augmented Generation (RAG)

At its core, **EduFlow** is a RAG application. A standard LLM (like Llama-2 in LM Studio) only knows things it was trained on. RAG solves this limitation by:
1. **Retrieving** matching text snippets from uploaded documents (PDFs/TXTs).
2. **Augmenting** the user's prompt by adding the retrieved text context.
3. **Generating** an answer grounded in the uploaded materials.

To support multiple, isolated notebooks, we implement a **per-notebook file isolation and service caching structure** as detailed below.

---

## 📁 Backend Directory Mapping

```text
backend/
├── config.py                       # Global settings lookup table
├── app.py                          # Flask app instance, lazy service cache, & core endpoints
├── models/
│   ├── notebook_manager.py         # Notebook metadata manager (Singleton)
│   ├── knowledge_base.py           # RAG Core: PyPDFLoader, RecursiveTextSplitter, & FAISS index
│   └── lm_studio_model.py          # Bridge to the local LM Studio model server
├── services/
│   ├── chat_services.py            # Queries vector store & invokes the LLM for chat responses
│   ├── quiz_service.py             # Generates study questions using retrieved context
│   └── gap_service.py              # Tracks user performance & creates study targets
└── routes/
    ├── notebook_routes.py          # API endpoints for notebook CRUD operations
    └── documents_routes.py         # API endpoints for scoped file upload & RAG state resets
```

---

## 🔍 File-by-File Line Breakdown

### 1. `backend/config.py`
* **Purpose**: Serves as a single source of truth for global configurations.
* **Key Lines & Explanation**:
  * `BASE_DIR = os.path.abspath(os.path.dirname(__file__))`: Finds the absolute directory path of the backend folder.
  * `LM_STUDIO_BASE_URL = os.getenv("LM_STUDIO_URL", "http://192.168.1.66:1234/v1")`: Looks up the system environment variables for `LM_STUDIO_URL`. If empty, it defaults to the local server address.
  * `EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"`: Defines the pre-trained embedding model used to represent text chunks as 384-dimensional dense vectors.
  * `CHUNK_SIZE = 700`, `CHUNK_OVERLAP = 100`: Text splitting settings to divide documents into manageable pieces.

---

### 2. `backend/models/notebook_manager.py`
* **Purpose**: Manages notebook directories, generates metadata records, and handles CRUD operations for notebooks.
* **Key Lines & Explanation**:
  * `self.notebooks_dir = os.path.join(..., "notebooks")`: Computes the absolute path to store user data.
  * `notebook_id = str(uuid.uuid4())[:8]`: Generates a unique, random 8-character string (e.g., `a1b2c3d4`) to serve as the notebook's identifier.
  * `Path(self.get_faiss_path(notebook_id)).mkdir(...)`: Uses Python's `pathlib` library to physically create separate directory paths for FAISS databases, documents, and logs.
  * `notebook_manager = NotebookManager()` (at the bottom): Instantiates the manager object. Files import this pre-created object, implementing the **Singleton Pattern** to guarantee a single metadata writer is active.

---

### 3. `backend/models/knowledge_base.py`
* **Purpose**: Manages the loading of files, document splitting, vectorization, and saving the vector index using FAISS.
* **Key Lines & Explanation**:
  * `self.embeddings = HuggingFaceEmbeddings(model_name=model_name)`: Loads the sentence transformer model into memory to calculate semantic embeddings.
  * `self.vectorstore = FAISS.load_local(self.index_path, self.embeddings, allow_dangerous_deserialization=True)`: Loads the saved index binaries from disk. `allow_dangerous_deserialization=True` is required by LangChain to safely unpack index files locally.
  * `self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": 3})`: Sets up a vector database search helper. When queried, it retrieves the top 3 (`k=3`) closest matching chunks.
  * `RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=100)`: Splits document strings into segments of up to 700 characters, keeping 100 characters of overlap on borders to avoid separating critical context.
  * `self.vectorstore.save_local(self.index_path)`: Writes the in-memory database to disk so document search data persists across backend restarts.

---

### 4. `backend/models/lm_studio_model.py`
* **Purpose**: Wraps the connection client pointing to the local LM Studio instance.
* **Key Lines & Explanation**:
  * `self.llm = ChatOpenAI(base_url=base_url, api_key="lm-studio", model=model_name, temperature=temperature)`: Initializes an OpenAI API client directed at our local model endpoint. Temperature is set to `0.3` to ensure factual, less creative outputs.
  * `self.llm.invoke(prompt)`: Sends the formatted text prompt to the LLM and blocks until the generation is complete.

---

### 5. `backend/services/chat_services.py`
* **Purpose**: Coordinates RAG chat operations. It queries the vector database for a given user message, constructs a prompt, and calls the LLM.
* **Key Lines & Explanation**:
  * `context = self.kb.search(user_message, k=k)`: Queries the notebook-specific KnowledgeBase for relevant text snippets.
  * `prompt = f"Answer the user's question ONLY based on the document content provided...\n{context}\nQuestion: {user_message}"`: Standard RAG prompt template. It instructs the LLM to only answer using the document context and ignore its general knowledge base if details are missing.
  * `response = self.llm.invoke(prompt)`: Calls the LLM and unpacks the output string for the user.

---

### 6. `backend/app.py`
* **Purpose**: Starts the Flask server, configures routes, and manages the per-notebook lazy-initialization service cache.
* **Key Lines & Explanation**:
  * `_notebook_instances = {}`: An in-memory dict cache mapping `notebook_id` to its respective `KnowledgeBase` and service objects.
  * `get_notebook_services(notebook_id)`:
    * If `notebook_id` is NOT in the cache, it creates new `KnowledgeBase`, `ProgressDatabase`, `ChatService`, and `QuizService` instances scoped to that notebook's folder path.
    * It saves these instances to `_notebook_instances`.
    * This implements the **Lazy-Initialization Pattern** — notebooks are loaded into memory only when accessed, optimizing server resource consumption.
  * `app.register_blueprint(...)`: Registers Flask blueprints, making routing modules clean and modular.

---

### 7. `backend/routes/documents_routes.py`
* **Purpose**: Handles file uploads, document indexing, and database resets.
* **Key Lines & Explanation**:
  * `notebook_id = request.form.get('notebook_id')`: Reads the target notebook ID from the multipart form payload (used for file uploads).
  * `filename = secure_filename(file.filename)`: Normalizes filenames by stripping special characters to prevent directory traversal exploits.
  * `services = get_notebook_services(notebook_id)`: Fetches the cached instances for the active notebook.
  * `services['knowledge_base'].add_documents(file_path)`: Vectorizes and commits the newly uploaded file to the notebook's isolated vector database.

---

## 💡 Key Software Design Patterns Used

1. **Singleton Pattern**
   * *Where*: `notebook_manager.py` (`notebook_manager` instance).
   * *Why*: Ensures there is only one resource tracking notebooks metadata, preventing file-writing race conditions.
2. **Lazy Initialization Cache**
   * *Where*: `app.py` (`_notebook_instances` dictionary).
   * *Why*: Reduces backend memory footprint. Notebook indices are only loaded into RAM when a user interacts with them.
3. **Dependency Injection**
   * *Where*: Service constructors (e.g., `ChatService(knowledge_base=kb, llm=llm)`).
   * *Why*: decouples modules. Services don't hardcode how to fetch database connections; they are given (injected) their respective databases and model connections at instantiation.
4. **Flask Blueprints**
   * *Where*: `notebook_routes.py`, `documents_routes.py`, etc.
   * *Why*: Keeps endpoints modular. Each sub-feature's routes live in separate files rather than cramming all route logic into a single monolithic `app.py`.
