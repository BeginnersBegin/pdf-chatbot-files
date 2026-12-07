# Chatbot for Your Own PDF (Flask + LangChain + watsonx)

Upload a PDF and ask questions about it. The app uses **Retrieval-Augmented
Generation (RAG)**: it splits the PDF into chunks, turns each chunk into an
embedding, finds the chunks that match your question, and has an LLM answer
from those chunks only.

## How it works

```
PDF ─► PyPDFLoader ─► RecursiveCharacterTextSplitter (1024 chars, 64 overlap)
    ─► all-MiniLM-L6-v2 embeddings ─► Chroma vector store
Question ─► MMR retriever (top 6 chunks) ─► Llama 4 Maverick on IBM watsonx ─► answer
```

| File | Purpose |
|---|---|
| `server.py` | Flask server on port 8000. `GET /` serves the page, `POST /process-document` takes the PDF, `POST /process-message` answers a question |
| `worker.py` | LLM and embedding setup, PDF processing, question answering with chat history |
| `templates/index.html`, `static/` | Chat front end (HTML/CSS/JS): PDF upload, light/dark mode, reset |
| `Dockerfile` | Container build |

## Installation

Tested with **Python 3.10 / 3.11**. Run the three install steps **in this order**.
Each later step overrides versions set by the one before it.

```bash
python3 -m venv my_env
source my_env/bin/activate            # Windows Git Bash: source my_env/Scripts/activate

# 1. Base packages (Flask, Chroma, PDF loader, watsonx SDK, ...)
pip install -r requirements.txt

# 2. Pinned LangChain / Hugging Face versions used by worker.py
pip install "langchain==0.3.27" "langchain-core==0.3.80" "langchain-community==0.3.31" \
  "langchain-huggingface==0.3.1" "langchain-text-splitters==0.3.11" "huggingface-hub==0.36.0" \
  "tokenizers==0.19.1" "transformers==4.43.3" "sentence-transformers==2.7.0" "requests==2.32.5"

# 3. Fix for the requests version conflict (see note below)
pip install "ibm-watsonx-ai==1.3.42" "ibm-cos-sdk==2.14.3"

# Check: should print "No broken requirements found."
pip check
```

> **Note: `requests` dependency conflict**
>
> Without step 3, pip ends with:
>
> ```
> ERROR: pip's dependency resolver does not currently take into account all the packages that are installed...
> ibm-cos-sdk-core 2.13.6 requires requests<2.32.3,>=2.32.0, but you have requests 2.32.5 which is incompatible.
> ```
>
> `ibm-watsonx-ai==1.1.20` from `requirements.txt` pulls in `ibm-cos-sdk-core 2.13.6`,
> which needs `requests` older than 2.32.3. `langchain-community==0.3.31` needs
> `requests` 2.32.5 or newer, so no single version satisfies both. It's only a
> warning and the app still runs, because the Cloud Object Storage client is never used.
> Step 3 removes it: `ibm-watsonx-ai 1.3.42` allows `ibm-cos-sdk 2.14`, which accepts
> `requests` 2.32.4 and newer, and `langchain-ibm 0.3.4` works with that version.

## Run it

```bash
python3 server.py
```
Open http://127.0.0.1:8000 (in the IBM Cloud IDE: **Launch Application → port 8000**),
upload a PDF, and ask questions. If port 8000 is busy, run `fuser -k 8000/tcp` first.

Or with Docker (the Dockerfile runs the same three install steps):
```bash
docker build -t pdf-chatbot .
docker run -p 8000:8000 pdf-chatbot
```

### watsonx credentials

`project_id="skills-network"` only works inside the IBM Skills Network lab.
Elsewhere, pass your own IBM Cloud API key and watsonx project ID to
`ChatWatsonx` in `worker.py` (`apikey=...`, `project_id=...`). Better still,
read them from environment variables, so the key never ends up in Git.

## Changes from the lab code

- **Separate storage for each PDF:** each upload gets its own Chroma collection.
  In the original, a second PDF went into the same collection as the first,
  so answers could mix content from both files.
- **Fresh conversation for each PDF:** chat history is cleared when a new PDF is
  uploaded, so questions about the old file don't leak into the new one.

## Credits

Built while completing the IBM Skills Network guided project
*"Build a Chatbot for Your Data"* (Sina Nazeri, Talha Siddiqui). The front end
and `server.py` come from the project's starter files.

---

## How to get watsonx API key and Project ID

Here, we initialize a language model and its embeddings. Here's a brief description of each section of the script:

- API and Project ID: Watsonx_API and Project_id are variables storing the API key and project ID required to access IBM's cloud services.


- WatsonX LLM parameters Initialization: Inside the function, a dictionary named params is created, which holds various parameters like maximum and minimum number of tokens to generate, temperature (controlling randomness), and others for configuring the generation behavior of the language model.

- Credentials: A dictionary named credentials is defined with the URL of IBM's cloud service and the API key to authenticate requests to the service.
- LLM Initialization: A `ChatWatsonx` instance is created with the model ID `meta-llama/llama-4-maverick-17b-128e-instruct-fp8`, the service URL, the parameters, and the project ID, initializing the language model hub `llm_hub`.


We also initialize embeddings. The embeddings are used to represent text data in a form that machines can understand. They convert human-readable text into numbers (vectors) that capture the semantic meaning of the text.

- The embeddings are initialized using a class called `HuggingFaceEmbeddings` with the pre-trained model named `sentence-transformers/all-MiniLM-L6-v2` list of leaderboard of embeddings are available [here](https://huggingface.co/spaces/mteb/leaderboard). This embedding model has shown a good balance in both performance and speed.

## Get Your Watsonx API and Project ID
Since watsonx is an IBM Cloud service, credentials such as an API key and a project ID are required when accessing from the outside. 

To access the credentials, we've provided a special code for you to claim a USD 200 credit on IBM Cloud at no charge! Here's how to get started:
1. **IBM Cloud Trial Access:**
- Proceed to the "IBM Cloud Trial" section for the unique code and detailed instructions.
![](https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBMSkillsNetwork-GPXX0XPBEN/ezgif.com-video-to-gif-converted.gif)
- Follow these instructions to sign up for a non-expiring Lite account at IBM Cloud, which includes the USD 200 credit.
![](https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBMSkillsNetwork-GPXX0XPBEN/ezgif.com-video-to-gif-converted%20%281%29.gif)
2. **Create Your Watsonx Project:**
- Sign in to [IBM watsonx](https://dataplatform.cloud.ibm.com/registration/stepone?utm_source=skills_network&utm_content=in_lab_content_link&utm_id=Lab-test1_v1_1702536549&context=wx&apps=data_science_experience%2Cwatson_data_platform%2Ccos) and [create a project](https://dataplatform.cloud.ibm.com/projects/?utm_source=skills_network&utm_content=in_lab_content_link&utm_id=Lab-test1_v1_1702536549&context=wx).
![Getting IBM watsonx project ID](https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBMSkillsNetwork-GPXX0PPIEN/createProject.gif)
- Inside your project on watsonx, navigate to `Manage` > `General` to find your project ID for your later use.
![Create a project ID](https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBMSkillsNetwork-GPXX0XPBEN/id.gif)
3. **Associate Watson Machine Learning Service:**
After you create a project, you can go to the project’s `Manage` tab > select the `Services and integrations` page > click `Associate Service` > add the `Watson Machine Learning` service to it.
![](https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBMSkillsNetwork-GPXX0PPIEN/associate.gif)
4. **Generate IBM Cloud User API Key:**
Lastly, you can follow the below demonstration to create/get your [IBM Cloud user API key](https://cloud.ibm.com/iam/apikeys?utm_source=skills_network&utm_content=in_lab_content_link&utm_id=Lab-test1_v1_1702536549). Be sure to write your API key down somewhere right after you create it, because you won’t be able to see it again!

![Getting IBM cloud user API key](https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBMSkillsNetwork-GPXX0PPIEN/ezgif.com-video-to-gif.gif)
