from langchain_community.llms import Ollama
from langchain.chains import ConversationalRetrievalChain
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
import streamlit as st

# This model is the best performing model on various benchmarks compared to other models below 30B parameters
llm = Ollama(model="mistral-openorca:7b-fp16") 
# llm = Ollama(model="command-r:latest") 

# Load vector store
DB_FAISS_PATH = 'vectorstore/db_faiss/all'

# TODO: try different embeddings? and use it on gpu, use sentence transformer framework directly
embeddings = HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2', model_kwargs={'device': 'cuda'})

db = FAISS.load_local(DB_FAISS_PATH, embeddings, allow_dangerous_deserialization=True)

# Set up the Conversational Retrieval Chain
retriever = db.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 5}
)

qa_chain = ConversationalRetrievalChain.from_llm(
             llm,
             retriever,
             return_source_documents=True)

st.title('ForensicLLM')
user_query=st.text_input("How can I assist you?")

if st.button("Submit"):
    if user_query:
        result = qa_chain({'question': user_query, 'chat_history':[]})
        print(result["source_documents"])
        st.write(result["answer"])
        # Display metadata for each source document
        for doc in result["source_documents"]:
            st.write("Source Document Metadata:")
            st.write(doc.metadata)