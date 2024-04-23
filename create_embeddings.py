from langchain_community.document_loaders import PyPDFDirectoryLoader, CSVLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from sentence_transformers import SentenceTransformer


# Load files from data directory 
# loader= PyPDFDirectoryLoader('./data')

def get_agp_docs():
    artifact_types = ['file', 'winreg', 'memory', 'network', 'process']
    documents = []
    for artifact_type in artifact_types:
        path = 'data/processed_agp_data/' + artifact_type + '_artifacts.csv'
        loader = CSVLoader(path, encoding="utf-8")
        docs = loader.load()
        documents.extend(docs)
    return documents

def get_paper_docs():
    path = 'data/papers'
    loader = PyPDFDirectoryLoader(path)
    documents = loader.load()
    return documents

def create_embeddings(mode = 'all'):
    documents = []
    if mode == 'agp':
        chunk_size = 3000
        chunk_overlap = 0
        DB_FAISS_PATH = 'vectorstore/db_faiss/agp'
        documents = get_agp_docs()
    elif mode == 'papers':
        chunk_size = 10000
        chunk_overlap = 100
        DB_FAISS_PATH = 'vectorstore/db_faiss/papers'
        documents = get_paper_docs()
    else:
        chunk_size = 10000
        chunk_overlap = 100
        DB_FAISS_PATH = 'vectorstore/db_faiss/all'
        documents.extend(get_agp_docs())
        documents.extend(get_paper_docs())

    #split the data using RecursiveCharacterTextSplitter
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    texts = text_splitter.split_documents(documents)

    # TODO: try different embeddings? and use it on gpu, use sentence transformer framework directly
    embedding_model = HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2', model_kwargs={'device': 'cuda'})
    # embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

    db = FAISS.from_documents(texts, embedding_model)
    db.save_local(DB_FAISS_PATH)

create_embeddings(mode='all')

# def embed_agp():
#     documents = get_agp_docs()

#     #split the data using RecursiveCharacterTextSplitter
#     text_splitter = RecursiveCharacterTextSplitter(chunk_size=3000, chunk_overlap=0)
#     texts = text_splitter.split_documents(documents)

#     embeddings = HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2', model_kwargs={'device': 'cpu'})

#     # Embeddings into Faiss vactor DB
#     DB_FAISS_PATH = 'vectorstore/db_faiss/agp'

#     db = FAISS.from_documents(texts, embeddings)
#     db.save_local(DB_FAISS_PATH)

# def embed_papers():   
#     documents = get_paper_docs()

#     #split the data using RecursiveCharacterTextSplitter
#     text_splitter = RecursiveCharacterTextSplitter(chunk_size=10000, chunk_overlap=100)
#     texts = text_splitter.split_documents(documents)

#     embeddings = HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2', model_kwargs={'device': 'cpu'})

#     # Embeddings into Faiss vactor DB
#     DB_FAISS_PATH = 'vectorstore/db_faiss/papers'

#     db = FAISS.from_documents(texts, embeddings)
#     db.save_local(DB_FAISS_PATH)

