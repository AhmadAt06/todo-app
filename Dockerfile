FROM python:3.12-slim

# Shown as the package description on GitHub.
LABEL org.opencontainers.image.description="Simple to-do API - Ahmad Ataya (20222022607) & Elıs Azmioğlu (20222022633)"

WORKDIR /app

# Install dependencies first so Docker can cache this layer.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Run as a normal user, not root.
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000

# Access logs are turned off because the app writes its own JSON logs.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
