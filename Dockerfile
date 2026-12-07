# Use Python 3.10 base image
FROM python:3.10

# Set working directory
WORKDIR /app

# Copy all project files
COPY . .

# Install dependencies from requirements.txt, then the pinned LangChain / Hugging Face versions,
# then newer IBM SDK versions that accept requests 2.32.5 (fixes the requests conflict)
RUN pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir \
       langchain==0.3.27 \
       langchain-core==0.3.80 \
       langchain-community==0.3.31 \
       langchain-huggingface==0.3.1 \
       langchain-text-splitters==0.3.11 \
       huggingface-hub==0.36.0 \
       tokenizers==0.19.1 \
       transformers==4.43.3 \
       sentence-transformers==2.7.0 \
       requests==2.32.5 \
    && pip install --no-cache-dir "ibm-watsonx-ai==1.3.42" "ibm-cos-sdk==2.14.3"

# Flask runs on port 8000
EXPOSE 8000

# Run the server
CMD ["python", "-u", "server.py"]
