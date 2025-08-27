#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mock RAG Server - Test için basit HTTP server

Bu script, RAG API endpoint'lerini test etmek için basit bir mock server oluşturur.
JSON verilerini alır ve basit yanıtlar döner.

Kullanım:
    python mock_rag_server.py              # Port 8080'de başlat
    python mock_rag_server.py --port 9000  # Farklı port'ta başlat

Yazar: AI Assistant
Tarih: 2024
"""

import json
import time
from datetime import datetime
from typing import Dict, Any, List
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
import uvicorn
import argparse

# Mock RAG server app
app = FastAPI(
    title="Mock RAG API Server",
    description="Test için mock RAG API server",
    version="1.0.0"
)

# İstatistikler
stats = {
    "total_requests": 0,
    "total_records_received": 0,
    "last_request_time": None,
    "start_time": datetime.now().isoformat()
}

@app.get("/")
async def root():
    """Ana sayfa"""
    return {
        "message": "Mock RAG API Server",
        "version": "1.0.0",
        "endpoints": {
            "ingest": "/ingestJson",
            "stats": "/stats",
            "health": "/health"
        }
    }

@app.post("/ingestJson")
async def ingest_json(request: Request):
    """
    JSON veri alma endpoint'i - RAG sistemlerinde yaygın kullanılan isim
    """
    global stats
    
    try:
        # İsteği parse et
        data = await request.json()
        
        # İstatistikleri güncelle
        stats["total_requests"] += 1
        stats["last_request_time"] = datetime.now().isoformat()
        
        if isinstance(data, list):
            stats["total_records_received"] += len(data)
            record_count = len(data)
        elif isinstance(data, dict):
            stats["total_records_received"] += 1
            record_count = 1
        else:
            record_count = 0
        
        # Basit veri analizi
        sample_record = None
        if isinstance(data, list) and len(data) > 0:
            sample_record = data[0]
        elif isinstance(data, dict):
            sample_record = data
        
        # Yanıt oluştur
        response = {
            "status": "success",
            "message": "Veri başarıyla alındı ve işlendi",
            "timestamp": datetime.now().isoformat(),
            "data_info": {
                "record_count": record_count,
                "data_type": type(data).__name__,
                "has_sample": sample_record is not None
            },
            "processing": {
                "vectorization": "completed",
                "indexing": "completed", 
                "storage": "completed"
            }
        }
        
        # Sample record varsa kısmi bilgi ekle
        if sample_record:
            response["sample_record_info"] = {
                "keys": list(sample_record.keys()) if isinstance(sample_record, dict) else [],
                "has_content": "content" in sample_record if isinstance(sample_record, dict) else False,
                "has_title": "title" in sample_record if isinstance(sample_record, dict) else False
            }
        
        print(f"📥 Veri alındı: {record_count} kayıt")
        print(f"📊 Toplam işlenen: {stats['total_records_received']} kayıt")
        
        return response
        
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Geçersiz JSON formatı")
    except Exception as e:
        print(f"❌ Hata: {e}")
        raise HTTPException(status_code=500, detail=f"Sunucu hatası: {str(e)}")

@app.get("/stats")
async def get_stats():
    """İstatistikleri getir"""
    return {
        "message": "Mock RAG Server İstatistikleri",
        "stats": stats,
        "uptime_info": {
            "start_time": stats["start_time"],
            "current_time": datetime.now().isoformat()
        }
    }

@app.get("/health")
async def health_check():
    """Sağlık kontrolü"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Mock RAG API Server",
        "version": "1.0.0"
    }

@app.post("/webhook")
async def webhook_endpoint(request: Request):
    """Webhook test endpoint'i"""
    data = await request.json()
    print(f"🔗 Webhook alındı: {json.dumps(data, indent=2, ensure_ascii=False)[:200]}...")
    
    return {
        "status": "webhook_received",
        "timestamp": datetime.now().isoformat(),
        "data_preview": str(data)[:100] + "..." if len(str(data)) > 100 else str(data)
    }

def main():
    """Ana fonksiyon"""
    parser = argparse.ArgumentParser(description="Mock RAG API Server")
    parser.add_argument(
        "--port", 
        type=int, 
        default=8080, 
        help="Server portu (varsayılan: 8080)"
    )
    parser.add_argument(
        "--host", 
        default="0.0.0.0", 
        help="Server host (varsayılan: 0.0.0.0)"
    )
    
    args = parser.parse_args()
    
    print(f"🚀 Mock RAG API Server başlatılıyor...")
    print(f"📡 URL: http://{args.host}:{args.port}")
    print(f"📖 Docs: http://{args.host}:{args.port}/docs")
    print(f"📥 Ingest endpoint: http://{args.host}:{args.port}/ingestJson")
    print(f"📊 Stats: http://{args.host}:{args.port}/stats")
    print("-" * 50)
    
    # Server'ı başlat
    uvicorn.run(
        app, 
        host=args.host, 
        port=args.port, 
        log_level="info"
    )

if __name__ == "__main__":
    main()
