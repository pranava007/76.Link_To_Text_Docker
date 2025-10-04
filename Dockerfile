# ========= BASE =========
FROM python:3.11-slim

# Prevent interactive tzdata prompts & ensure logs flush
ENV PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DEBIAN_FRONTEND=noninteractive

# System deps: ffmpeg (for moviepy), curl (diagnostics), and basic build tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    curl \
    build-essential \
 && rm -rf /var/lib/apt/lists/*

# Create a non-root user (safer)
RUN useradd -ms /bin/bash appuser
WORKDIR /app

# Copy requirements first (better layer caching)
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY app.py ReelsFuntion.py /app/

# Expose Streamlit port
EXPOSE 8501

# Streamlit needs to bind to 0.0.0.0 inside containers
# Note: we run as non-root
USER appuser

# Optional: place a streamlit config directory for future tweaks
RUN mkdir -p /home/appuser/.streamlit && \
    printf "[server]\nheadless = true\nenableCORS = false\nenableXsrfProtection = false\n" > /home/appuser/.streamlit/config.toml

# Default command
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
