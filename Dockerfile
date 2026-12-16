FROM python:3.12-slim

WORKDIR /app

# Install dependencies first so Docker can cache this layer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the app code and UI
COPY app.py .
COPY static ./static

EXPOSE 8000

# Credentials come from the .env file at runtime (--env-file), never baked into the image
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
