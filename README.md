# 🏠 Real Estate AI Platform

An AI-powered Real Estate Platform built with FastAPI, 
Ollama, LangGraph, and SQLite.

## ✨ Features
- 🏠 Property Listings with search and filter
- 🧮 Mortgage Calculator
- 🤖 AI Chat Assistant
- 📄 PDF Document Upload and Q&A
- 💾 Multiple sessions with SQLite database
- 🔍 Wikipedia integration

## 🛠️ Tech Stack
- **FastAPI** - Backend framework
- **Ollama** - Local LLM (llama3.2)
- **LangGraph** - AI Agent framework
- **LangChain** - LLM tools and memory
- **SQLite** - Database
- **FAISS** - Vector store for PDF search
- **HuggingFace** - Embeddings

## 📸 Screenshots

### Home Page
![Home](1.png)

### Property Listings
![Listings](2.png)

### Mortgage Calculator
![Calculator](3.png)

### AI Chat Assistant
![Chat](4.png)

### PDF Upload
![Upload](5.png)

## 📁 Project Structure
```
real-estate-platform/
├── frontend/
│   ├── index.html
│   ├── listings.html
│   ├── calculator.html
│   ├── chat.html
│   └── upload.html
└── backend/
    ├── main.py
    ├── database.py
    ├── requirements.txt
    └── .env
```

## 🚀 How to Run

1. Clone the repository
2. Install dependencies:
```
pip install -r requirements.txt
```
3. Start Ollama:
```
ollama run llama3.2
```
4. Run the backend:
```
uvicorn main:app --reload
```
5. Open `frontend/index.html` in browser

## 👨‍💻 Author
**Ghulam Mustafa** - AI Agent Developer

[![GitHub](https://img.shields.io/badge/GitHub-ghulam06mustafa-black?logo=github)](https://github.com/ghulam06mustafa)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Ghulam%20Mustafa-blue?logo=linkedin)](https://www.linkedin.com/in/ghulam-mustafa-90133067/)
