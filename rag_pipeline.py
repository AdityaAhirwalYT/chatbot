# rag_pipeline.py

import os
from langchain_community.document_loaders import DirectoryLoader, UnstructuredFileLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain.chains import RetrievalQA

folder_path = os.getenv("HTML_FOLDER", r"C:\Users\Lenovo\Downloads\Byld_url")  
loader = DirectoryLoader(
    folder_path,
    glob="**/*.html",
    loader_cls=UnstructuredFileLoader,
    show_progress=True
)
documents = loader.load()

text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
splitted_docs = text_splitter.split_documents(documents)


embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


vectorstore = FAISS.from_documents(splitted_docs, embeddings)


llm = ChatNVIDIA(model="meta/llama-3.1-8b-instruct")


rag_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",  
    retriever=vectorstore.as_retriever()
)
query = "what are Experiential Learning"
result = rag_chain.invoke({"query": query})

print(f"Query: {query}")
print(f"Answer: {result['result']}")
   
