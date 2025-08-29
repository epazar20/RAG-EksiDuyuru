# 🚀 RAG-EksiDuyuru: AI-Powered Knowledge Base System

> **Complete RAG (Retrieval-Augmented Generation) pipeline for Turkish content** - Web scraping, vector storage, and intelligent Q&A system powered by local LLMs.

[![Docker](https://img.shields.io/badge/Docker-Ready-blue?logo=docker)](https://docker.com)
[![Python](https://img.shields.io/badge/Python-3.11+-green?logo=python)](https://python.org)
[![Java](https://img.shields.io/badge/Java-21+-orange?logo=openjdk)](https://openjdk.org)
[![Spring Boot](https://img.shields.io/badge/Spring%20Boot-3.3.2-brightgreen?logo=springboot)](https://spring.io/projects/spring-boot)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-teal?logo=fastapi)](https://fastapi.tiangolo.com)
[![RAG](https://img.shields.io/badge/RAG-Enabled-purple)](https://en.wikipedia.org/wiki/Retrieval-augmented_generation)

## 🎯 Project Overview

**RAG-EksiDuyuru** is a comprehensive AI-powered knowledge base system that scrapes Turkish web content, processes it into vector embeddings, and provides intelligent question-answering through a RAG (Retrieval-Augmented Generation) pipeline.

### 🔥 **Key Features**

- **🐍 Python Web Scraper**: Intelligent crawler with incremental updates
- **☕ Spring Boot RAG API**: Vector search and LLM-powered Q&A  
- **🧠 Hybrid LLM Support**: Local Ollama + External AI providers
- **📊 Vector Database**: Qdrant for high-performance similarity search
- **🐳 Docker Ecosystem**: Full containerization with service orchestration
- **⚡ Real-time API**: FastAPI + Spring Boot REST endpoints
- **📅 Intelligent Scheduling**: Automated crawling with cron-like scheduling
- **🌐 External AI Integration**: Support for external AI providers (DeepSeek, etc.)
- **🔄 End-to-End Pipeline**: Data collection → Processing → AI-powered answers

## 📦 Project Structure

```
RAG-EksiDuyuru/                           # 🏠 Project root
├── 📄 README.md                          # This comprehensive guide
├── 📄 docker-compose.yml                 # 🐳 Multi-service orchestration
├── 📄 .gitignore                         # 🚫 Git ignore rules
├── 📄 .dockerignore                      # 🐳 Docker ignore rules
│
├── 🐍 python-scraper/                    # Python-based web scraper & API
│   ├── 📄 README.md                      # Python scraper documentation  
│   ├── 📄 Dockerfile                     # 🐳 Python service container
│   ├── 📄 .dockerignore                  # 🐳 Python-specific ignores
│   └── 📄 requirements.txt               # 📦 Python dependencies
│
├── ☕ spring-boot-backend/               # Java Spring Boot RAG API
│   ├── 📄 README.md                      # Spring Boot documentation
│   ├── 📄 Dockerfile                     # 🐳 Java service container  
│   ├── 📄 .dockerignore                  # 🐳 Java-specific ignores
│   └── 📄 pom.xml                        # 📦 Maven dependencies
│
└── 🐳 Docker Infrastructure/             # Container orchestration
    ├── 📊 Qdrant Vector Database         # High-performance vector storage
    ├── 🧠 Ollama LLM Service             # Local language model server
    ├── 🌐 Custom Docker Network          # Inter-service communication
    └── 💾 Persistent Volumes            # Data persistence across restarts
```

## 🚀 Quick Start

### **🔧 Prerequisites**

- **Docker & Docker Compose**: Latest version
- **Git**: For repository cloning
- **Minimum 8GB RAM**: For LLM models
- **20GB Free Disk**: For models and vector storage

### **⚡ One-Command Setup**

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/RAG-EksiDuyuru.git
cd RAG-EksiDuyuru

# Start entire ecosystem
docker-compose up --build -d

# Check all services are healthy
docker-compose ps
```

### **📊 Service Endpoints**

Once all containers are running:

| Service | URL | Description |
|---------|-----|-------------|
| 🐍 **Python Scraper API** | http://localhost:8000 | FastAPI web scraper & automation |
| ☕ **Spring Boot RAG API** | http://localhost:8080 | Java-based Q&A and vector search |
| 📊 **Qdrant Vector DB** | http://localhost:6333 | Vector database web UI |
| 🧠 **Ollama LLM** | http://localhost:11434 | Local LLM model server |

## 🔄 Complete Workflow

### **1️⃣ Data Collection Phase**

```bash
# Start crawling and send to RAG
curl -X POST http://localhost:8000/api/v1/crawl-and-send \
  -H "Authorization: Bearer admin123" \
  -H "Content-Type: application/json" \
  -d '{"target_api": "http://kb-api:8080/ingestJson", "pages": 5}'
```

### **2️⃣ AI Q&A Phase**

```bash
# Ask intelligent questions
curl -X POST http://localhost:8080/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Yapay zeka hakkında ne biliyorsun?"}'
```

### **🧪 End-to-End Testing**

Comprehensive testing guide with real examples:
📄 **[END_TO_END_RAG_TEST_GUIDE.md](./END_TO_END_RAG_TEST_GUIDE.md)** - Complete testing documentation

## ⚙️ Configuration

### **🐳 Docker Environment Variables**

| Service | Variable | Default | Description |
|---------|----------|---------|-------------|
| **Python Scraper** | `API_KEY` | `admin123` | FastAPI authentication token |
| | `DEFAULT_PAGES` | `5` | Default crawl page count |
| **Spring Boot** | `QDRANT_URL` | `http://qdrant:6333` | Vector database URL |
| | `OLLAMA_URL` | `http://ollama:11434` | LLM service URL |
| | `LLM_PROVIDER` | `external` | LLM provider: `ollama` or `external` |
| | `EXTERNAL_AI_URL` | `localhost:8082/...` | External AI provider API endpoint |

## 🧪 Development & Testing

### **🔧 Local Development**

```bash
# Python scraper development
cd python-scraper
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Spring Boot development
cd spring-boot-backend
mvn spring-boot:run
```

### **🐳 Container Development**

```bash
# Rebuild specific service
docker-compose build python-scraper
docker-compose up python-scraper -d

# View logs
docker-compose logs -f python-scraper
docker-compose logs -f kb-api
```

## 🚨 Troubleshooting

### **Common Issues & Solutions**

#### **🐳 Docker Issues**

```bash
# Out of memory errors
# Solution: Increase Docker memory to 8GB+

# Port conflicts
lsof -i :8000  # Python scraper
lsof -i :8080  # Spring Boot

# Container startup failures
docker-compose down
docker system prune -f
docker-compose up --build
```

#### **🤖 AI/LLM Issues**

```bash
# Ollama models not found
docker-compose exec ollama ollama pull llama3:8b
docker-compose exec ollama ollama pull nomic-embed-text
```

## 📄 License

This project is licensed under the **MIT License**.

---

**🚀 RAG-EksiDuyuru: Production-ready AI knowledge base system for Turkish content!**

**Tech Stack**: Python, Java, Docker, Ollama, Qdrant, FastAPI, Spring Boot, External AI Providers  
**Status**: ✅ **Production Ready** - Full Docker deployment with hybrid AI support  

**🔥 Latest Updates:**
- ✅ External AI Provider Integration (DeepSeek, GPT-4, Claude)
- ✅ Hybrid LLM Support (Local + Cloud)
- ✅ Enhanced Docker Networking
- ✅ Complete E2E Testing

**Start building your AI knowledge base today! 🎉**