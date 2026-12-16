import os
import uuid

from dotenv import load_dotenv

load_dotenv()  # Load AZURE_* variables from a local .env file

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

ENDPOINT = os.environ["AZURE_AI_PROJECT_ENDPOINT"]
AGENT_NAME = os.environ["AZURE_AGENT_NAME"]

app = FastAPI(title="Azure Agent Chatbot")
conversations = {}

@app.middleware("http")
async def no_cache(request: Request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response

credential = DefaultAzureCredential()
project_client = AIProjectClient(
    endpoint=ENDPOINT,
    credential=credential,
    allow_preview=True,
)
openai_client = project_client.get_openai_client(agent_name=AGENT_NAME)


@app.get("/health")
def health():
    return {"status": "ok", "agent": AGENT_NAME}


@app.post("/api/chat")
async def chat(request: Request):
    body = await request.json()
    message = body.get("message", "").strip()
    conversation_id = body.get("conversation_id")
    if not message:
        return JSONResponse({"error": "Message is required."}, status_code=400)

    def call_agent(conversation_id):
        conversation = (
            openai_client.conversations.retrieve(conversation_id)
            if conversation_id
            else openai_client.conversations.create()
        )
        response = openai_client.responses.create(
            conversation=conversation.id,
            input=[{"role": "user", "content": message}],
        )
        return conversation.id, response.output_text

    try:
        conversation_id, output_text = call_agent(conversation_id)
    except Exception:
        # Retry once with a new conversation, for example if a cached conversation expired.
        if not conversation_id:
            raise
        conversations.pop(conversation_id, None)
        conversation_id, output_text = call_agent(None)

    conversations[conversation_id] = conversation_id
    return {"conversation_id": conversation_id, "reply": output_text}


app.mount("/", StaticFiles(directory="static", html=True), name="static")