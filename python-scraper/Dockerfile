# 🐍 Python Scraper - RAG-Ready Web Crawler & API Server
# Multi-stage build for optimized production image

# =====================================
# BUILD STAGE - Dependencies Installation
# =====================================
FROM python:3.11-slim AS builder

# 📦 System dependencies ve build tools
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# 🏗️ Work directory oluştur
WORKDIR /app

# 📋 Requirements dosyalarını kopyala (cache optimization)
COPY requirements.txt ./
COPY api-server/requirements.txt ./api-server/
COPY crawler/requirements.txt ./crawler/
COPY scheduling/requirements.txt ./scheduling/

# 🚀 Python dependencies yükle (virtual environment ile)
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# 📦 Ana requirements yükle
RUN pip install --no-cache-dir --upgrade pip setuptools wheel
RUN pip install --no-cache-dir -r requirements.txt

# 🔧 Module-specific requirements yükle
RUN pip install --no-cache-dir -r api-server/requirements.txt
RUN pip install --no-cache-dir -r crawler/requirements.txt  
RUN pip install --no-cache-dir -r scheduling/requirements.txt

# =====================================
# PRODUCTION STAGE - Minimal Runtime
# =====================================
FROM python:3.11-slim AS production

# 📋 Metadata labels
LABEL maintainer="RAG-EksiDuyuru Team"
LABEL version="1.0.0"
LABEL description="Python Scraper with API Server & Scheduler for RAG System"

# 👤 Non-root user oluştur (security best practice)
RUN groupadd -r appuser && useradd -r -g appuser appuser

# 🏗️ Work directory ve permissions
WORKDIR /app
RUN chown -R appuser:appuser /app

# 🐍 Virtual environment'ı production stage'e kopyala
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# 📁 Uygulama kodunu kopyala
COPY --chown=appuser:appuser . .

# 📂 Output directory oluştur ve permissions ayarla
RUN mkdir -p /app/crawler/output && \
    mkdir -p /app/scheduling/logs && \
    mkdir -p /app/api-server/logs && \
    chown -R appuser:appuser /app

# 👤 Non-root user'a geç
USER appuser

# 🌐 Port expose et
EXPOSE 8000

# ⚡ Health check endpoint
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/api/v1/health', timeout=5)" || exit 1

# 🚀 Production entrypoint
# Default: API Server başlat
# Override edilebilir: docker run ... python crawler/crawl_eksiduyuru.py
CMD ["python", "-m", "uvicorn", "api-server.api_server:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]

# =====================================
# 🔧 Alternative Entrypoints (Documentation)
# =====================================
# Crawler çalıştırmak için:
# docker run rag-python-scraper python crawler/crawl_eksiduyuru.py --pages 10

# Scheduler çalıştırmak için:  
# docker run rag-python-scraper python scheduling/enhanced_scheduler.py

# Interactive mode için:
# docker run -it rag-python-scraper bash

# Volume mount örneği (output persistence):
# docker run -v ./output:/app/crawler/output rag-python-scraper

# Environment variables örneği:
# docker run -e API_KEY=your_key -e PAGES=20 rag-python-scraper
