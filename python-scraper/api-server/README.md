# 🌐 Ekşi Duyuru RAG-Ready API Server

> **FastAPI-based REST API with Advanced RAG Integration**

Bu modül, Ekşi Duyuru Crawler'ı uzaktan kontrol etmek ve **RAG sistemlerine otomatik veri akışı** sağlamak için geliştirilmiş enterprise-grade REST API server'dır. Modern Python FastAPI framework'ü kullanılarak oluşturulmuş ve production-ready özellikler içermektedir.

## ✨ Yeni Nesil Özellikler

### 🎯 **RAG Integration (v3.0)**
- **🚀 Single Endpoint Crawl+RAG**: `/api/v1/crawl-and-send` - tek çağrıda tam pipeline
- **📡 Intelligent Data Flow**: Sadece yeni veriler RAG sistemine gönderilir
- **🔄 Retry Mechanism**: Fault-tolerant RAG delivery
- **📊 Real-time Metrics**: Crawl ve RAG gönderim başarı oranları
- **🎯 Vector-Ready Output**: RAG sistemleri için optimize JSON format
- **🌐 Hybrid AI Support**: Ollama + External AI providers integration

### 🌐 **Enterprise REST API**
- **🔐 Bearer Token Auth**: Güvenli API erişimi
- **⚡ Async Background Jobs**: Non-blocking crawl operations
- **📊 Real-time Monitoring**: Live sistem durumu ve metrics
- **📚 Auto-Documentation**: Swagger UI + ReDoc interactive docs
- **🌍 CORS Support**: Web uygulaması entegrasyonu
- **📝 Comprehensive Logging**: Detaylı audit trail

### 🔧 **Advanced Features**
- **🎛️ Job Management**: Background job tracking ve status
- **📤 Data Export**: Flexible veri export options
- **🧪 Mock RAG Server**: Built-in test RAG endpoint
- **📊 Statistics API**: Detailed sistem analytics
- **🔄 Health Checks**: Service durumu monitoring

## 📁 Güncel Dosya Yapısı

```
api-server/                               # 🌐 API Server modülü
├── 📜 README.md                          # Bu dosya - API server dokümantasyonu
├── 📜 API_REHBER.md                      # Türkçe API kullanım kılavuzu
├── 
├── 🐍 Python Core Files
│   ├── api_server.py                     # 🚀 Ana FastAPI server (1050+ satır)
│   ├── mock_rag_server.py                # 🧪 RAG test server (200 satır)
│   ├── send_to_api.py                    # 📤 API utility functions
│   ├── __init__.py                       # Modül export tanımları
│   └── requirements.txt                  # API server bağımlılıkları
│
├── 📊 Configuration & Data
│   ├── postman_collection.json           # Postman test collection
│   ├── export_data.json                  # Sample export data (2.3MB)
│   ├── api_server.log                    # Main API server logs
│   └── mock_rag_server.log               # RAG server logs
│
├── 📚 Examples & Samples
│   └── examples/
│       ├── python_client.py              # 🐍 Python client örneği
│       ├── curl_commands.sh              # 🌐 cURL komut örnekleri
│       └── rag_integration_examples.py   # 🆕 RAG entegrasyon örnekleri
│
└── 🗃️ Generated Data
    └── __pycache__/                      # Python cache files
```

## 🚀 Hızlı Başlangıç

### 1. **📦 Kurulum**

```bash
# API server dizinine git
cd api-server

# Bağımlılıkları yükle
pip install -r requirements.txt

# Crawler modülünü path'e ekle
export PYTHONPATH="../crawler:$PYTHONPATH"
```

### 2. **🎯 Server Başlatma**

```bash
# Geliştirme modu (auto-reload)
PYTHONPATH="../crawler:." python api_server.py

# Alternatif: uvicorn ile
uvicorn api_server:app --host 0.0.0.0 --port 8000 --reload

# Production modu (background)
PYTHONPATH="../crawler:." python api_server.py > api_server.log 2>&1 &
```

### 3. **✅ Sağlık Kontrolü**

```bash
# API server durumu
curl http://localhost:8000/api/v1/health

# Swagger UI (tarayıcıda)
open http://localhost:8000/docs

# ReDoc (tarayıcıda)  
open http://localhost:8000/redoc
```

## 🎯 RAG-Ready API Endpoints

### 🆕 **Advanced RAG Integration**

#### **🚀 Crawl+RAG Single Pipeline**
```http
POST /api/v1/crawl-and-send
Authorization: Bearer admin123
Content-Type: application/json

{
  "target_api": "https://your-rag-system.com/ingest",
  "pages": 10,
  "delay": 1.0,
  "timeout": 300,
  "retry_count": 3
}
```

**Response:**
```json
{
  "success": true,
  "message": "Crawl ve RAG gönderimi başarılı: 145 yeni kayıt işlendi",
  "crawl_job_id": "crawl_20241228_094523_1",
  "crawl_success": true,
  "crawl_records": 145,
  "rag_success": true,
  "rag_records_sent": 145,
  "rag_response_status": 200,
  "target_api": "https://your-rag-system.com/ingest",
  "timestamp": "2024-12-28T09:45:25.123456",
  "duration_seconds": 8.45
}
```

#### **📡 Dedicated RAG Data Send**
```http
POST /api/v1/send-to-rag
Authorization: Bearer admin123
Content-Type: application/json

{
  "target_api": "https://your-rag-system.com/ingest",
  "data_source": "file",
  "source_file": "../crawler/output/eksiduyuru.json",
  "timeout": 120,
  "retry_count": 3
}
```

### 📊 **Core API Endpoints**

#### **🕷️ Crawl Management**
```http
# Crawl işlemi başlat
POST /api/v1/crawl
Authorization: Bearer admin123
{
  "pages": 5,
  "delay": 1.0,
  "use_compression": true,
  "use_database": true,
  "memory_file": "../crawler/output/crawl_memory.json",
  "db_path": "../crawler/output/eksiduyuru.db"
}

# Job durumu sorgula
GET /api/v1/status/{job_id}
Authorization: Bearer admin123

# Tüm job'ları listele
GET /api/v1/jobs
Authorization: Bearer admin123
```

#### **📤 Data Export**
```http
# Veri export et
POST /api/v1/export
Authorization: Bearer admin123
{
  "source": "database",
  "format": "json",
  "filename": "export_data.json",
  "compress": false
}
```

#### **📊 System Monitoring**
```http
# Sistem sağlık durumu
GET /api/v1/health

# Crawler istatistikleri
GET /api/v1/stats
Authorization: Bearer admin123

# Sistem bilgileri
GET /api/v1/info
Authorization: Bearer admin123
```

## 🔐 Authentication & Security

### **🔑 Bearer Token Authentication**

```bash
# API anahtarı ile erişim
curl -H "Authorization: Bearer admin123" \
     http://localhost:8000/api/v1/stats

# Python client
import requests

headers = {"Authorization": "Bearer admin123"}
response = requests.get(
    "http://localhost:8000/api/v1/health",
    headers=headers
)
```

### **🛡️ Security Features**

- **Input Validation**: Pydantic models ile strict validation
- **Rate Limiting**: DOS koruması (gelecek özellik)
- **CORS Policy**: Cross-origin request kontrolü
- **Error Handling**: Secure error messages
- **Audit Logging**: Tüm API çağrıları loglanır

## 🧪 Testing & Development

### **🔧 Mock RAG Server**

Development ve testing için built-in mock RAG server:

```bash
# Mock RAG server'ı başlat
python mock_rag_server.py

# Farklı port ile
python mock_rag_server.py --port 8080

# Mock server endpoint'leri
curl http://localhost:8080/health        # Sağlık kontrolü
curl http://localhost:8080/stats         # Alınan veri istatistikleri
curl -X POST \
     -H "Content-Type: application/json" \
     -d '{"test": "data"}' \
     http://localhost:8080/ingestJson    # Test veri gönderimi
```

### **📚 Test Collections**

#### **Postman Collection**
```bash
# Postman'e import et
# Dosya: postman_collection.json
# 15+ test endpoint'i ile complete API testing
```

#### **Python Test Client**
```python
# examples/python_client.py
from api_client import EksiDuyuruAPIClient

client = EksiDuyuruAPIClient(
    base_url="http://localhost:8000",
    api_key="admin123"
)

# Sağlık kontrolü
health = client.health_check()

# Crawl başlat
job = client.start_crawl(pages=5, delay=1.0)

# RAG'e gönder
result = client.crawl_and_send(
    target_api="http://localhost:8080/ingestJson",
    pages=3
)
```

#### **cURL Test Commands**
```bash
# examples/curl_commands.sh dosyasını çalıştır
chmod +x examples/curl_commands.sh
./examples/curl_commands.sh
```

## 📊 Production Configuration

### **🔧 Environment Variables**

```bash
# .env dosyası oluştur
API_HOST=0.0.0.0
API_PORT=8000
API_KEY=your-secure-api-key
CORS_ORIGINS=["http://localhost:3000", "https://yourdomain.com"]
LOG_LEVEL=INFO
DATABASE_URL=sqlite:///./data/eksiduyuru.db
```

### **🚀 Production Deployment**

```bash
# Production server başlatma
gunicorn api_server:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --access-logfile /var/log/api_server_access.log \
  --error-logfile /var/log/api_server_error.log

# Systemd service file
sudo tee /etc/systemd/system/eksiduyuru-api.service > /dev/null <<EOF
[Unit]
Description=Ekşi Duyuru API Server
After=network.target

[Service]
Type=exec
User=app
Group=app
WorkingDirectory=/opt/eksiduyuru/python-scraper/api-server
Environment=PYTHONPATH="/opt/eksiduyuru/python-scraper/crawler:/opt/eksiduyuru/python-scraper/api-server"
ExecStart=/usr/bin/python3 api_server.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl enable eksiduyuru-api
sudo systemctl start eksiduyuru-api
```

### **🐳 Docker Deployment**

```dockerfile
# Dockerfile (gelecek özellik)
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "api_server.py"]
```

## 🔄 Integration Patterns

### **🤖 RAG System Integration**

#### **Vector Database Integration**
```python
# RAG sisteminiz için örnek entegrasyon
import requests

def sync_to_rag():
    """Günlük RAG sync işlemi"""
    response = requests.post(
        "http://your-api-server.com/api/v1/crawl-and-send",
        json={
            "target_api": "https://pinecone.app/ingest",
            "pages": 10,
            "delay": 1.0
        },
        headers={"Authorization": "Bearer your-api-key"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ {result['rag_records_sent']} kayıt RAG'e gönderildi")
    else:
        print(f"❌ Hata: {response.text}")

# Cron job ile günlük çalıştır
# 0 9 * * * /usr/bin/python3 /path/to/sync_to_rag.py
```

#### **Webhook Integration**
```python
# RAG sistemi webhook receiver
from fastapi import FastAPI

app = FastAPI()

@app.post("/webhook/eksiduyuru")
async def receive_data(data: dict):
    """Ekşi Duyuru verilerini al"""
    entries = data.get("entries", [])
    
    # Vector embedding işlemi
    embeddings = create_embeddings(entries)
    
    # Vector database'e kaydet
    store_in_pinecone(embeddings)
    
    return {"status": "success", "processed": len(entries)}
```

### **🔄 Microservices Integration**

```yaml
# docker-compose.yml (gelecek özellik)
version: '3.8'
services:
  eksiduyuru-api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - PYTHONPATH=/app/crawler:/app/api-server
    volumes:
      - ./data:/app/data
      
  postgres:
    image: postgres:13
    environment:
      POSTGRES_DB: eksiduyuru
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
      
  redis:
    image: redis:6-alpine
    ports:
      - "6379:6379"
```

## 📊 Monitoring & Analytics

### **📈 Performance Metrics**

API server built-in metrics:

```json
{
  "api_stats": {
    "total_requests": 1234,
    "successful_requests": 1200,
    "failed_requests": 34,
    "average_response_time": 0.245,
    "uptime_seconds": 86400
  },
  "crawl_stats": {
    "total_crawls": 45,
    "successful_crawls": 43,
    "total_entries": 15678,
    "average_crawl_time": 8.5
  },
  "rag_stats": {
    "total_rag_sends": 28,
    "successful_rag_sends": 27,
    "total_records_sent": 12456,
    "average_rag_time": 2.1
  }
}
```

### **📊 Health Check Details**

```json
{
  "status": "healthy",
  "timestamp": "2024-12-28T09:45:23.123456",
  "service": "Ekşi Duyuru Crawler API",
  "version": "3.0.0",
  "uptime_seconds": 86400,
  "active_jobs": 2,
  "memory_usage_mb": 156.7,
  "disk_usage_gb": 2.3,
  "dependencies": {
    "crawler_module": "✅ available",
    "database": "✅ connected",
    "filesystem": "✅ writable"
  }
}
```

## 🚨 Error Handling & Troubleshooting

### **❌ Common Error Scenarios**

#### **1. Server Startup Issues**
```bash
# Port zaten kullanımda
Error: [Errno 48] Address already in use

# Çözüm:
lsof -i :8000
kill -9 <PID>

# Veya farklı port kullan:
uvicorn api_server:app --port 8001
```

#### **2. Module Import Errors**
```bash
# ModuleNotFoundError: No module named 'crawler'
# Çözüm:
export PYTHONPATH="../crawler:$PYTHONPATH"
PYTHONPATH="../crawler:." python api_server.py
```

#### **3. RAG Connection Errors**
```json
{
  "error": "RAG API connection failed",
  "details": "Connection timeout to https://rag-system.com/ingest",
  "suggestions": [
    "Check RAG system status",
    "Verify network connectivity", 
    "Increase timeout value",
    "Check API credentials"
  ]
}
```

#### **4. Authentication Errors**
```json
{
  "detail": "Invalid authentication credentials",
  "error_code": "AUTH_001",
  "suggestions": [
    "Check Bearer token",
    "Verify API key is correct",
    "Ensure Authorization header format: 'Bearer <token>'"
  ]
}
```

### **🔧 Debug Mode**

```python
# Debug mode ile detaylı logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Environment variable ile
DEBUG=true python api_server.py

# Manual test endpoint'leri
curl -X GET http://localhost:8000/api/v1/debug/system
curl -X GET http://localhost:8000/api/v1/debug/crawler
```

## 📚 API Documentation

### **📖 Interactive Documentation**

API server çalıştığında otomatik oluşturur:

- **Swagger UI**: `http://localhost:8000/docs`
  - Interactive API explorer
  - Try-it-out functionality  
  - Request/response schemas
  - Authentication testing

- **ReDoc**: `http://localhost:8000/redoc`
  - Clean documentation layout
  - Better for reading
  - Print-friendly format

### **📋 Endpoint Summary**

| Endpoint | Method | Purpose | Auth | RAG-Ready |
|----------|--------|---------|------|-----------|
| `/health` | GET | Sistem durumu | ❌ | - |
| `/docs` | GET | Swagger UI | ❌ | - |
| `/redoc` | GET | ReDoc UI | ❌ | - |
| `/api/v1/crawl` | POST | Crawl başlat | ✅ | - |
| `/api/v1/crawl-and-send` | POST | **Crawl+RAG pipeline** | ✅ | ✅ |
| `/api/v1/send-to-rag` | POST | **RAG'e veri gönder** | ✅ | ✅ |
| `/api/v1/status/{job_id}` | GET | Job durumu | ✅ | - |
| `/api/v1/jobs` | GET | Tüm job'lar | ✅ | - |
| `/api/v1/export` | POST | Veri export | ✅ | ✅ |
| `/api/v1/stats` | GET | İstatistikler | ✅ | ✅ |
| `/api/v1/info` | GET | Sistem bilgisi | ✅ | - |

## 🔮 Future Enhancements

### **🚀 Roadmap v4.0**

- [ ] **WebSocket Support**: Real-time updates
- [ ] **GraphQL API**: Flexible query interface  
- [ ] **Rate Limiting**: Advanced API throttling
- [ ] **Caching Layer**: Redis integration
- [ ] **Batch Operations**: Bulk data processing
- [ ] **Webhook System**: Event-driven notifications
- [ ] **Multi-tenancy**: User-specific data isolation
- [ ] **API Versioning**: Backward compatibility

### **🤖 AI/ML Enhancements**

- [ ] **Smart Scheduling**: AI-powered optimal crawl times
- [ ] **Content Quality Scoring**: ML-based relevance scoring  
- [ ] **Duplicate Detection**: Semantic similarity checking
- [ ] **Auto-categorization**: Content classification
- [ ] **Anomaly Detection**: Unusual pattern identification

## 📞 Support & Community

### **🐛 Issue Reporting**

1. **Check logs**: `tail -f api_server.log`
2. **Test health**: `curl http://localhost:8000/api/v1/health`
3. **Gather info**: Python version, OS, dependencies
4. **Create issue**: With logs and steps to reproduce

### **💡 Feature Requests**

- Open GitHub issue with `enhancement` label
- Describe use case and expected behavior
- Consider backward compatibility
- Provide implementation suggestions

### **🤝 Contributing**

1. Fork repository
2. Create feature branch
3. Add tests for new functionality
4. Update documentation
5. Submit pull request

---

## 📈 Success Metrics

- **✅ RAG-Ready**: Seamless AI system integration
- **✅ Production-Grade**: Enterprise reliability
- **✅ Developer-Friendly**: Comprehensive documentation
- **✅ Performance-Optimized**: Sub-second response times
- **✅ Scalable**: Microservices-ready architecture

---

**🚀 Ekşi Duyuru RAG-Ready API Server - Modern AI uygulamaları için optimize edilmiş veri API'si!**

**Developed with**: FastAPI, Pydantic, Uvicorn  
**Version**: 3.0.0 - RAG Integration  
**Last Updated**: 2024  
**Python Compatibility**: 3.8+  
**AI Integration**: ✅ RAG systems, Vector databases, LLM applications