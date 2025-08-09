import os
import asyncio
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.schema import Document
from langchain.chains import LLMChain
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import UnstructuredURLLoader,UnstructuredFileLoader
import glob  
import textwrap  
from typing import List  
import streamlit as st



#from pydantic import BaseModel
#import asyncio
#import random


load_dotenv()
GOOGLE_API_KEY = os.getenv("Google_api_key")

@st.cache_resource(show_spinner=False)
def get_embeddings():
    """Return (and cache) the embedding model.

    Default: local open-source model BAAI/bge-base-en-v1.5 to avoid quota limits.
    Set env USE_GOOGLE_EMB=1 to switch back to Google Gemini embeddings.
    """
    use_google = os.getenv("USE_GOOGLE_EMB") == "1"
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    if use_google:
        return GoogleGenerativeAIEmbeddings(google_api_key=GOOGLE_API_KEY, model="gemini-embedding-001")
    # Local BGE base (768-d) with cosine-friendly normalization
    return HuggingFaceEmbeddings(
        model_name="BAAI/bge-base-en-v1.5",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )

def multiple_data_sources(docx_files,urls):
    all_documents = []
    if docx_files:
        docx_files = glob.glob("knowledge_base/*.docx")
        for file in docx_files:
            loader = UnstructuredFileLoader(file,mode="elements")
            documents = loader.load()
            all_documents.extend(documents)

    if urls:
        for url in urls:
            loader = UnstructuredURLLoader(urls=[url],mode="elements")
            documents = loader.load()
            all_documents.extend(documents)

    return all_documents    


def vector_db_of_docx_url(docx_files,urls) -> FAISS:
    documents = multiple_data_sources(docx_files, urls)
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    docs = text_splitter.split_documents(documents)
    if not docs:
        raise ValueError("No documents found. Add .docx files inside knowledge_base/ or provide URLs.")
    embeddings = get_embeddings()
    db = FAISS.from_documents(docs, embeddings)
    return db

def vector_db_from_documents(documents: List[Document]) -> FAISS:
    """Build a FAISS vector store from a provided list of Document objects.

    Used by the Streamlit app after a user uploads a file.
    """
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    docs = text_splitter.split_documents(documents)
    if not docs:
        raise ValueError("Uploaded document produced no text chunks (file may be empty or unsupported).")
    embeddings = get_embeddings()
    return FAISS.from_documents(docs, embeddings)

# (No eager database build at import time; call vector_db_of_docx_url when needed from Streamlit.)

def get_response_from_db(db, query, k=1):
    docs = db.similarity_search(query, k=k)
    docs_page_content = " ".join([doc.page_content for doc in docs])
    
    llm = ChatGoogleGenerativeAI(google_api_key=GOOGLE_API_KEY, model="gemini-2.0-flash")
    
    prompt_template = PromptTemplate(
        input_variables=["query", "docs_page_content", "Document"],  # Fixed variable name
        template=textwrap.dedent("""
        You are a corporate agent that will help in reviewing, validating and helping users
        prepare documents for their business incorporation and compliance within Abu Dhabi Global Market jurisdiction
        
        Key Responsibilities:
        1. The agent accepts a legal documents .docx file and verify completeness of submission based on ADGM rules
        2. The agent should be able to highlight red flags, insert contextual comments and generate a reviewed downloadable version of file
        3. It should also inform users if required documents are missing based on pre-defined checklist 

        Context: {docs_page_content}
        Question: {query}
        Document: {Document}
        """)
    )
    
    chain = prompt_template | llm 
    
    response = chain.invoke({
        "query": query,
        "docs_page_content": docs_page_content,
        "Document": "Please provide the document to be reviewed."
    })
    
    return response.content