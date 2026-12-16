# Azure Agent Chatbot

A minimal chat UI with a FastAPI backend that calls the **demo-agent** in your Azure AI project. Conversation IDs are reused for follow-up messages. Runs entirely locally — no Databricks required.

## Run locally

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Create your `.env` file (already created from the template) and fill in your Azure service principal credentials:

   | Variable | Value |
   | --- | --- |
   | AZURE_AI_PROJECT_ENDPOINT | Azure AI Foundry project endpoint |
   | AZURE_AGENT_NAME | Agent name (e.g. `demo-agent`) |
   | AZURE_TENANT_ID | Azure AD tenant ID |
   | AZURE_CLIENT_ID | Service principal (client) ID |
   | AZURE_CLIENT_SECRET | Service principal secret |

3. Start the app:

   ```bash
   uvicorn app:app --reload --port 8000
   ```

4. Open http://localhost:8000

## Run with Docker

1. Build the image:

   ```bash
   docker build -t azure-agent-chatbot .
   ```

2. Run the container, passing your `.env` file at runtime (credentials are never baked into the image):

   ```bash
   docker run --rm -p 8000:8000 --env-file .env azure-agent-chatbot
   ```

3. Open http://localhost:8000

## Notes

- Variables are loaded from `.env` at startup via `python-dotenv`; `DefaultAzureCredential` picks up the tenant/client/secret values automatically.
- `.env` is listed in `.gitignore` — never commit it.
- The service principal needs permission to use the Azure AI project and agent.