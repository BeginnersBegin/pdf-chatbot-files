import os
import uuid
import torch
import logging

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

from langchain_core.prompts import PromptTemplate  # Updated import per deprecation notice
from langchain.chains import RetrievalQA
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ibm import ChatWatsonx

# Check for GPU availability and set the appropriate device for computation.
DEVICE = "cuda:0" if torch.cuda.is_available() else "cpu"

# Global variables
conversation_retrieval_chain = None
chat_history = []
llm_hub = None
embeddings = None

# placeholder for Watsonx_API and Project_id incase you need to use the code outside this environment
Watsonx_API = "Your WatsonX API"
Project_id = "Your Project ID"


# Function to initialize the language model and its embeddings
def init_llm():
    global llm_hub, embeddings

    logger.info("Initializing ChatWatsonx and embeddings...")

    # Llama Model Configuration
    MODEL_ID = "meta-llama/llama-4-maverick-17b-128e-instruct-fp8"
    WATSONX_URL = "https://us-south.ml.cloud.ibm.com"
    PROJECT_ID = "skills-network"

    # Model parameters
    model_parameters = {
        "max_tokens": 256,
        "temperature": 0.1,
    }

    # Initialize Watsonx LLM
    llm_hub = ChatWatsonx(
        model_id=MODEL_ID,
        url=WATSONX_URL,
        project_id=PROJECT_ID,
        params=model_parameters,
    )
    logger.debug("ChatWatsonx initialized: %s", llm_hub)

    # Initialize embeddings using a pre-trained model to represent the text data
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": DEVICE},
    )
    logger.debug("Embeddings initialized with device: %s", DEVICE)


# Function to process a PDF document
def process_document(document_path):
    global conversation_retrieval_chain, chat_history

    # New document = fresh conversation (otherwise old Q&A leaks into new answers)
    chat_history = []

    logger.info("Loading document from path: %s", document_path)

    # Load the document
    loader = PyPDFLoader(document_path)
    documents = loader.load()
    logger.debug("Loaded %d document(s)", len(documents))

    # Split the document into chunks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1024, chunk_overlap=64)
    texts = text_splitter.split_documents(documents)
    logger.debug("Document split into %d text chunks", len(texts))

    # Create an embeddings database using Chroma from the split text chunks
    logger.info("Initializing Chroma vector store from documents...")
    # Unique collection per upload, so chunks from an earlier PDF are not searched too
    db = Chroma.from_documents(
        texts, embedding=embeddings, collection_name=f"doc_{uuid.uuid4().hex}"
    )
    logger.debug("Chroma vector store initialized.")

    # Optional: Log available collections
    try:
        collections = db._client.list_collections()  # _client is internal; adjust if needed
        logger.debug("Available collections in Chroma: %s", collections)
    except Exception as e:
        logger.warning("Could not retrieve collections from Chroma: %s", e)

    # Build the QA chain, which utilizes the LLM and retriever for answering questions
    conversation_retrieval_chain = RetrievalQA.from_chain_type(
        llm=llm_hub,
        chain_type="stuff",
        retriever=db.as_retriever(search_type="mmr", search_kwargs={'k': 6, 'lambda_mult': 0.25}),
        return_source_documents=False,
        input_key="question",
    )
    logger.info("RetrievalQA chain created successfully.")


# Function to process a user prompt
def process_prompt(prompt):
    global conversation_retrieval_chain
    global chat_history

    logger.info("Processing prompt: %s", prompt)
    if chat_history:
        history_text = "\n".join(f"Q: {q}\nA: {a}" for q, a in chat_history[-3:])
        full_prompt = f"Previous conversation:\n{history_text}\n\nNew question: {prompt}"
    else:
        full_prompt = prompt

    # Query the model using the .invoke() method
    output = conversation_retrieval_chain.invoke({"question": full_prompt})
    answer = output["result"]
    logger.debug("Model response: %s", answer)

    # Update the chat history
    chat_history.append((prompt, answer))
    logger.debug("Chat history updated. Total exchanges: %d", len(chat_history))

    # Return the model's response
    return answer


# Initialize the language model
init_llm()
logger.info("LLM and embeddings initialization complete.")
