from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import os
import logging
import asyncio
import json
from contextlib import asynccontextmanager
from langchain_community.document_loaders import DirectoryLoader, UnstructuredFileLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain.chains import RetrievalQA
from langchain.callbacks.base import BaseCallbackHandler
from langchain.schema import LLMResult
from fastapi.middleware.cors import CORSMiddleware
from typing import Any, Dict, List, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for RAG components
rag_chain = None
 
class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    query: str
    answer: str
    status: str = "success"

class StreamingCallbackHandler(BaseCallbackHandler):
    """Custom callback handler for streaming responses"""
    
    def __init__(self):
        self.tokens = []
        
    def on_llm_new_token(self, token: str, **kwargs: Any) -> Any:
        """Called when LLM generates a new token"""
        self.tokens.append(token)

def initialize_rag_pipeline():
    """Initialize the RAG pipeline components"""
    try:
        logger.info("Initializing RAG pipeline...")
        
        # Load documents
        folder_path = os.getenv("HTML_FOLDER", r"C:\Users\Lenovo\Downloads\Byld_url")
        logger.info(f"Loading documents from: {folder_path}")
        
        loader = DirectoryLoader(
            folder_path,
            glob="**/*.html",
            loader_cls=UnstructuredFileLoader,
            show_progress=True
        )
        documents = loader.load()
        logger.info(f"Loaded {len(documents)} documents")
        
        # Split documents
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
        splitted_docs = text_splitter.split_documents(documents)
        logger.info(f"Split into {len(splitted_docs)} chunks")
        
        # Create embeddings
        embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        
        # Create vector store
        vectorstore = FAISS.from_documents (splitted_docs, embeddings)
        logger.info("Vector store created successfully")
        
        # Initialize LLM with streaming enabled
        llm = ChatNVIDIA(
            model="meta/llama-3.1-8b-instruct",
            streaming=True  # Enable streaming
        )
        
        # Create RAG chain
        global rag_chain
        rag_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=vectorstore.as_retriever() 
        )  
        
        logger.info("RAG pipeline initialized successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error initializing RAG pipeline: {str(e)}")
        return False

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up RAG API server...")
    success = initialize_rag_pipeline()
    if not success:
        logger.error("Failed to initialize RAG pipeline")
        raise RuntimeError("RAG pipeline initialization failed")
    
    yield
    
    # Shutdown
    logger.info("Shutting down RAG API server...")

# Create FastAPI app with lifespan management
app = FastAPI(
    title="RAG Pipeline API",
    description="A FastAPI service for document question-answering using RAG",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

@app.get("/") # ye fast api me route bnata h
async def root(): #response return krta h
    """Health check endpoint"""
    return {
        "message": "RAG Pipeline API is running",
        "status": "healthy",
        "version": "1.0.0"
    }

@app.get("/health") #Isme API ke andar ke systems ka health check hota hai
async def health_check():
    """Detailed health check"""
    global rag_chain
    return {
        "status": "healthy" if rag_chain is not None else "unhealthy",
        "rag_chain_initialized": rag_chain is not None,
        "message": "RAG Pipeline API Health Check"
    }

async def generate_stream_response(query: str):
    """Generate streaming response for the query"""
    global rag_chain
    
    try:
        # Get the answer from RAG chain
        result = rag_chain.invoke({"query": query})
        answer = result["result"]
        
        # Stream the response word by word
        words = answer.split()
        
        # Send initial metadata
        yield f"data: {json.dumps({'type': 'start', 'query': query})}\n\n"
        
        # Stream words with delay
        current_text = ""
        for i, word in enumerate(words):
            current_text += word + " "
            
            # Send word update
            yield f"data: {json.dumps({'type': 'token', 'content': word + ' ', 'full_content': current_text.strip()})}\n\n"
            
            # Small delay between words for streaming effect
            await asyncio.sleep(0.1)
        
        # Send completion signal
        yield f"data: {json.dumps({'type': 'end', 'final_answer': current_text.strip()})}\n\n"
        
    except Exception as e:
        # Send error
        yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"

@app.get("/stream")
async def stream_ask(query: str):
    """
    Stream the answer to a question
    
    - **query**: The question you want to ask about the documents
    """
    global rag_chain
    
    if rag_chain is None:
        raise HTTPException(
            status_code=503, 
            detail="RAG pipeline not initialized. Please check server logs."
        )
    
    logger.info(f"Streaming query: {query}")
    
    return StreamingResponse(
        generate_stream_response(query),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "*",
        }
    )

@app.post("/ask", response_model=QueryResponse)
async def ask_question(request: QueryRequest):
    global rag_chain

    if rag_chain is None:
        raise HTTPException(
            status_code=503,
            detail="RAG pipeline not initialized. Please check server logs."
        )

    try:
        logger.info(f"Processing query: {request.query}")

        # ✅ Step 1: Retriever se relevant docs lo
        docs = rag_chain.retriever.get_relevant_documents(request.query)
        logger.info(f"Relevant docs found: {len(docs)}")

        # Console me print karo
        for i, d in enumerate(docs, 1):
            print(f"\n📌 Relevant Doc {i}:\n{d.page_content[:500]}...\n")

        # ✅ Step 2: LLM se final answer lo
        result = rag_chain.invoke({"query": request.query})
        answer = result["result"]

        # ✅ Step 3: Response me dono bhejo
        return {
            "query": request.query,
            "relevant_docs": [d.page_content for d in docs],
            "answer": answer,
            "status": "success"
        }

    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )



@app.get("/ask")
async def ask_question_get(query: str):
    """Ask a question via GET request (non-streaming)"""
    request = QueryRequest(query=f"{query}/n NOTE: alwayd provide answer in markdown")
    return await ask_question(request)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0", 
        port=8001, 
        reload=True,
        log_level="info"
    )
