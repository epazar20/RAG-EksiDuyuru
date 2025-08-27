#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG Entegrasyonu Örnekleri

Bu dosya, API server'ın yeni RAG endpoint'ini kullanarak
crawler verilerini dış RAG sistemlerine gönderme örnekleri içerir.

Yazar: AI Assistant
Tarih: 2024
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional

class RAGIntegrationClient:
    """
    RAG Entegrasyonu için API Client
    """
    
    def __init__(self, api_base_url: str = "http://localhost:8000", api_key: str = "admin123"):
        """
        RAG Integration Client'ı başlat
        
        Args:
            api_base_url: Crawler API base URL'i
            api_key: API authentication key
        """
        self.api_base_url = api_base_url.rstrip('/')
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        })
        
        print(f"🔗 RAG Integration Client başlatıldı: {self.api_base_url}")
        print(f"🔑 API Key: {api_key[:8]}...")
    
    def send_to_rag_simple(self, target_api: str) -> Dict[str, Any]:
        """
        Basit RAG gönderimi - memory'den direkt gönder
        
        Args:
            target_api: Hedef RAG API endpoint'i
            
        Returns:
            dict: Gönderme sonucu
        """
        try:
            payload = {
                "target_api": target_api,
                "export_first": True,
                "data_source": "memory"
            }
            
            response = self.session.post(f"{self.api_base_url}/api/v1/send-to-rag", json=payload)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"❌ RAG gönderimi hatası: {e}")
            return {}
    
    def send_to_rag_with_export(self, target_api: str, export_file: str, 
                               use_compression: bool = False) -> Dict[str, Any]:
        """
        Export ile RAG gönderimi
        
        Args:
            target_api: Hedef RAG API endpoint'i
            export_file: Export dosyası adı
            use_compression: Export'u sıkıştır
            
        Returns:
            dict: Gönderme sonucu
        """
        try:
            payload = {
                "target_api": target_api,
                "export_first": True,
                "export_file": export_file,
                "use_compression": use_compression,
                "data_source": "memory",
                "timeout": 120,
                "retry_count": 3
            }
            
            response = self.session.post(f"{self.api_base_url}/api/v1/send-to-rag", json=payload)
            response.raise_for_status()
            
            result = response.json()
            
            if result.get('success'):
                print(f"✅ RAG gönderimi başarılı!")
                print(f"   📤 Hedef: {target_api}")
                print(f"   📊 Gönderilen: {result.get('records_sent', 0)} kayıt")
                print(f"   📁 Export dosyası: {result.get('export_file', 'N/A')}")
                print(f"   🔢 HTTP Status: {result.get('response_status', 'N/A')}")
            else:
                print(f"❌ RAG gönderimi başarısız: {result.get('message', 'Bilinmeyen hata')}")
            
            return result
            
        except requests.exceptions.RequestException as e:
            print(f"❌ RAG gönderimi hatası: {e}")
            return {}
    
    def send_existing_file_to_rag(self, target_api: str, source_file: str) -> Dict[str, Any]:
        """
        Mevcut dosyayı RAG sistemine gönder
        
        Args:
            target_api: Hedef RAG API endpoint'i
            source_file: Kaynak JSON dosyası
            
        Returns:
            dict: Gönderme sonucu
        """
        try:
            payload = {
                "target_api": target_api,
                "export_first": False,
                "data_source": "file",
                "source_file": source_file,
                "timeout": 180,
                "retry_count": 2
            }
            
            response = self.session.post(f"{self.api_base_url}/api/v1/send-to-rag", json=payload)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Dosya gönderimi hatası: {e}")
            return {}
    
    def batch_rag_operations(self, rag_configs: list) -> list:
        """
        Toplu RAG işlemleri
        
        Args:
            rag_configs: RAG konfigürasyonları listesi
            
        Returns:
            list: Sonuçlar listesi
        """
        results = []
        
        for i, config in enumerate(rag_configs, 1):
            print(f"\n📦 İşlem {i}/{len(rag_configs)} başlatılıyor...")
            print(f"   🎯 Hedef: {config.get('target_api', 'N/A')}")
            
            try:
                response = self.session.post(f"{self.api_base_url}/api/v1/send-to-rag", json=config)
                response.raise_for_status()
                
                result = response.json()
                results.append(result)
                
                if result.get('success'):
                    print(f"   ✅ Başarılı: {result.get('records_sent', 0)} kayıt gönderildi")
                else:
                    print(f"   ❌ Başarısız: {result.get('message', 'Bilinmeyen hata')}")
                
                # İşlemler arası kısa bekleme
                if i < len(rag_configs):
                    time.sleep(1)
                    
            except requests.exceptions.RequestException as e:
                print(f"   ❌ Hata: {e}")
                results.append({"success": False, "error": str(e)})
        
        return results

# ===== ÖRNEK KULLANIM SENARYOLARI =====

def example_1_simple_rag_send():
    """
    Örnek 1: Basit RAG gönderimi
    """
    print("\n" + "="*50)
    print("📋 ÖRNEK 1: Basit RAG Gönderimi")
    print("="*50)
    
    client = RAGIntegrationClient()
    
    # Basit gönderim
    result = client.send_to_rag_simple("http://localhost:8080/ingestJson")
    
    if result.get('success'):
        print(f"✅ İşlem başarılı!")
        print(f"📊 Gönderilen kayıt: {result.get('records_sent', 0)}")
    else:
        print(f"❌ İşlem başarısız: {result.get('message', 'Bilinmeyen hata')}")

def example_2_advanced_rag_send():
    """
    Örnek 2: Gelişmiş RAG gönderimi
    """
    print("\n" + "="*50)
    print("📋 ÖRNEK 2: Gelişmiş RAG Gönderimi")
    print("="*50)
    
    client = RAGIntegrationClient()
    
    # Timestamp ile dosya adı
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    export_file = f"rag_export_{timestamp}.json"
    
    # Gelişmiş gönderim
    result = client.send_to_rag_with_export(
        target_api="http://localhost:8080/ingestJson",
        export_file=export_file,
        use_compression=False
    )
    
    return result

def example_3_file_based_send():
    """
    Örnek 3: Dosya tabanlı gönderim
    """
    print("\n" + "="*50)
    print("📋 ÖRNEK 3: Dosya Tabanlı Gönderim")
    print("="*50)
    
    client = RAGIntegrationClient()
    
    # Mevcut export dosyasını gönder
    result = client.send_existing_file_to_rag(
        target_api="http://localhost:8080/ingestJson",
        source_file="../crawler/output/eksiduyuru.json"
    )
    
    if result.get('success'):
        print(f"✅ Dosya gönderimi başarılı!")
        print(f"📊 Gönderilen kayıt: {result.get('records_sent', 0)}")
    else:
        print(f"❌ Dosya gönderimi başarısız: {result.get('message', 'Bilinmeyen hata')}")
    
    return result

def example_4_batch_operations():
    """
    Örnek 4: Toplu RAG işlemleri
    """
    print("\n" + "="*50)
    print("📋 ÖRNEK 4: Toplu RAG İşlemleri")
    print("="*50)
    
    client = RAGIntegrationClient()
    
    # Farklı konfigürasyonlarla toplu gönderim
    rag_configs = [
        {
            "target_api": "http://localhost:8080/ingestJson",
            "export_first": True,
            "export_file": "batch_export_1.json",
            "data_source": "memory"
        },
        {
            "target_api": "http://localhost:8080/webhook",
            "export_first": True,
            "export_file": "batch_export_2.json",
            "use_compression": True,
            "data_source": "memory"
        }
    ]
    
    results = client.batch_rag_operations(rag_configs)
    
    # Sonuçları özetle
    successful = sum(1 for r in results if r.get('success'))
    print(f"\n📊 TOPLU İŞLEM ÖZETİ:")
    print(f"   ✅ Başarılı: {successful}/{len(results)}")
    print(f"   ❌ Başarısız: {len(results) - successful}/{len(results)}")
    
    return results

def example_5_error_handling():
    """
    Örnek 5: Hata yönetimi
    """
    print("\n" + "="*50)
    print("📋 ÖRNEK 5: Hata Yönetimi")
    print("="*50)
    
    client = RAGIntegrationClient()
    
    # Geçersiz URL ile test
    print("🔍 Test 1: Geçersiz URL")
    result1 = client.send_to_rag_simple("http://invalid-url:9999/api")
    print(f"   Sonuç: {'Beklendiği gibi başarısız' if not result1.get('success') else 'Beklenmedik başarı'}")
    
    # Geçersiz dosya ile test
    print("\n🔍 Test 2: Geçersiz dosya")
    result2 = client.send_existing_file_to_rag(
        target_api="http://localhost:8080/ingestJson",
        source_file="nonexistent_file.json"
    )
    print(f"   Sonuç: {'Beklendiği gibi başarısız' if not result2.get('success') else 'Beklenmedik başarı'}")
    
    print("\n✅ Hata yönetimi testleri tamamlandı!")

# ===== MAIN FUNCTION =====

def main():
    """
    Ana fonksiyon - tüm örnekleri çalıştır
    """
    print("🚀 RAG Entegrasyonu Örnekleri")
    print("="*60)
    
    try:
        # Örnek 1: Basit gönderim
        example_1_simple_rag_send()
        
        # Örnek 2: Gelişmiş gönderim
        example_2_advanced_rag_send()
        
        # Örnek 3: Dosya tabanlı
        example_3_file_based_send()
        
        # Örnek 4: Toplu işlemler
        example_4_batch_operations()
        
        # Örnek 5: Hata yönetimi
        example_5_error_handling()
        
        print("\n" + "="*60)
        print("✅ Tüm RAG entegrasyon örnekleri tamamlandı!")
        
    except KeyboardInterrupt:
        print("\n⏹️ İşlem kullanıcı tarafından durduruldu")
    except Exception as e:
        print(f"\n❌ Genel hata: {e}")

if __name__ == "__main__":
    main()
