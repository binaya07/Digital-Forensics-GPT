## 1. Load the data

from langchain.document_loaders import PyPDFDirectoryLoader

## 2. Load PDF files from data directory that is present inside project folder
loader= PyPDFDirectoryLoader('./data')
documents = loader.load()

## 3. Split the document in chunks
from langchain.text_splitter import RecursiveCharacterTextSplitter
#split the data using RecursiveCharacterTextSplitter
text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
texts = text_splitter.split_documents(documents)

## 4. Embeddings and load to faiss vector db
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS
# Embeddings into Faiss vactor DB
DB_FAISS_PATH = 'vectorstore/db_faiss'
embeddings = HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2', model_kwargs={'device': 'cpu'})
embeddings = HuggingFaceEmbeddings()
db = FAISS.from_documents(texts, embeddings)
db.save_local(DB_FAISS_PATH)

## 5. Invoke local llama2
from langchain.llms import CTransformers
#local lama2 llm
llm = CTransformers(
          model = "llama-2-7b-chat.ggmlv3.q8_0.bin",
          model_type="llama", 
          max_new_tokens = 512, 
          temperature = 0.5)

## 6. Set up question answer chain
from langchain.chains import ConversationalRetrievalChain

# Set up the Conversational Retrieval Chain
qa_chain = ConversationalRetrievalChain.from_llm(
             llm,
             db.as_retriever(search_kwargs={'k': 2}),
             return_source_documents=True)


## 7. Ask for prompt and start chatting
chat_history = []
while True:
    query = input('Prompt: ')
    if query.lower() in ["exit", "quit", "q"]:
        print('Exiting')
        sys.exit()
    result = qa_chain({'question': query, 'chat_history': chat_history})      
    print('Answer: ' + result['answer'] + '\n')   
    chat_history.append((query, result['answer']))