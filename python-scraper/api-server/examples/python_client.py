# -*- coding: utf-8 -*-
"""
Ekşi Duyuru Crawler API - Python Client Örnekleri

Bu dosya, API'yi Python ile kullanmak için örnek kodlar içerir.
Requests kütüphanesi kullanılarak geliştirilmiştir.

Yazar: AI Assistant
Tarih: 2024
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional

class EksiDuyuruAPIClient:
    """
    Ekşi Duyuru Crawler API Client
    
    API ile etkileşim kurmak için Python client sınıfı
    """
    
    def __init__(self, base_url: str = "http://localhost:8000", api_key: str = "admin123"):
        """
        API Client'ı başlat
        
        Args:
            base_url: API base URL'i
            api_key: API authentication key
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        })
        
        print(f"🔗 API Client başlatıldı: {self.base_url}")
        print(f"🔑 API Key: {api_key[:8]}...")
    
    def health_check(self) -> Dict[str, Any]:
        """
        API sağlık kontrolü
        
        Returns:
            dict: Health check response
        """
        try:
            response = requests.get(f"{self.base_url}/api/v1/health")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ Health check hatası: {e}")
            return {}
    
    def get_system_status(self) -> Dict[str, Any]:
        """
        Sistem durumunu getir
        
        Returns:
            dict: System status response
        """
        try:
            response = self.session.get(f"{self.base_url}/api/v1/status")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ System status hatası: {e}")
            return {}
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Detaylı istatistikleri getir
        
        Returns:
            dict: Statistics response
        """
        try:
            response = self.session.get(f"{self.base_url}/api/v1/stats")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ Statistics hatası: {e}")
            return {}
    
    def start_crawl(self, pages: int = 5, delay: float = 1.0, 
                   use_compression: bool = True, use_database: bool = True) -> Optional[str]:
        """
        Crawl işlemini başlat
        
        Args:
            pages: Crawl edilecek sayfa sayısı
            delay: Sayfalar arası bekleme süresi
            use_compression: Memory dosyasını sıkıştır
            use_database: SQLite veritabanı kullan
            
        Returns:
            str: Job ID (başarılı ise)
        """
        try:
            payload = {
                "pages": pages,
                "delay": delay,
                "use_compression": use_compression,
                "use_database": use_database,
                "memory_file": "crawl_memory.json",
                "db_path": "eksiduyuru.db"
            }
            
            response = self.session.post(f"{self.base_url}/api/v1/crawl", json=payload)
            response.raise_for_status()
            
            result = response.json()
            job_id = result.get('job_id')
            
            print(f"✅ Crawl işlemi başlatıldı: {job_id}")
            print(f"📊 Tahmini süre: {result.get('estimated_duration', 'Bilinmiyor')}")
            
            return job_id
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Crawl başlatma hatası: {e}")
            return None
    
    def get_crawl_status(self, job_id: str) -> Dict[str, Any]:
        """
        Crawl işlemi durumunu getir
        
        Args:
            job_id: Job ID
            
        Returns:
            dict: Job status response
        """
        try:
            response = self.session.get(f"{self.base_url}/api/v1/crawl/{job_id}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ Job status hatası: {e}")
            return {}
    
    def list_crawl_jobs(self) -> list:
        """
        Tüm crawl işlerini listele
        
        Returns:
            list: Job listesi
        """
        try:
            response = self.session.get(f"{self.base_url}/api/v1/crawl")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ Job listesi hatası: {e}")
            return []
    
    def cancel_crawl_job(self, job_id: str) -> bool:
        """
        Crawl işlemini iptal et
        
        Args:
            job_id: Job ID
            
        Returns:
            bool: İptal başarılı mı?
        """
        try:
            response = self.session.delete(f"{self.base_url}/api/v1/crawl/{job_id}")
            response.raise_for_status()
            
            result = response.json()
            print(f"✅ {result.get('message', 'İş iptal edildi')}")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Job iptal hatası: {e}")
            return False
    
    def export_data(self, output_file: str = "export_data.json", 
                   use_compression: bool = False) -> bool:
        """
        Veri dışa aktar
        
        Args:
            output_file: Çıktı dosyası adı
            use_compression: Çıktıyı sıkıştır
            
        Returns:
            bool: Dışa aktarma başarılı mı?
        """
        try:
            payload = {
                "output_file": output_file,
                "use_compression": use_compression,
                "format": "json"
            }
            
            response = self.session.post(f"{self.base_url}/api/v1/export", json=payload)
            response.raise_for_status()
            
            result = response.json()
            print(f"✅ {result.get('message', 'Veri dışa aktarıldı')}")
            print(f"📁 Dosya: {result.get('file', 'Bilinmiyor')}")
            print(f"📊 Boyut: {result.get('file_size', 0)} bytes")
            
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Export hatası: {e}")
            return False
    
    def get_logs(self, lines: int = 100) -> list:
        """
        Log dosyasından son satırları getir
        
        Args:
            lines: Getirilecek satır sayısı
            
        Returns:
            list: Log satırları
        """
        try:
            response = self.session.get(f"{self.base_url}/api/v1/logs?lines={lines}")
            response.raise_for_status()
            
            result = response.json()
            return result.get('content', [])
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Log okuma hatası: {e}")
            return []
    
    def wait_for_job_completion(self, job_id: str, timeout: int = 300, 
                              check_interval: int = 10) -> bool:
        """
        Job'ın tamamlanmasını bekle
        
        Args:
            job_id: Job ID
            timeout: Maksimum bekleme süresi (saniye)
            check_interval: Kontrol aralığı (saniye)
            
        Returns:
            bool: Job başarıyla tamamlandı mı?
        """
        print(f"⏳ Job tamamlanması bekleniyor: {job_id}")
        print(f"⏱️ Timeout: {timeout} saniye, Kontrol aralığı: {check_interval} saniye")
        
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            status = self.get_crawl_status(job_id)
            
            if not status:
                print("❌ Job status alınamadı")
                return False
            
            job_status = status.get('status', 'unknown')
            print(f"📊 Job durumu: {job_status}")
            
            if job_status == 'completed':
                print("✅ Job başarıyla tamamlandı!")
                return True
            elif job_status == 'failed':
                error_msg = status.get('error_message', 'Bilinmeyen hata')
                print(f"❌ Job başarısız: {error_msg}")
                return False
            elif job_status == 'cancelled':
                print("⏹️ Job iptal edildi")
                return False
            
            time.sleep(check_interval)
        
        print(f"⏰ Timeout: Job {timeout} saniye içinde tamamlanamadı")
        return False

# ===== ÖRNEK KULLANIM SENARYOLARI =====

def example_1_basic_usage():
    """
    Örnek 1: Temel API kullanımı
    """
    print("\n" + "="*50)
    print("📋 ÖRNEK 1: Temel API Kullanımı")
    print("="*50)
    
    # API Client'ı başlat
    client = EksiDuyuruAPIClient()
    
    # Health check
    health = client.health_check()
    if health:
        print(f"✅ API Sağlıklı: {health.get('status', 'unknown')}")
    
    # Sistem durumu
    status = client.get_system_status()
    if status:
        print(f"📊 Sistem Durumu: {status.get('status', 'unknown')}")
        print(f"💾 Toplam Entry: {status.get('memory_usage', {}).get('total_entries', 0)}")
        print(f"🗄️ DB Aktif: {status.get('database_status', {}).get('active', False)}")
    
    # İstatistikler
    stats = client.get_statistics()
    if stats:
        memory_stats = stats.get('memory_stats', {})
        print(f"🧠 Memory Entry: {memory_stats.get('total_entries_in_memory', 0)}")
        print(f"🆕 Yeni Entry: {memory_stats.get('new_entries', 0)}")
        print(f"🔄 Güncellenen: {memory_stats.get('updated_entries', 0)}")

def example_2_crawl_workflow():
    """
    Örnek 2: Tam crawl workflow'u
    """
    print("\n" + "="*50)
    print("🕷️ ÖRNEK 2: Crawl Workflow")
    print("="*50)
    
    client = EksiDuyuruAPIClient()
    
    # 1. Sistem durumunu kontrol et
    status = client.get_system_status()
    if not status:
        print("❌ Sistem durumu alınamadı")
        return
    
    print(f"📊 Sistem durumu: {status.get('status', 'unknown')}")
    
    # 2. Crawl işlemini başlat
    job_id = client.start_crawl(pages=2, delay=0.5)
    if not job_id:
        print("❌ Crawl işlemi başlatılamadı")
        return
    
    # 3. Job'ın tamamlanmasını bekle
    success = client.wait_for_job_completion(job_id, timeout=120, check_interval=5)
    
    if success:
        # 4. Final istatistikleri al
        stats = client.get_statistics()
        if stats:
            memory_stats = stats.get('memory_stats', {})
            print(f"\n📈 FINAL İSTATİSTİKLER:")
            print(f"   📚 Toplam Entry: {memory_stats.get('total_entries_in_memory', 0)}")
            print(f"   🆕 Yeni Entry: {memory_stats.get('new_entries', 0)}")
            print(f"   🔄 Güncellenen: {memory_stats.get('updated_entries', 0)}")
            print(f"   💬 Yeni Cevap: {memory_stats.get('new_answers', 0)}")
    else:
        print("❌ Crawl işlemi başarısız")

def example_3_monitoring():
    """
    Örnek 3: Sistem monitoring
    """
    print("\n" + "="*50)
    print("📊 ÖRNEK 3: Sistem Monitoring")
    print("="*50)
    
    client = EksiDuyuruAPIClient()
    
    # Sistem durumu
    status = client.get_system_status()
    if status:
        print(f"🏥 Sistem Durumu: {status.get('status', 'unknown')}")
        print(f"⏰ Uptime: {status.get('uptime', 'Bilinmiyor')}")
        print(f"🔄 Aktif İşler: {status.get('active_jobs', 0)}")
        
        memory_usage = status.get('memory_usage', {})
        print(f"💾 Memory Entry: {memory_usage.get('total_entries', 0)}")
        print(f"🗜️ Compression: {memory_usage.get('compression_status', 'Pasif')}")
        
        db_status = status.get('database_status', {})
        if db_status.get('active'):
            print(f"🗄️ DB Entry: {db_status.get('total_entries', 0)}")
            print(f"🗄️ DB Cevap: {db_status.get('total_answers', 0)}")
            print(f"🗄️ DB Boyut: {db_status.get('database_size', 0)} bytes")
    
    # Detaylı istatistikler
    stats = client.get_statistics()
    if stats:
        memory_stats = stats.get('memory_stats', {})
        db_stats = stats.get('database_stats', {})
        
        print(f"\n📈 DETAYLI İSTATİSTİKLER:")
        print(f"   🧠 Memory Entry: {memory_stats.get('total_entries_in_memory', 0)}")
        print(f"   🆕 Yeni Entry: {memory_stats.get('new_entries', 0)}")
        print(f"   🔄 Güncellenen: {memory_stats.get('updated_entries', 0)}")
        print(f"   ⏭️ Atlanan: {memory_stats.get('skipped_entries', 0)}")
        print(f"   💬 Yeni Cevap: {memory_stats.get('new_answers', 0)}")
        print(f"   💾 Korunan Cevap: {memory_stats.get('preserved_answers', 0)}")
        
        if db_stats:
            print(f"   🗄️ DB Entry: {db_stats.get('total_entries', 0)}")
            print(f"   🗄️ DB Cevap: {db_stats.get('total_answers', 0)}")
            print(f"   🗄️ Kategori: {db_stats.get('total_categories', 0)}")
            print(f"   🗄️ Yazar: {db_stats.get('total_authors', 0)}")

def example_4_data_export():
    """
    Örnek 4: Veri dışa aktarma
    """
    print("\n" + "="*50)
    print("📤 ÖRNEK 4: Veri Dışa Aktarma")
    print("="*50)
    
    client = EksiDuyuruAPIClient()
    
    # Timestamp ile dosya adı oluştur
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Normal JSON export
    print("📄 Normal JSON export...")
    success1 = client.export_data(f"export_{timestamp}.json", use_compression=False)
    
    # Sıkıştırılmış export
    print("🗜️ Sıkıştırılmış export...")
    success2 = client.export_data(f"export_compressed_{timestamp}.json", use_compression=True)
    
    if success1 and success2:
        print("✅ Her iki export da başarılı")
    else:
        print("❌ Export işlemlerinde hata")

def example_5_job_management():
    """
    Örnek 5: Job yönetimi
    """
    print("\n" + "="*50)
    print("⚙️ ÖRNEK 5: Job Yönetimi")
    print("="*50)
    
    client = EksiDuyuruAPIClient()
    
    # Mevcut job'ları listele
    jobs = client.list_crawl_jobs()
    print(f"📋 Toplam Job Sayısı: {len(jobs)}")
    
    for job in jobs:
        job_id = job.get('job_id', 'unknown')
        status = job.get('status', 'unknown')
        start_time = job.get('start_time', 'unknown')
        end_time = job.get('end_time', 'unknown')
        
        print(f"   🔧 Job: {job_id}")
        print(f"      📊 Durum: {status}")
        print(f"      ⏰ Başlangıç: {start_time}")
        print(f"      ⏹️ Bitiş: {end_time}")
        
        if status == 'running':
            print(f"      ⚠️ Bu job hala çalışıyor")
        elif status == 'failed':
            error = job.get('error_message', 'Bilinmeyen hata')
            print(f"      ❌ Hata: {error}")

def example_6_log_monitoring():
    """
    Örnek 6: Log monitoring
    """
    print("\n" + "="*50)
    print("📝 ÖRNEK 6: Log Monitoring")
    print("="*50)
    
    client = EksiDuyuruAPIClient()
    
    # Son 20 log satırını al
    logs = client.get_logs(lines=20)
    
    if logs:
        print(f"📋 Son {len(logs)} log satırı:")
        for i, log in enumerate(logs[-10:], 1):  # Son 10 satırı göster
            print(f"   {i:2d}. {log}")
    else:
        print("❌ Log alınamadı")

# ===== MAIN FUNCTION =====

def main():
    """
    Ana fonksiyon - tüm örnekleri çalıştır
    """
    print("🚀 Ekşi Duyuru Crawler API - Python Client Örnekleri")
    print("="*60)
    
    try:
        # Örnek 1: Temel kullanım
        example_1_basic_usage()
        
        # Örnek 2: Crawl workflow
        example_2_crawl_workflow()
        
        # Örnek 3: Monitoring
        example_3_monitoring()
        
        # Örnek 4: Data export
        example_4_data_export()
        
        # Örnek 5: Job management
        example_5_job_management()
        
        # Örnek 6: Log monitoring
        example_6_log_monitoring()
        
        print("\n" + "="*60)
        print("✅ Tüm örnekler tamamlandı!")
        
    except KeyboardInterrupt:
        print("\n⏹️ İşlem kullanıcı tarafından durduruldu")
    except Exception as e:
        print(f"\n❌ Genel hata: {e}")

if __name__ == "__main__":
    main()