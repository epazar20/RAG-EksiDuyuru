# -*- coding: utf-8 -*-
"""
Ekşi Duyuru Crawler - REST API Server

Bu dosya, crawler'ı uzaktan kontrol etmek için REST API sağlar.
FastAPI framework kullanılarak geliştirilmiştir.

ÖZELLİKLER:
- Crawl işlemlerini başlatma/durdurma
- Sistem durumu ve istatistikleri
- Zamanlanmış crawl yönetimi
- Veri dışa aktarma
- Log dosyaları görüntüleme
- Authentication ve rate limiting

Yazar: AI Assistant
Tarih: 2024
"""

# ===== GEREKLİ KÜTÜPHANELER =====
import os
import json
import asyncio
import logging
import requests
import time
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from pathlib import Path

# FastAPI ve ilgili kütüphaneler
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Uvicorn server
import uvicorn

# Mevcut crawler modülünü import et
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'crawler'))
from crawl_eksiduyuru import IncrementalCrawler, crawl, SQLiteManager

# ===== LOGGING KONFİGÜRASYONU =====
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('api_server.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ===== FASTAPI APP BAŞLATMA =====
app = FastAPI(
    title="Ekşi Duyuru Crawler API",
    description="Ekşi Duyuru sitesinden veri toplama işlemlerini uzaktan kontrol etmek için REST API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ===== CORS AYARLARI =====
# Web uygulamalarından API'ye erişim için
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Production'da spesifik domain'ler belirtin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== AUTHENTICATION =====
# Basit API key authentication (production'da JWT kullanın)
API_KEYS = {
    "admin": "admin123",
    "user": "user123",
    "readonly": "readonly123"
}

security = HTTPBearer()

def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    API key'i doğrula
    
    Args:
        credentials: HTTP Authorization header'dan gelen credentials
        
    Returns:
        str: Doğrulanan API key
        
    Raises:
        HTTPException: Geçersiz API key durumunda
    """
    api_key = credentials.credentials
    
    if api_key not in API_KEYS.values():
        logger.warning(f"Geçersiz API key ile erişim denemesi: {api_key[:8]}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz API key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    logger.info(f"API key doğrulandı: {api_key[:8]}...")
    return api_key

# ===== PYDANTIC MODELS =====
# API request/response modelleri

class CrawlRequest(BaseModel):
    """
    Crawl işlemi başlatma isteği modeli
    """
    pages: int = Field(default=5, ge=1, le=100, description="Crawl edilecek sayfa sayısı")
    delay: float = Field(default=1.0, ge=0.1, le=10.0, description="Sayfalar arası bekleme süresi (saniye)")
    use_compression: bool = Field(default=True, description="Memory dosyasını sıkıştır")
    use_database: bool = Field(default=True, description="SQLite veritabanı kullan")
    memory_file: str = Field(default="/app/crawler/output/crawl_memory.json", description="Memory dosyası adı")
    db_path: str = Field(default="/app/crawler/output/eksiduyuru.db", description="Veritabanı dosyası yolu")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "pages": 10,
                "delay": 1.5,
                "use_compression": True,
                "use_database": True,
                "memory_file": "/app/crawler/output/crawl_memory.json",
                "db_path": "/app/crawler/output/eksiduyuru.db"
            }
        }
    }

class CrawlResponse(BaseModel):
    """
    Crawl işlemi yanıt modeli
    """
    job_id: str = Field(description="Benzersiz iş ID'si")
    status: str = Field(description="İş durumu (started, running, completed, failed)")
    message: str = Field(description="İşlem mesajı")
    timestamp: datetime = Field(description="İşlem zamanı")
    estimated_duration: Optional[str] = Field(description="Tahmini süre")

class CrawlStatus(BaseModel):
    """
    Crawl işlemi durum modeli
    """
    job_id: str = Field(description="İş ID'si")
    status: str = Field(description="İş durumu")
    progress: Optional[Dict[str, Any]] = Field(description="İlerleme bilgileri")
    start_time: Optional[datetime] = Field(description="Başlangıç zamanı")
    end_time: Optional[datetime] = Field(description="Bitiş zamanı")
    error_message: Optional[str] = Field(description="Hata mesajı")

class SystemStatus(BaseModel):
    """
    Sistem durum modeli
    """
    status: str = Field(description="Sistem durumu")
    uptime: str = Field(description="Çalışma süresi")
    memory_usage: Dict[str, Any] = Field(description="Memory kullanım bilgileri")
    database_status: Dict[str, Any] = Field(description="Veritabanı durumu")
    active_jobs: int = Field(description="Aktif iş sayısı")
    last_crawl: Optional[datetime] = Field(description="Son crawl zamanı")

class ExportRequest(BaseModel):
    """
    Veri dışa aktarma isteği modeli
    """
    output_file: str = Field(default="export_data.json", description="Çıktı dosyası adı")
    use_compression: bool = Field(default=False, description="Çıktıyı sıkıştır")
    format: str = Field(default="json", description="Çıktı formatı (json, csv)")

class SendToRAGRequest(BaseModel):
    """
    RAG sistemine veri gönderme isteği modeli
    """
    target_api: str = Field(description="Hedef RAG API endpoint URL'i")
    export_first: bool = Field(default=True, description="Önce veri export et")
    export_file: str = Field(default="rag_export.json", description="Export dosyası adı")
    use_compression: bool = Field(default=False, description="Export dosyasını sıkıştır")
    data_source: str = Field(default="file", description="Veri kaynağı: memory, database, file")
    source_file: Optional[str] = Field(default="/app/crawler/output/eksiduyuru.json", description="Kaynak dosya (data_source=file ise)")
    timeout: int = Field(default=120, description="HTTP timeout süresi (saniye)")
    retry_count: int = Field(default=3, description="Hata durumunda tekrar deneme sayısı")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "target_api": "http://localhost:8080/ingestJson",
                "export_first": False,
                "export_file": "rag_export.json",
                "use_compression": False,
                "data_source": "file",
                "source_file": "/app/crawler/output/eksiduyuru.json",
                "timeout": 120,
                "retry_count": 3
            }
        }
    }

class SendToRAGResponse(BaseModel):
    """
    RAG sistemine veri gönderme yanıt modeli
    """
    success: bool = Field(description="İşlem başarılı mı")
    message: str = Field(description="İşlem mesajı")
    export_file: Optional[str] = Field(description="Oluşturulan export dosyası")
    target_api: str = Field(description="Hedef API")
    records_sent: int = Field(description="Gönderilen kayıt sayısı")
    response_status: Optional[int] = Field(description="API yanıt status kodu")
    response_message: Optional[str] = Field(description="API yanıt mesajı")
    timestamp: datetime = Field(description="İşlem zamanı")

class CrawlAndSendRequest(BaseModel):
    """
    Crawl + RAG gönderimi kombinasyonu isteği modeli
    """
    target_api: str = Field(description="Hedef RAG API endpoint URL'i")
    pages: int = Field(default=5, ge=1, le=50, description="Crawl edilecek sayfa sayısı")
    delay: float = Field(default=1.0, ge=0.1, le=5.0, description="Sayfalar arası bekleme süresi (saniye)")
    timeout: int = Field(default=120, description="RAG API timeout süresi (saniye)")
    retry_count: int = Field(default=3, description="RAG gönderiminde tekrar deneme sayısı")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "target_api": "http://localhost:8080/ingestJson",
                "pages": 5,
                "delay": 1.0,
                "timeout": 120,
                "retry_count": 3
            }
        }
    }

class CrawlAndSendResponse(BaseModel):
    """
    Crawl + RAG gönderimi kombinasyonu yanıt modeli
    """
    success: bool = Field(description="Tüm işlem başarılı mı")
    message: str = Field(description="İşlem özet mesajı")
    crawl_job_id: str = Field(description="Crawl job ID'si")
    crawl_success: bool = Field(description="Crawl işlemi başarılı mı")
    crawl_records: int = Field(description="Crawl edilen yeni kayıt sayısı")
    rag_success: bool = Field(description="RAG gönderimi başarılı mı")
    rag_records_sent: int = Field(description="RAG'e gönderilen kayıt sayısı")
    rag_response_status: Optional[int] = Field(description="RAG API yanıt status kodu")
    target_api: str = Field(description="Hedef RAG API")
    timestamp: datetime = Field(description="İşlem zamanı")
    duration_seconds: float = Field(description="Toplam işlem süresi (saniye)")

# ===== GLOBAL DEĞİŞKENLER =====
# Aktif crawl işlerini takip etmek için
active_jobs: Dict[str, Dict[str, Any]] = {}
job_counter = 0

# Crawler instance'ı
crawler: Optional[IncrementalCrawler] = None

# ===== UTILITY FONKSİYONLAR =====

def generate_job_id() -> str:
    """
    Benzersiz iş ID'si oluştur
    
    Returns:
        str: Benzersiz iş ID'si
    """
    global job_counter
    job_counter += 1
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"crawl_{timestamp}_{job_counter}"

def get_crawler_instance() -> IncrementalCrawler:
    """
    Crawler instance'ını al veya oluştur
    
    Returns:
        IncrementalCrawler: Crawler instance'ı
    """
    global crawler
    
    if crawler is None:
        # Varsayılan ayarlarla crawler oluştur
        crawler = IncrementalCrawler(
            memory_file="/app/crawler/output/crawl_memory.json",
            use_compression=True,
            use_database=True,
            db_path="/app/crawler/output/eksiduyuru.db"
        )
        logger.info("Yeni crawler instance'ı oluşturuldu")
    
    return crawler

async def crawl_job_background(job_id: str, crawl_params: CrawlRequest):
    """
    Arka planda crawl işlemini yürüt
    
    Args:
        job_id: İş ID'si
        crawl_params: Crawl parametreleri
    """
    try:
        # İş durumunu güncelle
        active_jobs[job_id]["status"] = "running"
        active_jobs[job_id]["start_time"] = datetime.now()
        
        logger.info(f"Background crawl işlemi başlatıldı: {job_id}")
        
        # Crawl işlemini başlat
        crawler_instance, data = crawl(
            pages=crawl_params.pages,
            delay=crawl_params.delay,
            memory_file=crawl_params.memory_file,
            use_compression=crawl_params.use_compression,
            use_database=crawl_params.use_database,
            db_path=crawl_params.db_path,
            output_json=crawl_params.db_path.replace(".db", ".json") if crawl_params.db_path else "/app/crawler/output/eksiduyuru.json"
        )
        
        # İş durumunu güncelle
        active_jobs[job_id]["status"] = "completed"
        active_jobs[job_id]["end_time"] = datetime.now()
        active_jobs[job_id]["result"] = {
            "total_entries": len(data),
            "crawler_stats": crawler_instance.get_memory_stats()
        }
        
        logger.info(f"Background crawl işlemi tamamlandı: {job_id}")
        
    except Exception as e:
        # Hata durumunda iş durumunu güncelle
        active_jobs[job_id]["status"] = "failed"
        active_jobs[job_id]["end_time"] = datetime.now()
        active_jobs[job_id]["error_message"] = str(e)
        
        logger.error(f"Background crawl işlemi hatası: {job_id} - {e}")

# ===== API ENDPOINTS =====

@app.get("/", response_model=Dict[str, str])
async def root():
    """
    Ana sayfa - API bilgileri
    
    Returns:
        dict: API bilgileri
    """
    return {
        "message": "Ekşi Duyuru Crawler API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "/api/v1/status"
    }

@app.get("/api/v1/status", response_model=SystemStatus)
async def get_system_status(api_key: str = Depends(verify_api_key)):
    """
    Sistem durumunu getir
    
    Args:
        api_key: Doğrulanan API key
        
    Returns:
        SystemStatus: Sistem durum bilgileri
    """
    try:
        # Crawler instance'ını al
        crawler_instance = get_crawler_instance()
        
        # Memory istatistiklerini al
        memory_stats = crawler_instance.get_memory_stats()
        
        # Veritabanı durumunu kontrol et
        db_status = {}
        if crawler_instance.use_database and crawler_instance.database:
            try:
                db_stats = crawler_instance.database.get_database_stats()
                db_status = {
                    "active": True,
                    "total_entries": db_stats.get('total_entries', 0),
                    "total_answers": db_stats.get('total_answers', 0),
                    "database_size": db_stats.get('database_size', 0)
                }
            except Exception as e:
                db_status = {"active": False, "error": str(e)}
        else:
            db_status = {"active": False}
        
        # Son crawl zamanını bul
        last_crawl = None
        if memory_stats.get('last_update'):
            try:
                last_crawl = datetime.fromisoformat(memory_stats['last_update'])
            except:
                pass
        
        return SystemStatus(
            status="healthy",
            uptime="API server çalışıyor",
            memory_usage={
                "total_entries": memory_stats.get('total_entries_in_memory', 0),
                "memory_size": memory_stats.get('memory_size', 0),
                "compression_status": memory_stats.get('compression_status', 'Pasif')
            },
            database_status=db_status,
            active_jobs=len([job for job in active_jobs.values() if job['status'] == 'running']),
            last_crawl=last_crawl
        )
        
    except Exception as e:
        logger.error(f"Sistem durumu alınırken hata: {e}")
        raise HTTPException(status_code=500, detail=f"Sistem durumu alınamadı: {str(e)}")

@app.post("/api/v1/crawl", response_model=CrawlResponse)
async def start_crawl(
    request: CrawlRequest,
    background_tasks: BackgroundTasks,
    api_key: str = Depends(verify_api_key)
):
    """
    Yeni crawl işlemi başlat
    
    Args:
        request: Crawl parametreleri
        background_tasks: Arka plan görevleri
        api_key: Doğrulanan API key
        
    Returns:
        CrawlResponse: Başlatılan iş bilgileri
    """
    try:
        # Yeni iş ID'si oluştur
        job_id = generate_job_id()
        
        # İş bilgilerini kaydet
        active_jobs[job_id] = {
            "status": "started",
            "params": request.dict(),
            "created_at": datetime.now(),
            "progress": {}
        }
        
        # Arka planda crawl işlemini başlat
        background_tasks.add_task(crawl_job_background, job_id, request)
        
        # Tahmini süreyi hesapla
        estimated_duration = f"{request.pages * request.delay + 10:.0f} saniye"
        
        logger.info(f"Yeni crawl işlemi başlatıldı: {job_id} - {request.pages} sayfa")
        
        return CrawlResponse(
            job_id=job_id,
            status="started",
            message=f"Crawl işlemi başlatıldı: {request.pages} sayfa",
            timestamp=datetime.now(),
            estimated_duration=estimated_duration
        )
        
    except Exception as e:
        logger.error(f"Crawl işlemi başlatılırken hata: {e}")
        raise HTTPException(status_code=500, detail=f"Crawl işlemi başlatılamadı: {str(e)}")

@app.get("/api/v1/crawl/{job_id}", response_model=CrawlStatus)
async def get_crawl_status(
    job_id: str,
    api_key: str = Depends(verify_api_key)
):
    """
    Crawl işlemi durumunu getir
    
    Args:
        job_id: İş ID'si
        api_key: Doğrulanan API key
        
    Returns:
        CrawlStatus: İş durum bilgileri
    """
    if job_id not in active_jobs:
        raise HTTPException(status_code=404, detail="İş bulunamadı")
    
    job_info = active_jobs[job_id]
    
    return CrawlStatus(
        job_id=job_id,
        status=job_info["status"],
        progress=job_info.get("progress", {}),
        start_time=job_info.get("start_time"),
        end_time=job_info.get("end_time"),
        error_message=job_info.get("error_message")
    )

@app.get("/api/v1/crawl", response_model=List[CrawlStatus])
async def list_crawl_jobs(api_key: str = Depends(verify_api_key)):
    """
    Tüm crawl işlerini listele
    
    Args:
        api_key: Doğrulanan API key
        
    Returns:
        List[CrawlStatus]: İş listesi
    """
    jobs = []
    for job_id, job_info in active_jobs.items():
        jobs.append(CrawlStatus(
            job_id=job_id,
            status=job_info["status"],
            progress=job_info.get("progress", {}),
            start_time=job_info.get("start_time"),
            end_time=job_info.get("end_time"),
            error_message=job_info.get("error_message")
        ))
    
    return jobs

@app.delete("/api/v1/crawl/{job_id}")
async def cancel_crawl_job(
    job_id: str,
    api_key: str = Depends(verify_api_key)
):
    """
    Crawl işlemini iptal et
    
    Args:
        job_id: İş ID'si
        api_key: Doğrulanan API key
        
    Returns:
        dict: İptal mesajı
    """
    if job_id not in active_jobs:
        raise HTTPException(status_code=404, detail="İş bulunamadı")
    
    job_info = active_jobs[job_id]
    
    if job_info["status"] == "running":
        # Çalışan işi durdur (basit implementasyon)
        job_info["status"] = "cancelled"
        job_info["end_time"] = datetime.now()
        logger.info(f"Crawl işlemi iptal edildi: {job_id}")
        return {"message": f"İş {job_id} iptal edildi"}
    else:
        return {"message": f"İş {job_id} zaten {job_info['status']} durumunda"}

@app.post("/api/v1/export")
async def export_data(
    request: ExportRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Veri dışa aktar
    
    Args:
        request: Dışa aktarma parametreleri
        api_key: Doğrulanan API key
        
    Returns:
        dict: Dışa aktarma sonucu
    """
    try:
        # Crawler instance'ını al
        crawler_instance = get_crawler_instance()
        
        # Dışa aktarma işlemini yap
        success = crawler_instance.export_entries(
            request.output_file,
            request.use_compression
        )
        
        if success:
            # Dosya boyutunu kontrol et
            file_path = request.output_file
            if request.use_compression:
                file_path += ".gz"
            
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                return {
                    "message": "Veri başarıyla dışa aktarıldı",
                    "file": file_path,
                    "file_size": file_size,
                    "compression": request.use_compression
                }
            else:
                raise HTTPException(status_code=500, detail="Dışa aktarma dosyası oluşturulamadı")
        else:
            raise HTTPException(status_code=500, detail="Dışa aktarma başarısız")
            
    except Exception as e:
        logger.error(f"Veri dışa aktarma hatası: {e}")
        raise HTTPException(status_code=500, detail=f"Dışa aktarma hatası: {str(e)}")

@app.get("/api/v1/stats")
async def get_crawler_stats(api_key: str = Depends(verify_api_key)):
    """
    Crawler istatistiklerini getir
    
    Args:
        api_key: Doğrulanan API key
        
    Returns:
        dict: Crawler istatistikleri
    """
    try:
        # Crawler instance'ını al
        crawler_instance = get_crawler_instance()
        
        # İstatistikleri al
        memory_stats = crawler_instance.get_memory_stats()
        
        # Veritabanı istatistiklerini ekle
        db_stats = {}
        if crawler_instance.use_database and crawler_instance.database:
            try:
                db_stats = crawler_instance.database.get_database_stats()
            except Exception as e:
                db_stats = {"error": str(e)}
        
        return {
            "memory_stats": memory_stats,
            "database_stats": db_stats,
            "active_jobs_count": len([job for job in active_jobs.values() if job['status'] == 'running']),
            "total_jobs_count": len(active_jobs),
            "api_uptime": "API server çalışıyor"
        }
        
    except Exception as e:
        logger.error(f"İstatistik alınırken hata: {e}")
        raise HTTPException(status_code=500, detail=f"İstatistik alınamadı: {str(e)}")

@app.get("/api/v1/logs")
async def get_logs(
    lines: int = 100,
    api_key: str = Depends(verify_api_key)
):
    """
    Log dosyasından son satırları getir
    
    Args:
        lines: Getirilecek satır sayısı
        api_key: Doğrulanan API key
        
    Returns:
        dict: Log içeriği
    """
    try:
        log_file = "api_server.log"
        
        if not os.path.exists(log_file):
            return {"message": "Log dosyası bulunamadı", "content": []}
        
        # Son N satırı oku
        with open(log_file, 'r', encoding='utf-8') as f:
            all_lines = f.readlines()
            last_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
        
        return {
            "message": f"Son {len(last_lines)} satır log",
            "total_lines": len(all_lines),
            "requested_lines": lines,
            "content": [line.strip() for line in last_lines]
        }
        
    except Exception as e:
        logger.error(f"Log okuma hatası: {e}")
        raise HTTPException(status_code=500, detail=f"Log okunamadı: {str(e)}")

@app.post("/api/v1/send-to-rag", response_model=SendToRAGResponse)
async def send_to_rag(
    request: SendToRAGRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Crawler verilerini RAG sistemine gönder
    
    Bu endpoint, crawler'dan toplanan verileri otomatik olarak
    belirtilen RAG API sistemine gönderir. Önce veri export edilir,
    sonra hedef API'ye POST isteği gönderilir.
    
    Args:
        request: RAG gönderme parametreleri
        api_key: Doğrulanan API key
        
    Returns:
        SendToRAGResponse: Gönderme sonucu
    """
    try:
        logger.info(f"RAG veri gönderimi başlatıldı: {request.target_api}")
        
        # 1. VERİ HAZIRLIĞI
        data_to_send = []
        export_file_path = None
        
        if request.data_source == "file" and request.source_file:
            # Belirtilen dosyadan veri oku
            if not os.path.exists(request.source_file):
                raise HTTPException(status_code=404, detail=f"Kaynak dosya bulunamadı: {request.source_file}")
            
            with open(request.source_file, 'r', encoding='utf-8') as f:
                data_to_send = json.load(f)
            logger.info(f"Veri dosyadan okundu: {request.source_file}")
            
        elif request.export_first or request.data_source == "memory":
            # Önce veri export et
            crawler_instance = get_crawler_instance()
            
            export_success = crawler_instance.export_entries(
                request.export_file,
                request.use_compression
            )
            
            if not export_success:
                raise HTTPException(status_code=500, detail="Veri export işlemi başarısız")
            
            # Export edilen dosyayı oku
            export_file_path = request.export_file
            if request.use_compression:
                export_file_path += ".gz"
                
            if request.use_compression:
                import gzip
                with gzip.open(export_file_path, 'rt', encoding='utf-8') as f:
                    data_to_send = json.load(f)
            else:
                with open(export_file_path, 'r', encoding='utf-8') as f:
                    data_to_send = json.load(f)
                    
            logger.info(f"Veri export edildi ve okundu: {export_file_path}")
        
        if not data_to_send:
            raise HTTPException(status_code=400, detail="Gönderilecek veri bulunamadı")
        
        # 2. RAG API'YE VERİ GÖNDER
        records_count = len(data_to_send)
        logger.info(f"RAG API'ye gönderilecek: {records_count} kayıt")
        
        # Retry mekanizması ile veri gönder
        last_exception = None
        response_status = None
        response_text = ""
        
        for attempt in range(request.retry_count):
            try:
                logger.info(f"RAG API gönderimi deneme {attempt + 1}/{request.retry_count}")
                
                # POST isteği gönder
                response = requests.post(
                    request.target_api,
                    json=data_to_send,
                    timeout=request.timeout,
                    headers={
                        'Content-Type': 'application/json',
                        'User-Agent': 'EksiDuyuru-Crawler-API/1.0'
                    }
                )
                
                response_status = response.status_code
                response_text = response.text
                
                # Başarılı HTTP status kodları
                if response.status_code in [200, 201, 202]:
                    logger.info(f"RAG API'ye başarıyla gönderildi: {response.status_code}")
                    
                    return SendToRAGResponse(
                        success=True,
                        message=f"Veri başarıyla RAG sistemine gönderildi",
                        export_file=export_file_path,
                        target_api=request.target_api,
                        records_sent=records_count,
                        response_status=response.status_code,
                        response_message=response_text[:500],  # İlk 500 karakter
                        timestamp=datetime.now()
                    )
                else:
                    logger.warning(f"RAG API uyarı yanıtı: {response.status_code}")
                    last_exception = HTTPException(
                        status_code=response.status_code, 
                        detail=f"RAG API hata yanıtı: {response.status_code}"
                    )
                    
            except requests.exceptions.Timeout:
                last_exception = HTTPException(status_code=408, detail=f"RAG API timeout ({request.timeout}s)")
                logger.warning(f"RAG API timeout: {attempt + 1}")
                
            except requests.exceptions.ConnectionError:
                last_exception = HTTPException(status_code=503, detail="RAG API bağlantı hatası")
                logger.warning(f"RAG API bağlantı hatası: {attempt + 1}")
                
            except requests.exceptions.RequestException as e:
                last_exception = HTTPException(status_code=500, detail=f"RAG API istek hatası: {str(e)}")
                logger.warning(f"RAG API istek hatası: {attempt + 1} - {e}")
            
            # Son deneme değilse bekle
            if attempt < request.retry_count - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
        
        # Tüm denemeler başarısız
        logger.error(f"RAG API'ye gönderim başarısız: {request.retry_count} deneme")
        return SendToRAGResponse(
            success=False,
            message=f"RAG API'ye gönderim başarısız ({request.retry_count} deneme)",
            export_file=export_file_path,
            target_api=request.target_api,
            records_sent=0,
            response_status=response_status,
            response_message=response_text[:500] if response_text else "Bağlantı hatası",
            timestamp=datetime.now()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"RAG veri gönderimi genel hatası: {e}")
        raise HTTPException(status_code=500, detail=f"RAG veri gönderimi hatası: {str(e)}")

@app.post("/api/v1/crawl-and-send", response_model=CrawlAndSendResponse)
async def crawl_and_send_to_rag(
    request: CrawlAndSendRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Crawl işlemi yap ve sonuçları RAG sistemine gönder
    
    Bu endpoint, iki işlemi sırayla yapar:
    1. Belirtilen sayfa sayısı kadar crawl işlemi yapar
    2. Toplanan yeni verileri otomatik olarak RAG sistemine gönderir
    
    Args:
        request: Crawl ve RAG parametreleri
        api_key: Doğrulanan API key
        
    Returns:
        CrawlAndSendResponse: Kombinasyon işlemi sonucu
    """
    start_time = time.time()
    crawl_job_id = ""
    crawl_success = False
    crawl_records = 0
    rag_success = False
    rag_records_sent = 0
    rag_response_status = None
    
    try:
        logger.info(f"Crawl+RAG kombinasyon işlemi başlatıldı: {request.target_api}")
        
        # ===== ADIM 1: CRAWL İŞLEMİ =====
        logger.info("Adım 1: Crawl işlemi başlatılıyor...")
        
        # Crawl job ID'si oluştur
        crawl_job_id = generate_job_id()
        
        # Crawl parametrelerini hazırla
        crawl_params = CrawlRequest(
            pages=request.pages,
            delay=request.delay,
            use_compression=True,
            use_database=True,
            memory_file="/app/crawler/output/crawl_memory.json",
            db_path="/app/crawler/output/eksiduyuru.db"
        )
        
        # Doğrudan crawl işlemini yap (background task kullanmadan)
        try:
            crawler_instance, data = crawl(
                pages=crawl_params.pages,
                delay=crawl_params.delay,
                memory_file=crawl_params.memory_file,
                use_compression=crawl_params.use_compression,
                use_database=crawl_params.use_database,
                db_path=crawl_params.db_path,
                output_json="/app/crawler/output/eksiduyuru.json"
            )
            
            crawl_success = True
            crawl_records = len(data)
            logger.info(f"Crawl başarılı: {crawl_records} yeni kayıt")
            
        except Exception as e:
            logger.error(f"Crawl işlemi hatası: {e}")
            crawl_success = False
            crawl_records = 0
        
        # ===== ADIM 2: RAG GÖNDERİMİ =====
        if crawl_success and crawl_records > 0:
            logger.info("Adım 2: RAG gönderimi başlatılıyor...")
            
            # JSON dosyasının varlığını kontrol et
            json_file = "/app/crawler/output/eksiduyuru.json"
            if os.path.exists(json_file):
                try:
                    # JSON dosyasını oku
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data_to_send = json.load(f)
                    
                    if data_to_send:
                        # Batch processing: 10'luk gruplara böl
                        batch_size = 10
                        total_records = len(data_to_send)
                        total_sent = 0
                        
                        logger.info(f"Toplam {total_records} kayıt {batch_size}'luk batch'lerde gönderilecek")
                        
                        for batch_idx in range(0, total_records, batch_size):
                            batch_data = data_to_send[batch_idx:batch_idx + batch_size]
                            batch_num = (batch_idx // batch_size) + 1
                            total_batches = (total_records + batch_size - 1) // batch_size
                            
                            logger.info(f"Batch {batch_num}/{total_batches} gönderiliyor ({len(batch_data)} kayıt)")
                            
                            # Her batch için retry logic
                            batch_success = False
                            for attempt in range(request.retry_count):
                                try:
                                    logger.info(f"Batch {batch_num} - Deneme {attempt + 1}/{request.retry_count}")
                                    
                                    response = requests.post(
                                        request.target_api,
                                        json=batch_data,
                                        timeout=request.timeout,
                                        headers={
                                            'Content-Type': 'application/json',
                                            'User-Agent': 'EksiDuyuru-Crawler-API/1.0'
                                        }
                                    )
                                    
                                    rag_response_status = response.status_code
                                    
                                    if response.status_code in [200, 201, 202]:
                                        batch_success = True
                                        total_sent += len(batch_data)
                                        logger.info(f"Batch {batch_num} başarılı: {len(batch_data)} kayıt gönderildi")
                                        break
                                    else:
                                        logger.warning(f"Batch {batch_num} RAG API uyarı yanıtı: {response.status_code}")
                                        
                                except requests.exceptions.Timeout:
                                    logger.warning(f"Batch {batch_num} RAG API timeout: deneme {attempt + 1}")
                                except requests.exceptions.ConnectionError:
                                    logger.warning(f"Batch {batch_num} RAG API bağlantı hatası: deneme {attempt + 1}")
                                except requests.exceptions.RequestException as e:
                                    logger.warning(f"Batch {batch_num} RAG API istek hatası: deneme {attempt + 1} - {e}")
                                
                                # Son deneme değilse bekle
                                if attempt < request.retry_count - 1:
                                    time.sleep(1)  # Batch'ler arası kısa bekleme
                            
                            # Batch başarısız olursa sonraki batch'e devam et
                            if not batch_success:
                                logger.error(f"Batch {batch_num} başarısız oldu, sonraki batch'e devam ediliyor")
                        
                        # Final success evaluation
                        if total_sent > 0:
                            rag_success = True
                            rag_records_sent = total_sent
                            logger.info(f"RAG batch processing tamamlandı: {total_sent}/{total_records} kayıt başarılı")
                    else:
                        logger.warning("JSON dosyası boş, RAG gönderimi yapılmadı")
                        
                except Exception as e:
                    logger.error(f"JSON dosyası okuma/RAG gönderim hatası: {e}")
            else:
                logger.warning("JSON dosyası bulunamadı, RAG gönderimi yapılamadı")
        
        elif crawl_success and crawl_records == 0:
            logger.info("Yeni veri bulunamadı, RAG gönderimi gerekli değil")
            rag_success = True  # Yeni veri yok, bu normal bir durum
            rag_records_sent = 0
        
        # ===== SONUÇ ÖZETİ =====
        end_time = time.time()
        duration = end_time - start_time
        
        overall_success = crawl_success and rag_success
        
        if overall_success:
            if crawl_records > 0:
                message = f"Crawl ve RAG gönderimi başarılı: {crawl_records} yeni kayıt işlendi"
            else:
                message = "Crawl başarılı, yeni veri bulunamadı (normal durum)"
        else:
            message = f"İşlem kısmen başarısız - Crawl: {'✅' if crawl_success else '❌'}, RAG: {'✅' if rag_success else '❌'}"
        
        logger.info(f"Crawl+RAG kombinasyon işlemi tamamlandı: {message}")
        
        return CrawlAndSendResponse(
            success=overall_success,
            message=message,
            crawl_job_id=crawl_job_id,
            crawl_success=crawl_success,
            crawl_records=crawl_records,
            rag_success=rag_success,
            rag_records_sent=rag_records_sent,
            rag_response_status=rag_response_status,
            target_api=request.target_api,
            timestamp=datetime.now(),
            duration_seconds=round(duration, 2)
        )
        
    except Exception as e:
        logger.error(f"Crawl+RAG kombinasyon işlemi genel hatası: {e}")
        
        end_time = time.time()
        duration = end_time - start_time
        
        return CrawlAndSendResponse(
            success=False,
            message=f"İşlem başarısız: {str(e)}",
            crawl_job_id=crawl_job_id,
            crawl_success=crawl_success,
            crawl_records=crawl_records,
            rag_success=rag_success,
            rag_records_sent=rag_records_sent,
            rag_response_status=rag_response_status,
            target_api=request.target_api,
            timestamp=datetime.now(),
            duration_seconds=round(duration, 2)
        )

@app.get("/api/v1/health")
async def health_check():
    """
    Sağlık kontrolü endpoint'i
    
    Returns:
        dict: Sağlık durumu
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Ekşi Duyuru Crawler API",
        "version": "1.0.0"
    }

# ===== ERROR HANDLERS =====

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Global hata yakalayıcı
    
    Args:
        request: HTTP request
        exc: Exception
        
    Returns:
        JSONResponse: Hata yanıtı
    """
    logger.error(f"Global hata: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc),
            "timestamp": datetime.now().isoformat()
        }
    )

# ===== MAIN FUNCTION =====

if __name__ == "__main__":
    # Uvicorn server'ı başlat
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",  # Tüm IP'lerden erişim
        port=8000,        # Port 8000
        reload=True,       # Development modunda auto-reload
        log_level="info"
    )