# 🌐 Ekşi Duyuru Crawler - API Rehber Dokümantasyonu

Bu dokümantasyon, Ekşi Duyuru Crawler API'sinin kullanımı için kapsamlı bir rehberdir. API endpoint'leri, authentication, request/response modelleri ve kullanım örnekleri içerir.

## 📋 İçindekiler

1. [Genel Bakış](#genel-bakış)
2. [Kurulum ve Başlatma](#kurulum-ve-başlatma)
3. [Authentication](#authentication)
4. [API Endpoint'leri](#api-endpointleri)
5. [Request/Response Modelleri](#requestresponse-modelleri)
6. [Kullanım Örnekleri](#kullanım-örnekleri)
7. [Hata Yönetimi](#hata-yönetimi)
8. [Test ve Debug](#test-ve-debug)
9. [Güvenlik](#güvenlik)
10. [Performans](#performans)

## 🎯 Genel Bakış

### API Amacı
Ekşi Duyuru Crawler API, web scraping işlemlerini uzaktan kontrol etmek için geliştirilmiş RESTful bir API'dir. Bu API sayesinde:

- ✅ Crawl işlemlerini uzaktan başlatabilirsiniz
- ✅ İşlem durumunu takip edebilirsiniz
- ✅ Sistem istatistiklerini alabilirsiniz
- ✅ Veri dışa aktarma işlemlerini yapabilirsiniz
- ✅ Log dosyalarını görüntüleyebilirsiniz

### Teknik Özellikler
- **Framework**: FastAPI (Python)
- **Protocol**: HTTP/HTTPS
- **Data Format**: JSON
- **Authentication**: Bearer Token (API Key)
- **Port**: 8000 (varsayılan)
- **CORS**: Aktif (tüm origin'ler)

## 🚀 Kurulum ve Başlatma

### 1. Gereksinimler
```bash
# Python 3.8+ gerekli
python3 --version

# Gerekli paketleri yükle
cd api-server
pip install -r requirements.txt
```

### 2. API Server'ı Başlat
```bash
# Development modunda
uvicorn api_server:app --host 0.0.0.0 --port 8000 --reload

# Production modunda
uvicorn api_server:app --host 0.0.0.0 --port 8000
```

### 3. Erişim Kontrolü
```bash
# Health check (authentication gerekmez)
curl http://localhost:8000/api/v1/health

# Swagger UI
http://localhost:8000/docs

# ReDoc
http://localhost:8000/redoc
```

## 🔐 Authentication

### API Key Sistemi
API, Bearer token tabanlı authentication kullanır. Her request'te `Authorization` header'ında API key belirtilmelidir.

#### Mevcut API Key'ler
```json
{
  "admin": "admin123",      // Tam yetki
  "user": "user123",        // Sınırlı yetki
  "readonly": "readonly123" // Sadece okuma
}
```

#### Request Header Örneği
```http
Authorization: Bearer admin123
Content-Type: application/json
```

#### cURL Örneği
```bash
curl -H "Authorization: Bearer admin123" \
     -H "Content-Type: application/json" \
     http://localhost:8000/api/v1/status
```

## 📡 API Endpoint'leri

### 1. Health Check
**Endpoint**: `GET /api/v1/health`  
**Authentication**: Gerekmez  
**Açıklama**: API server'ın sağlık durumunu kontrol eder

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00",
  "service": "Ekşi Duyuru Crawler API",
  "version": "1.0.0"
}
```

### 2. Sistem Durumu
**Endpoint**: `GET /api/v1/status`  
**Authentication**: Gerekli  
**Açıklama**: Sistem durumu, memory kullanımı ve veritabanı durumu

**Response**:
```json
{
  "status": "healthy",
  "uptime": "API server çalışıyor",
  "memory_usage": {
    "total_entries": 1500,
    "memory_size": 2048576,
    "compression_status": "Aktif"
  },
  "database_status": {
    "active": true,
    "total_entries": 1500,
    "total_answers": 8500,
    "database_size": 5242880
  },
  "active_jobs": 2,
  "last_crawl": "2024-01-15T10:25:00"
}
```

### 3. Crawl İşlemi Başlat
**Endpoint**: `POST /api/v1/crawl`  
**Authentication**: Gerekli  
**Açıklama**: Yeni bir crawl işlemi başlatır

**Request Body**:
```json
{
  "pages": 10,
  "delay": 1.5,
  "use_compression": true,
  "use_database": true,
  "memory_file": "../crawler/output/crawl_memory.json",
  "db_path": "../crawler/output/eksiduyuru.db"
}
```

**Response**:
```json
{
  "job_id": "crawl_20240115_103000_1",
  "status": "started",
  "message": "Crawl işlemi başlatıldı: 10 sayfa",
  "timestamp": "2024-01-15T10:30:00",
  "estimated_duration": "25 saniye"
}
```

### 4. Crawl Durumu
**Endpoint**: `GET /api/v1/crawl/{job_id}`  
**Authentication**: Gerekli  
**Açıklama**: Belirli bir crawl işleminin durumunu getirir

**Response**:
```json
{
  "job_id": "crawl_20240115_103000_1",
  "status": "running",
  "progress": {
    "current_page": 5,
    "total_pages": 10,
    "entries_processed": 250
  },
  "start_time": "2024-01-15T10:30:00",
  "end_time": null,
  "error_message": null
}
```

### 5. Crawl İşleri Listesi
**Endpoint**: `GET /api/v1/crawl`  
**Authentication**: Gerekli  
**Açıklama**: Tüm crawl işlerini listeler

**Response**:
```json
[
  {
    "job_id": "crawl_20240115_103000_1",
    "status": "completed",
    "progress": {},
    "start_time": "2024-01-15T10:30:00",
    "end_time": "2024-01-15T10:32:15",
    "error_message": null
  }
]
```

### 6. Crawl İşlemini İptal Et
**Endpoint**: `DELETE /api/v1/crawl/{job_id}`  
**Authentication**: Gerekli  
**Açıklama**: Belirli bir crawl işlemini iptal eder

**Response**:
```json
{
  "message": "İş crawl_20240115_103000_1 iptal edildi"
}
```

### 7. Veri Dışa Aktar
**Endpoint**: `POST /api/v1/export`  
**Authentication**: Gerekli  
**Açıklama**: Crawl edilen verileri dışa aktarır

**Request Body**:
```json
{
  "output_file": "export_data.json",
  "use_compression": true,
  "format": "json"
}
```

**Response**:
```json
{
  "message": "Veri başarıyla dışa aktarıldı",
  "file": "export_data.json.gz",
  "file_size": 1048576,
  "compression": true
}
```

### 8. Crawler İstatistikleri
**Endpoint**: `GET /api/v1/stats`  
**Authentication**: Gerekli  
**Açıklama**: Crawler'ın detaylı istatistiklerini getirir

**Response**:
```json
{
  "memory_stats": {
    "total_entries_in_memory": 1500,
    "new_entries": 50,
    "updated_entries": 25,
    "skipped_entries": 1425,
    "memory_size": 2048576,
    "compression_status": "Aktif"
  },
  "database_stats": {
    "total_entries": 1500,
    "total_answers": 8500,
    "database_size": 5242880
  },
  "active_jobs_count": 2,
  "total_jobs_count": 15,
  "api_uptime": "API server çalışıyor"
}
```

### 9. Log Dosyası
**Endpoint**: `GET /api/v1/logs?lines=100`  
**Authentication**: Gerekli  
**Açıklama**: API server log dosyasından son N satırı getirir

**Query Parameters**:
- `lines`: Getirilecek satır sayısı (varsayılan: 100)

**Response**:
```json
{
  "message": "Son 100 satır log",
  "total_lines": 1500,
  "requested_lines": 100,
  "content": [
    "2024-01-15 10:30:00 - INFO - Yeni crawl işlemi başlatıldı",
    "2024-01-15 10:30:01 - INFO - Sayfa 1 işleniyor..."
  ]
}
```

## 📊 Request/Response Modelleri

### CrawlRequest Model
```python
class CrawlRequest(BaseModel):
    pages: int = Field(default=5, ge=1, le=100)
    delay: float = Field(default=1.0, ge=0.1, le=10.0)
    use_compression: bool = Field(default=True)
    use_database: bool = Field(default=True)
    memory_file: str = Field(default="crawl_memory.json")
    db_path: str = Field(default="eksiduyuru.db")
```

### CrawlResponse Model
```python
class CrawlResponse(BaseModel):
    job_id: str
    status: str
    message: str
    timestamp: datetime
    estimated_duration: Optional[str]
```

### SystemStatus Model
```python
class SystemStatus(BaseModel):
    status: str
    uptime: str
    memory_usage: Dict[str, Any]
    database_status: Dict[str, Any]
    active_jobs: int
    last_crawl: Optional[datetime]
```

## 💡 Kullanım Örnekleri

### 1. Python Client
```python
import requests

# API client sınıfı
class CrawlerAPIClient:
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def start_crawl(self, pages: int = 5, delay: float = 1.0):
        """Crawl işlemi başlat"""
        data = {
            "pages": pages,
            "delay": delay,
            "use_compression": True,
            "use_database": True
        }
        
        response = requests.post(
            f"{self.base_url}/api/v1/crawl",
            headers=self.headers,
            json=data
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Crawl başlatılamadı: {response.status_code}")
    
    def get_status(self, job_id: str):
        """Crawl durumunu al"""
        response = requests.get(
            f"{self.base_url}/api/v1/crawl/{job_id}",
            headers=self.headers
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Durum alınamadı: {response.status_code}")

# Kullanım
client = CrawlerAPIClient("http://localhost:8000", "admin123")

# Crawl başlat
job = client.start_crawl(pages=10, delay=1.5)
print(f"Job ID: {job['job_id']}")

# Durumu kontrol et
status = client.get_status(job['job_id'])
print(f"Durum: {status['status']}")
```

### 2. JavaScript/Node.js Client
```javascript
class CrawlerAPIClient {
    constructor(baseUrl, apiKey) {
        this.baseUrl = baseUrl;
        this.headers = {
            'Authorization': `Bearer ${apiKey}`,
            'Content-Type': 'application/json'
        };
    }
    
    async startCrawl(pages = 5, delay = 1.0) {
        const response = await fetch(`${this.baseUrl}/api/v1/crawl`, {
            method: 'POST',
            headers: this.headers,
            body: JSON.stringify({
                pages,
                delay,
                use_compression: true,
                use_database: true
            })
        });
        
        if (!response.ok) {
            throw new Error(`Crawl başlatılamadı: ${response.status}`);
        }
        
        return await response.json();
    }
    
    async getStatus(jobId) {
        const response = await fetch(`${this.baseUrl}/api/v1/crawl/${jobId}`, {
            headers: this.headers
        });
        
        if (!response.ok) {
            throw new Error(`Durum alınamadı: ${response.status}`);
        }
        
        return await response.json();
    }
}

// Kullanım
const client = new CrawlerAPIClient('http://localhost:8000', 'admin123');

// Crawl başlat
client.startCrawl(10, 1.5)
    .then(job => {
        console.log(`Job ID: ${job.job_id}`);
        return client.getStatus(job.job_id);
    })
    .then(status => {
        console.log(`Durum: ${status.status}`);
    })
    .catch(error => {
        console.error('Hata:', error);
    });
```

### 3. cURL Komutları
```bash
# Health check
curl http://localhost:8000/api/v1/health

# Sistem durumu
curl -H "Authorization: Bearer admin123" \
     http://localhost:8000/api/v1/status

# Crawl başlat
curl -X POST \
     -H "Authorization: Bearer admin123" \
     -H "Content-Type: application/json" \
     -d '{"pages": 5, "delay": 1.0}' \
     http://localhost:8000/api/v1/crawl

# Crawl durumu
curl -H "Authorization: Bearer admin123" \
     http://localhost:8000/api/v1/crawl/crawl_20240115_103000_1

# Veri dışa aktar
curl -X POST \
     -H "Authorization: Bearer admin123" \
     -H "Content-Type: application/json" \
     -d '{"output_file": "export.json", "use_compression": true}' \
     http://localhost:8000/api/v1/export
```

## ⚠️ Hata Yönetimi

### HTTP Status Kodları
- **200**: Başarılı
- **400**: Bad Request (geçersiz parametreler)
- **401**: Unauthorized (geçersiz API key)
- **404**: Not Found (endpoint veya kaynak bulunamadı)
- **500**: Internal Server Error (sunucu hatası)

### Hata Response Formatı
```json
{
  "detail": "Hata mesajı açıklaması",
  "timestamp": "2024-01-15T10:30:00"
}
```

### Yaygın Hatalar ve Çözümleri

#### 1. Authentication Hatası (401)
```json
{
  "detail": "Geçersiz API key",
  "headers": {"WWW-Authenticate": "Bearer"}
}
```
**Çözüm**: Geçerli API key kullanın

#### 2. Validation Hatası (400)
```json
{
  "detail": [
    {
      "loc": ["body", "pages"],
      "msg": "ensure this value is greater than 0",
      "type": "value_error.number.not_gt"
    }
  ]
}
```
**Çözüm**: Request parametrelerini kontrol edin

#### 3. Resource Not Found (404)
```json
{
  "detail": "İş bulunamadı"
}
```
**Çözüm**: Geçerli job ID kullanın

## 🧪 Test ve Debug

### 1. API Test Client
```bash
# Test client'ı çalıştır
cd api-server
python3 api_client.py
```

### 2. Swagger UI
- **URL**: `http://localhost:8000/docs`
- **Özellikler**: Interactive API documentation
- **Test**: Endpoint'leri doğrudan test edebilirsiniz

### 3. ReDoc
- **URL**: `http://localhost:8000/redoc`
- **Özellikler**: Detaylı API dokümantasyonu

### 4. Log Dosyaları
```bash
# API server log'ları
tail -f api_server.log

# Crawler log'ları
tail -f ../crawler/output/crawl.log
```

### 5. Health Check
```bash
# Basit health check
curl http://localhost:8000/api/v1/health

# Detaylı sistem durumu
curl -H "Authorization: Bearer admin123" \
     http://localhost:8000/api/v1/status
```

## 🔒 Güvenlik

### 1. API Key Güvenliği
- ✅ Güçlü API key'ler kullanın
- ✅ API key'leri düzenli olarak değiştirin
- ✅ Production'da environment variable kullanın
- ❌ API key'leri kod içinde hardcode etmeyin

### 2. Network Güvenliği
- ✅ HTTPS kullanın (production'da)
- ✅ Firewall ile port erişimini kısıtlayın
- ✅ Sadece gerekli IP'lere erişim verin

### 3. Rate Limiting
- ⚠️ Şu anda rate limiting yok
- 💡 Production'da rate limiting ekleyin
- 💡 IP bazlı kısıtlamalar ekleyin

### 4. Input Validation
- ✅ Tüm input'lar validate edilir
- ✅ SQL injection koruması (SQLite)
- ✅ XSS koruması (JSON response)

## 📈 Performans

### 1. Response Time Hedefleri
- **Health Check**: < 100ms
- **Status Endpoints**: < 500ms
- **Crawl Start**: < 1000ms
- **Export**: < 5000ms (dosya boyutuna bağlı)

### 2. Concurrent Request Desteği
- **FastAPI**: Async/await desteği
- **Background Tasks**: Crawl işlemleri arka planda
- **Multiple Jobs**: Aynı anda birden fazla crawl işi

### 3. Memory Kullanımı
- **API Server**: ~50-100MB
- **Crawler**: ~100-500MB (veri miktarına bağlı)
- **Database**: ~10-100MB (entry sayısına bağlı)

### 4. Scalability
- **Horizontal**: Birden fazla API instance
- **Vertical**: Daha güçlü sunucu
- **Load Balancing**: Nginx/Apache ile

## 🚀 Gelişmiş Kullanım

### 1. Monitoring ve Alerting
```python
import time
import requests

def monitor_api_health():
    """API sağlığını sürekli izle"""
    while True:
        try:
            response = requests.get("http://localhost:8000/api/v1/health")
            if response.status_code != 200:
                print(f"⚠️ API sağlık sorunu: {response.status_code}")
            else:
                print("✅ API sağlıklı")
        except Exception as e:
            print(f"❌ API erişim hatası: {e}")
        
        time.sleep(60)  # 1 dakika bekle

# Monitoring başlat
monitor_api_health()
```

### 2. Automated Crawl Scheduler
```python
import schedule
import time
from crawler_api_client import CrawlerAPIClient

def daily_crawl():
    """Günlük crawl işlemi"""
    client = CrawlerAPIClient("http://localhost:8000", "admin123")
    
    try:
        job = client.start_crawl(pages=5, delay=1.0)
        print(f"Günlük crawl başlatıldı: {job['job_id']}")
    except Exception as e:
        print(f"Günlük crawl hatası: {e}")

# Günlük crawl zamanla
schedule.every().day.at("09:00").do(daily_crawl)

# Scheduler'ı çalıştır
while True:
    schedule.run_pending()
    time.sleep(1)
```

### 3. Webhook Integration
```python
import requests

def send_webhook_notification(event_type, data):
    """Webhook ile bildirim gönder"""
    webhook_url = "https://your-webhook-url.com/notify"
    
    payload = {
        "event": event_type,
        "timestamp": datetime.now().isoformat(),
        "data": data
    }
    
    try:
        response = requests.post(webhook_url, json=payload)
        if response.status_code == 200:
            print("Webhook bildirimi gönderildi")
        else:
            print(f"Webhook hatası: {response.status_code}")
    except Exception as e:
        print(f"Webhook gönderim hatası: {e}")

# Crawl tamamlandığında webhook gönder
def on_crawl_completed(job_id, result):
    send_webhook_notification("crawl_completed", {
        "job_id": job_id,
        "result": result
    })
```

## 📚 Ek Kaynaklar

### 1. FastAPI Dokümantasyonu
- **URL**: https://fastapi.tiangolo.com/
- **Özellikler**: Detaylı FastAPI rehberi

### 2. HTTP Status Codes
- **URL**: https://httpstatuses.com/
- **Özellikler**: HTTP status kodları açıklamaları

### 3. REST API Best Practices
- **URL**: https://restfulapi.net/
- **Özellikler**: REST API tasarım prensipleri

### 4. Postman Collection
- **Dosya**: `postman_collection.json`
- **Kullanım**: Postman'e import edin

## 🤝 Destek

### 1. Hata Raporlama
- Log dosyalarını kontrol edin
- API response'larını inceleyin
- Test client ile test edin

### 2. Geliştirme Önerileri
- Feature request için issue açın
- Pull request gönderin
- Dokümantasyon iyileştirmeleri

### 3. İletişim
- **Repository**: GitHub issues
- **Dokümantasyon**: Bu dosya
- **Test**: `api_client.py`

---

**Yazar**: AI Assistant  
**Versiyon**: 1.0.0  
**Son Güncelleme**: 2024  
**API Versiyonu**: v1
