# Reat State Platform

# step 1 
# imports
from fastapi import FastAPI,UploadFile,File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles
import shutil

from dotenv import load_dotenv
from langchain_core.tools import tool

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from database import init_db, save_message,get_chat_history,add_property,get_properties,create_session

from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_core.messages import HumanMessage, AIMessage

import uuid
import os


# step 2
# setup

load_dotenv()
app=FastAPI()
llm=ChatOllama(model="llama3.2")

app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=True,allow_headers=["*"],allow_methods=["*"])
app.mount("/frontend",StaticFiles(directory="../frontend"),name="frontend")
init_db()


# step 3
# RAG setup
wikipedia=WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper())
embeddings=HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vector_store=None

# step 4
# Memory
memory_store={}

# Step 5
# Data
def add_sample_properties():
    properties = [
        ("Modern Apartment", "Karachi", 15000000, 3, 2, 1200, "Beautiful modern apartment in the heart of Karachi"),
        ("Family Villa", "Lahore", 35000000, 5, 4, 3500, "Spacious family villa with garden in Lahore"),
        ("Studio Apartment", "Islamabad", 8000000, 1, 1, 600, "Cozy studio apartment near blue area Islamabad"),
        ("Penthouse", "Karachi", 75000000, 4, 3, 4000, "Luxury penthouse with sea view in Karachi"),
        ("Town House", "Lahore", 22000000, 4, 3, 2500, "Beautiful townhouse in DHA Lahore"),
    ]
    for p in properties:
        add_property(*p)

add_sample_properties()


# Step 6
# Tools
@tool
def search_properties(location: str = None, max_price: float = None) -> str:
    """Search properties by location and price."""
    properties = get_properties(location, max_price)
    if not properties:
        return "No properties found."
    result = ""
    for p in properties:
        result += f"\n🏠 {p[1]} in {p[2]} - Price: {p[3]:,} - {p[4]}bed/{p[5]}bath - {p[6]}sqft\n{p[7]}\n"
    return result

@tool
def search_wikipedia(query: str) -> str:
    """Search Wikipedia for real estate information."""
    return wikipedia.run(query)

@tool
def calculate_mortgage(price: float, down_payment: float, years: int, rate: float) -> str:
    """Calculate monthly mortgage payment."""
    loan = price - down_payment
    monthly_rate = rate / 100 / 12
    payments = years * 12
    monthly = loan * (monthly_rate * (1 + monthly_rate)**payments) / ((1 + monthly_rate)**payments - 1)
    return f"Monthly payment: PKR {monthly:,.0f}"
@tool
def search_document(query: str) -> str:
    """Search uploaded PDF document for information."""
    if vector_store is None:
        return "No document uploaded yet."
    retriever = vector_store.as_retriever()
    docs = retriever.invoke(query)
    if not docs:
        return "No relevant information found in document."
    return "\n".join([doc.page_content for doc in docs])


# step 7 
# Register tools and create agent

tools=[calculate_mortgage,search_wikipedia,search_properties,search_document]

system_prompt = """You are a document assistant.

MOST IMPORTANT RULE:
- ALWAYS use search_document tool for EVERY question
- search_document tool has the uploaded PDF content
- NEVER answer from memory or Wikipedia when document is uploaded
- If search_document returns results, use ONLY that information

Other tools:
- search_properties → for property listings
- calculate_mortgage → for mortgage calculations
- search_wikipedia → ONLY if search_document returns nothing

Always be accurate and professional."""

agent=create_react_agent(llm,tools, prompt=system_prompt)


# step 8
# chat Request

class ChatRequest(BaseModel):
    message: str
    session_id: str=None



# step 9
# Routes

@app.get("/")
def read_root():
    return{"message": "AI Running"}


@app.get("/new_session")
def new_session():
    session_id=str(uuid.uuid4())
    create_session(session_id)
    return{"session_id": session_id}


@app.post("/upload_pdf")
async def upload_pdf(file: UploadFile=File(...)):
    global vector_store

    file_path=f"temp_{file.filename}"
    with open(file_path,"wb") as f:
        shutil.copyfileobj(file.file,f)

    loader=PyPDFLoader(file_path)
    docs=loader.load()

    splitter=RecursiveCharacterTextSplitter(chunk_size=500,chunk_overlap=50)
    chunks=splitter.split_documents(docs)
    vector_store=FAISS.from_documents(chunks,embeddings)
    os.remove(file_path)
    return{"message":"PDF Uploaded successfully"}


# Step 10
# Chat Route
@app.post("/chat")
def chat(request: ChatRequest):
    session_id = request.session_id or str(uuid.uuid4())
    create_session(session_id)
    
    save_message(session_id, "user", request.message)
    
    history = get_chat_history(session_id)
    messages = []
    for role, content in history:
        if role == "user":
            messages.append(HumanMessage(content=content))
        else:
            messages.append(AIMessage(content=content))
    
    response = agent.invoke({"messages": messages})
    reply = response["messages"][-1].content
    
    save_message(session_id, "assistant", reply)
    
    return {"reply": reply, "session_id": session_id}


# Step 11
# Run
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)