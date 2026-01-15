# import os
# import requests
# from dotenv import load_dotenv

# from langchain_community.document_loaders import UnstructuredHTMLLoader
# from langchain.text_splitter import RecursiveCharacterTextSplitter
# from langchain_community.vectorstores import Chroma
# from langchain_huggingface import HuggingFaceEmbeddings

# # Load API key from .env
# load_dotenv()
# NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")

# HEADERS = {
#     "Authorization": f"Bearer {NVIDIA_API_KEY}",
#     "Content-Type": "application/json"
# }
# API_URL = "https://integrate.api.nvidia.com/v1/chat/completions"


# # Load and split HTML (handles single file OR folder with multiple HTMLs)
# def load_and_split_html(path):
#     documents = []

#     if os.path.isdir(path):
#         # If it's a folder, process all HTML files inside
#         for file_name in os.listdir(path):
#             if file_name.endswith(".html") or file_name.endswith(".htm"):
#                 file_path = os.path.join(path, file_name)
#                 loader = UnstructuredHTMLLoader(file_path)
#                 documents.extend(loader.load())
#     elif os.path.isfile(path) and (path.endswith(".html") or path.endswith(".htm")):
#         # If it's a single HTML file
#         loader = UnstructuredHTMLLoader(path)
#         documents = loader.load()
#     else:
#         raise ValueError(" Please provide a valid HTML file or a folder .")

#     # Split into chunks
#     splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
#     return splitter.split_documents(documents)


# # Create vector store
# def create_vector_store(split_docs):
#     embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
#     return Chroma.from_documents(split_docs, embedding=embeddings)


# # Retrieve relevant docs
# def retrieve_docs(vector_store, query, k=3):
#     retriever = vector_store.as_retriever(search_kwargs={"k": k})
#     docs = retriever.get_relevant_documents(query)
#     return docs


# # Send query to NVIDIA LLM
# def ask_nvidia_llm(query, context):
#     messages = [
#         {"role": "system", "content": "You are a helpful assistant."},
#         {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}"}
#     ]

#     payload = {
#         "model": "meta/llama3-8b-instruct",
#         "messages": messages,
#         "temperature": 0.2
#     }

#     response = requests.post(API_URL, headers=HEADERS, json=payload)
#     response.raise_for_status()
#     return response.json()["choices"][0]["message"]["content"]


# def main():
#     html_path = r"C:\Users\Lenovo\Downloads\Byld_url"  
#     print(" Loading HTML content...")
 
#     split_docs = load_and_split_html(html_path)
#     vector_store = create_vector_store(split_docs)

#     while True: 
#         query = input("\nYou: ")
#         if query.lower() == "exit":
#             break

#         docs = retrieve_docs(vector_store, query)
#         context = "\n\n".join([doc.page_content for doc in docs])

#         try:
#             answer = ask_nvidia_llm(query, context)
#             print("\nBot:", answer.strip())
#         except Exception as e:
#             print("Error:", e)

# main()

# import os

# print(os.getenv("NVIDIA_API_KEY"))

class person():
    def __init__(self,name,age):
        self.name = name
        self.age() = age
p1 = person("Aditya", 21)

print(p1.name, p1.age)
        

