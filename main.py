import langchain_helper as lch
import streamlit as st
import textwrap
from langchain_community.document_loaders import UnstructuredFileLoader

st.title("Corporate Agent")

Document = st.file_uploader("upload a docx file",type = ["docx","pdf"])
query = st.text_input("Enter your query about the document")

if st.button("SUBMIT"):
    if Document and query:
        with st.spinner("Processing..."):

            with open(f"temp_{uploaded_file.name}", "wb") as f:
                f.write(uploaded_file.getbuffer())
        
            loader = UnstructuredFileLoader(f"temp_{uploaded_file.name}", "wb")
            documents = loader.load()

            db = lch.vector_db(documents)
            answer = lch.get_response_from_db(db,query)

            st.success(answer)
    else:
        st.error("Please upload a document and enter a query.")