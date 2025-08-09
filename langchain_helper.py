import os
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain.schema import Document
from langchain.chains import LLMChain
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import UnstructuredURLLoader,UnstructuredFileLoader
import glob  # Missing - needed for glob.glob()
import textwrap  # Missing - needed for textwrap.dedent()
from typing import List  # Missing - needed for List[str] type hint



#from pydantic import BaseModel
#import asyncio
#import random


load_dotenv()
GOOGLE_API_KEY = os.getenv("Google_api_key")

embeddings = GoogleGenerativeAIEmbeddings(google_api_key=GOOGLE_API_KEY, model="gemini-embedding-001")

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
    
    db = FAISS.from_documents(docs, embeddings)
    return db

docx_files = glob.glob("knowledge_base/*.docx")

urls = []

database = vector_db_of_docx_url(docx_files, urls)

def get_response_from_db(db, query, k=1):
    docs = db.similarity_search(query, k=k)
    docs_page_content = " ".join([doc.page_content for doc in docs])
    
    llm = ChatGoogleGenerativeAI(google_api_key=GOOGLE_API_KEY, model="gemini-2.5-pro")
    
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