# ShopSense AI — E-Commerce RAG-Based Chatbot

An end-to-end **Retrieval-Augmented Generation (RAG)** e-commerce product assistant built with **Python, Flask, LangChain, Astra DB, and Sarvam AI**. Instead of relying on generic model memory, the chatbot retrieves real product titles, prices, ratings, and customer review context from DataStax Astra DB and generates grounded product recommendations through a modern web chat interface.

---

## Table of Contents
- [How the Project Was Built](#how-the-project-was-built)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Step-by-Step Setup & Installation](#step-by-step-setup--installation)
- [How to Get Your API Keys & Configure `.env`](#how-to-get-your-api-keys--configure-env)
  - [1. Sarvam AI API Key](#1-sarvam-ai-api-key)
  - [2. DataStax Astra DB Credentials](#2-datastax-astra-db-credentials)
  - [3. Create the `.env` File](#3-create-the-env-file)
- [Running the Application](#running-the-application)
- [Pushing Updates to GitHub](#pushing-updates-to-github)

---

## How the Project Was Built

The project was designed and built iteratively across five stages:

1. **Product Data Collection & Preparation (`data/` & `notebook/`)**
   - Collected structured e-commerce product metadata (product ID, title, price, rating, rating summary, and top customer reviews) across electronics, microcontroller boards/sensors, watches, and apparel.
   - Prototyped chunking, document formatting, and retrieval behavior inside Jupyter notebooks (`notebook/`) before modularizing into a Python package.

2. **Document Conversion & Vector Ingestion (`ecommbot/data_converter.py` & `ecommbot/ingest.py`)**
   - Converted tabular CSV product records into LangChain `Document` objects combining product descriptions/reviews (`page_content`) with structured fields (`metadata`).
   - Generated dense vector embeddings using **Sarvam AI** and stored them in **DataStax Astra DB** (`AstraDBVectorStore`) for fast semantic similarity search.

3. **RAG Retrieval & Response Generation (`ecommbot/retrieval_gemeration.py`)**
   - Built a LangChain retrieval chain that queries Astra DB for the top relevant products matching a user's query and passes those retrieved records into a **Sarvam AI** chat model with a grounded shopping-assistant prompt.

4. **Packaging & Environment Hygiene (`setup.py`, `requirements.txt`, `.gitignore`)**
   - Structured `ecommbot/` as an installable local Python package and isolated dependencies inside a `.venv` virtual environment while keeping `.env` and `.venv/` excluded from Git.

5. **Web Frontend & Flask API (`app.py`, `templates/chat.html`, `static/style.css`)**
   - Built a Flask backend exposing `/` (chat UI) and `/get` (`POST` endpoint invoking the RAG chain) paired with a responsive dark-themed chat interface featuring quick-prompt chips, typing indicators, and conversation controls.

---

## Tech Stack

- **Backend:** Python, Flask
- **RAG Orchestration:** LangChain
- **LLM & Embeddings:** Sarvam AI API
- **Vector Database:** DataStax Astra DB (`langchain-astradb`)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (`fetch` API)
- **Experimentation:** Jupyter Notebook (`.ipynb`)

---

## Project Structure

```text
e-commerce-rag-based-chat-bot/
├── data/                         # Product dataset files (CSV)
├── ecommbot/                     # Core RAG package
│   ├── __init__.py
│   ├── data_converter.py         # Converts CSV product records into LangChain Documents
│   ├── ingest.py                 # Connects to Astra DB and ingests product embeddings
│   └── retrieval_gemeration.py   # Builds the retriever + Sarvam AI generation chain
├── notebook/                     # Jupyter notebooks used for prototyping & testing
├── static/
│   └── style.css                 # Chat UI styling
├── templates/
│   └── chat.html                 # Frontend web chat interface
├── .gitignore                    # Excludes .venv, .env, __pycache__, and checkpoints
├── app.py                        # Flask server entry point
├── requirements.txt              # Python dependencies
├── setup.py                      # Local package configuration
└── README.md                     # Project documentation
```

---

## Prerequisites

- **Python 3.10+** installed on your machine
- **Git** installed
- A free **Sarvam AI** account (for LLM & embedding API access)
- A free **DataStax Astra DB** account (for the cloud vector database)

---

## Step-by-Step Setup & Installation

### 1. Clone the Repository
```bash
git clone [https://github.com/ridhammishra/e-commerce-rag-based-chat-bot.git](https://github.com/ridhammishra/e-commerce-rag-based-chat-bot.git)
cd e-commerce-rag-based-chat-bot
```

### 2. Create and Activate a Virtual Environment

**On Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**On macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

---

## How to Get Your API Keys & Configure `.env`

This project reads secret credentials from a local **`.env`** file in the root directory. Because `.env` is listed in `.gitignore`, it is never uploaded to GitHub—you must create it locally after cloning.

### 1. Sarvam AI API Key
1. Go to the **Sarvam AI Dashboard** ([https://dashboard.sarvam.ai/](https://dashboard.sarvam.ai/)) and sign in or create an account.
2. Navigate to the **API Keys** section in the left sidebar.
3. Click **Create New API Key** (or **Generate Key**), give it a name (e.g., `ecommerce-rag-bot`), and copy the key immediately.

### 2. DataStax Astra DB Credentials
You need **three** values from Astra DB (`API Endpoint`, `Application Token`, and `Keyspace`):

1. Go to **DataStax Astra** ([https://astra.datastax.com/](https://astra.datastax.com/)) and sign in or create a free account.
2. Click **Create Database**:
   - Choose **Serverless (Vector)** as the database type.
   - Enter a database name (e.g., `ecommerce_db`).
   - Select a cloud provider and region close to you (e.g., AWS `ap-south-1` / Mumbai) and click **Create Database**.
3. Wait 1–2 minutes until the database status changes from *Initializing* to **Active**.
4. **Copy the API Endpoint & Keyspace:**
   - Open your active database dashboard.
   - Under **Database Details** (right panel), copy the **API Endpoint** (looks like `https://<database-id>-<region>.apps.astra.datastax.com`).
   - Note your **Keyspace** name (usually `default_keyspace`).
5. **Generate the Application Token:**
   - In the database dashboard, click **Generate Token** (or go to **Tokens** in the organization settings).
   - Select the role **Database Administrator** (or **Organization Administrator**).
   - Click **Generate Token** and copy the token starting with `AstraCS:...` immediately (it is only shown once).

### 3. Create the `.env` File
Create a new file named **`.env`** in the root folder (`e-commerce-rag-based-chat-bot/.env`) and paste the following variables with your actual keys:

```env
# Sarvam AI API Key
SARVAM_API_KEY=your_sarvam_api_key_here

# DataStax Astra DB Credentials
ASTRA_DB_API_ENDPOINT=[https://your-database-id-region.apps.astra.datastax.com](https://your-database-id-region.apps.astra.datastax.com)
ASTRA_DB_APPLICATION_TOKEN=AstraCS:your_astra_db_application_token_here
ASTRA_DB_KEYSPACE=default_keyspace
```

> **Note:** Make sure there are no extra quotes or spaces around the `=` sign, and **never commit `.env` to GitHub**.

---

## Running the Application

### 1. First-Time Data Ingestion (If Your Astra DB Collection Is Empty)
If you are connecting a brand-new Astra DB database, run the ingestion script once to embed and upload your product dataset from `data/` into Astra DB:

```bash
python ecommbot/ingest.py
```

Once ingestion completes, ensure `app.py` uses `vstore = ingestdata("done")` so it connects directly to your existing Astra DB collection without re-uploading duplicate records on every restart.

### 2. Start the Flask Server
Make sure `app.py` includes the server entry point at the bottom:

```python
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
```

Run the app:
```bash
python app.py
```

### 3. Open the Chatbot in Your Browser
Visit:
```text
[http://127.0.0.1:5000](http://127.0.0.1:5000)
```

Ask product questions such as:
- *"Recommend low-budget temperature sensors"*
- *"Best ESP32 development board for beginners"*
- *"Top-rated smartwatches under 3000"*

---

