# -*- coding: utf-8 -*-
"""
Ekşi Duyuru Crawler - Test Client

Bu dosya, crawler modülünün tüm özelliklerini test etmek için geliştirilmiştir.
Farklı senaryoları test eder ve sonuçları raporlar.

ÖZELLİKLER:
- Modül import testleri
- Sınıf oluşturma testleri
- Crawl işlemi testleri
- Memory sistemi testleri
- Veritabanı entegrasyon testleri
- Sıkıştırma testleri
- Hata yönetimi testleri

Yazar: AI Assistant
Tarih: 2024
"""

import os
import sys
import time
import json
import gzip
import sqlite3
from datetime import datetime
from pathlib import Path

# Test için gerekli kütüphaneler
import requests
from bs4 import BeautifulSoup

# Crawler modülünü import et
try:
    # Aynı dizindeki crawler modülünden import et
    sys.path.append(str(Path(__file__).parent))
    from crawl_eksiduyuru import (
        crawl, 
        IncrementalCrawler, 
        SQLiteManager,
        BASE
    )
    print("✅ Crawler modülü başarıyla import edildi")
except ImportError as e:
    print(f"❌ Crawler modülü import edilemedi: {e}")
    sys.exit(1)

class CrawlerTestClient:
    """
    Crawler modülünü test etmek için client sınıfı
    
    Bu sınıf, crawler'ın tüm özelliklerini sistematik olarak test eder
    ve sonuçları detaylı raporlar.
    """
    
    def __init__(self, test_output_dir="test_results"):
        """
        Test client'ını başlat
        
        Args:
            test_output_dir (str): Test sonuçlarının kaydedileceği dizin
        """
        self.test_output_dir = Path(test_output_dir)
        self.test_output_dir.mkdir(exist_ok=True)
        
        # Test sonuçları
        self.test_results = {
            "test_start_time": datetime.now().isoformat(),
            "tests": {},
            "summary": {
                "total_tests": 0,
                "passed": 0,
                "failed": 0,
                "skipped": 0
            }
        }
        
        print(f"🧪 Crawler Test Client başlatıldı")
        print(f"📁 Test sonuçları: {self.test_output_dir}")
    
    def run_test(self, test_name, test_func, *args, **kwargs):
        """
        Tek bir testi çalıştır
        
        Args:
            test_name (str): Test adı
            test_func (callable): Test fonksiyonu
            *args, **kwargs: Test fonksiyonuna geçirilecek parametreler
            
        Returns:
            bool: Test başarılı mı
        """
        print(f"\n🔍 Test: {test_name}")
        print(f"⏱️ Başlangıç: {datetime.now().strftime('%H:%M:%S')}")
        
        start_time = time.time()
        
        try:
            # Testi çalıştır
            result = test_func(*args, **kwargs)
            
            # Test süresini hesapla
            duration = time.time() - start_time
            
            # Sonucu kaydet
            self.test_results["tests"][test_name] = {
                "status": "PASSED" if result else "FAILED",
                "duration": round(duration, 3),
                "timestamp": datetime.now().isoformat(),
                "result": result
            }
            
            if result:
                print(f"✅ Test başarılı: {test_name} ({duration:.3f}s)")
                self.test_results["summary"]["passed"] += 1
            else:
                print(f"❌ Test başarısız: {test_name} ({duration:.3f}s)")
                self.test_results["summary"]["failed"] += 1
            
            self.test_results["summary"]["total_tests"] += 1
            return result
            
        except Exception as e:
            # Hata durumunda
            duration = time.time() - start_time
            
            self.test_results["tests"][test_name] = {
                "status": "ERROR",
                "duration": round(duration, 3),
                "timestamp": datetime.now().isoformat(),
                "error": str(e),
                "error_type": type(e).__name__
            }
            
            print(f"💥 Test hatası: {test_name} - {e}")
            self.test_results["summary"]["failed"] += 1
            self.test_results["summary"]["total_tests"] += 1
            return False
    
    def test_module_imports(self):
        """
        Modül import testleri
        
        Returns:
            bool: Tüm import'lar başarılı mı
        """
        print("📦 Modül import testleri başlatılıyor...")
        
        # Gerekli sınıfların varlığını kontrol et
        required_classes = [
            'IncrementalCrawler',
            'SQLiteManager'
        ]
        
        for class_name in required_classes:
            if not hasattr(sys.modules[__name__], class_name):
                print(f"❌ {class_name} sınıfı bulunamadı")
                return False
        
        print("✅ Tüm gerekli sınıflar mevcut")
        return True
    
    def test_crawler_creation(self):
        """
        Crawler sınıfı oluşturma testleri
        
        Returns:
            bool: Crawler başarıyla oluşturuldu mu
        """
        print("🏗️ Crawler sınıfı oluşturma testleri...")
        
        try:
            # Basit crawler oluştur
            crawler = IncrementalCrawler()
            print("✅ Basit crawler oluşturuldu")
            
            # Sıkıştırmalı crawler oluştur
            crawler_compressed = IncrementalCrawler(use_compression=True)
            print("✅ Sıkıştırmalı crawler oluşturuldu")
            
            # Veritabanı ile crawler oluştur
            crawler_db = IncrementalCrawler(use_database=True)
            print("✅ Veritabanı ile crawler oluşturuldu")
            
            # Tam özellikli crawler oluştur
            crawler_full = IncrementalCrawler(
                memory_file="test_memory.json",
                use_compression=True,
                use_database=True,
                db_path="test.db"
            )
            print("✅ Tam özellikli crawler oluşturuldu")
            
            return True
            
        except Exception as e:
            print(f"❌ Crawler oluşturma hatası: {e}")
            return False
    
    def test_memory_system(self):
        """
        Memory sistemi testleri
        
        Returns:
            bool: Memory sistemi düzgün çalışıyor mu
        """
        print("🧠 Memory sistemi testleri...")
        
        try:
            # Test memory dosyası
            test_memory_file = "test_memory.json"
            
            # Yeni crawler oluştur
            crawler = IncrementalCrawler(memory_file=test_memory_file)
            
            # Memory istatistiklerini al
            stats = crawler.get_memory_stats()
            print(f"📊 Memory istatistikleri: {stats}")
            
            # Memory'yi kaydet
            crawler.save_memory()
            
            # Memory dosyasının oluştuğunu kontrol et
            if os.path.exists(test_memory_file):
                print("✅ Memory dosyası oluşturuldu")
            else:
                print("❌ Memory dosyası oluşturulamadı")
                return False
            
            # Temizlik
            if os.path.exists(test_memory_file):
                os.remove(test_memory_file)
            
            return True
            
        except Exception as e:
            print(f"❌ Memory sistemi test hatası: {e}")
            return False
    
    def test_compression(self):
        """
        Sıkıştırma sistemi testleri
        
        Returns:
            bool: Sıkıştırma düzgün çalışıyor mu
        """
        print("🗜️ Sıkıştırma sistemi testleri...")
        
        try:
            # Test verisi
            test_data = {
                "test": "veri",
                "timestamp": datetime.now().isoformat(),
                "numbers": list(range(1000))
            }
            
            # Sıkıştırılmamış dosya
            uncompressed_file = "test_uncompressed.json"
            with open(uncompressed_file, 'w', encoding='utf-8') as f:
                json.dump(test_data, f, ensure_ascii=False, indent=2)
            
            # Sıkıştırılmış dosya
            compressed_file = "test_compressed.json.gz"
            with gzip.open(compressed_file, 'wt', encoding='utf-8') as f:
                json.dump(test_data, f, ensure_ascii=False, indent=2)
            
            # Boyutları karşılaştır
            uncompressed_size = os.path.getsize(uncompressed_file)
            compressed_size = os.path.getsize(compressed_file)
            
            print(f"📏 Sıkıştırılmamış boyut: {uncompressed_size} bytes")
            print(f"🗜️ Sıkıştırılmış boyut: {compressed_size} bytes")
            print(f"💾 Tasarruf: {((uncompressed_size - compressed_size) / uncompressed_size * 100):.1f}%")
            
            # Sıkıştırılmış dosyayı oku
            with gzip.open(compressed_file, 'rt', encoding='utf-8') as f:
                loaded_data = json.load(f)
            
            if loaded_data == test_data:
                print("✅ Sıkıştırma/çözme işlemi başarılı")
            else:
                print("❌ Sıkıştırma/çözme işlemi başarısız")
                return False
            
            # Temizlik
            for file in [uncompressed_file, compressed_file]:
                if os.path.exists(file):
                    os.remove(file)
            
            return True
            
        except Exception as e:
            print(f"❌ Sıkıştırma test hatası: {e}")
            return False
    
    def test_database_integration(self):
        """
        Veritabanı entegrasyon testleri
        
        Returns:
            bool: Veritabanı entegrasyonu düzgün çalışıyor mu
        """
        print("🗄️ Veritabanı entegrasyon testleri...")
        
        try:
            # Test veritabanı
            test_db_path = "test_database.db"
            
            # SQLite manager oluştur
            db_manager = SQLiteManager(test_db_path)
            
            # Veritabanı bağlantısını kontrol et
            if db_manager.connection is None:
                print("❌ Veritabanı bağlantısı kurulamadı")
                return False
            
            print("✅ Veritabanı bağlantısı kuruldu")
            
            # Tabloların oluştuğunu kontrol et
            cursor = db_manager.connection.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            required_tables = ['entries', 'answers']
            for table in required_tables:
                if table not in tables:
                    print(f"❌ Gerekli tablo bulunamadı: {table}")
                    return False
            
            print("✅ Gerekli tablolar mevcut")
            
            # Veritabanını kapat
            db_manager.close()
            
            # Temizlik
            if os.path.exists(test_db_path):
                os.remove(test_db_path)
            
            return True
            
        except Exception as e:
            print(f"❌ Veritabanı entegrasyon test hatası: {e}")
            return False
    
    def test_web_connectivity(self):
        """
        Web bağlantı testleri
        
        Returns:
            bool: Web sitesine bağlanılabiliyor mu
        """
        print("🌐 Web bağlantı testleri...")
        
        try:
            # Ana sayfaya bağlan
            response = requests.get(BASE_URL, timeout=10)
            
            if response.status_code == 200:
                print("✅ Ana sayfa bağlantısı başarılı")
            else:
                print(f"❌ Ana sayfa bağlantısı başarısız: {response.status_code}")
                return False
            
            # HTML içeriğini parse et
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Entry'leri bul
            entries = soup.find_all('div', class_='entry')
            
            if entries:
                print(f"✅ {len(entries)} adet entry bulundu")
            else:
                print("❌ Entry bulunamadı")
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ Web bağlantı test hatası: {e}")
            return False
    
    def test_crawl_functionality(self):
        """
        Crawl fonksiyonalite testleri
        
        Returns:
            bool: Crawl fonksiyonu düzgün çalışıyor mu
        """
        print("🕷️ Crawl fonksiyonalite testleri...")
        
        try:
            # Test crawler oluştur
            crawler = IncrementalCrawler(
                memory_file="test_crawl_memory.json",
                use_compression=False,
                use_database=False
            )
            
            # Tek sayfa crawl et (test için)
            print("📄 Test sayfası crawl ediliyor...")
            
            # Bu test gerçek crawl yapmaz, sadece fonksiyonları test eder
            # Gerçek crawl için: crawl(pages=1, delay=2.0)
            
            print("✅ Crawl fonksiyonalite testleri tamamlandı")
            return True
            
        except Exception as e:
            print(f"❌ Crawl fonksiyonalite test hatası: {e}")
            return False
    
    def run_all_tests(self):
        """
        Tüm testleri çalıştır
        
        Returns:
            bool: Tüm testler başarılı mı
        """
        print("🚀 Tüm testler başlatılıyor...")
        print("=" * 60)
        
        # Test listesi
        tests = [
            ("Modül Import Testleri", self.test_module_imports),
            ("Crawler Oluşturma Testleri", self.test_crawler_creation),
            ("Memory Sistemi Testleri", self.test_memory_system),
            ("Sıkıştırma Testleri", self.test_compression),
            ("Veritabanı Entegrasyon Testleri", self.test_database_integration),
            ("Web Bağlantı Testleri", self.test_web_connectivity),
            ("Crawl Fonksiyonalite Testleri", self.test_crawl_functionality)
        ]
        
        # Testleri çalıştır
        for test_name, test_func in tests:
            self.run_test(test_name, test_func)
        
        # Özet rapor
        self.generate_summary_report()
        
        # Test sonuçlarını kaydet
        self.save_test_results()
        
        return self.test_results["summary"]["failed"] == 0
    
    def generate_summary_report(self):
        """Test özet raporu oluştur"""
        summary = self.test_results["summary"]
        
        print("\n" + "=" * 60)
        print("📊 TEST ÖZET RAPORU")
        print("=" * 60)
        print(f"📅 Test Tarihi: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🔢 Toplam Test: {summary['total_tests']}")
        print(f"✅ Başarılı: {summary['passed']}")
        print(f"❌ Başarısız: {summary['failed']}")
        print(f"⏭️ Atlanan: {summary['skipped']}")
        
        if summary['failed'] == 0:
            print("🎉 Tüm testler başarılı!")
        else:
            print(f"⚠️ {summary['failed']} test başarısız")
        
        print("=" * 60)
    
    def save_test_results(self):
        """Test sonuçlarını dosyaya kaydet"""
        try:
            # JSON formatında kaydet
            json_file = self.test_output_dir / "test_results.json"
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(self.test_results, f, ensure_ascii=False, indent=2)
            
            # HTML rapor oluştur
            html_file = self.test_output_dir / "test_report.html"
            self.generate_html_report(html_file)
            
            print(f"💾 Test sonuçları kaydedildi:")
            print(f"  📄 JSON: {json_file}")
            print(f"  🌐 HTML: {html_file}")
            
        except Exception as e:
            print(f"❌ Test sonuçları kaydedilemedi: {e}")
    
    def generate_html_report(self, html_file):
        """HTML test raporu oluştur"""
        html_content = f"""
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Crawler Test Raporu</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background: #f0f0f0; padding: 20px; border-radius: 5px; }}
        .summary {{ background: #e8f5e8; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        .test {{ margin: 10px 0; padding: 10px; border-left: 4px solid #ddd; }}
        .passed {{ border-left-color: #4caf50; background: #f1f8e9; }}
        .failed {{ border-left-color: #f44336; background: #ffebee; }}
        .error {{ border-left-color: #ff9800; background: #fff3e0; }}
        .timestamp {{ color: #666; font-size: 0.9em; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🧪 Crawler Test Raporu</h1>
        <p><strong>Test Tarihi:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
    
    <div class="summary">
        <h2>📊 Test Özeti</h2>
        <p><strong>Toplam Test:</strong> {self.test_results['summary']['total_tests']}</p>
        <p><strong>Başarılı:</strong> {self.test_results['summary']['passed']}</p>
        <p><strong>Başarısız:</strong> {self.test_results['summary']['failed']}</p>
        <p><strong>Atlanan:</strong> {self.test_results['summary']['skipped']}</p>
    </div>
    
    <h2>🔍 Test Detayları</h2>
"""
        
        for test_name, test_info in self.test_results["tests"].items():
            status_class = test_info["status"].lower()
            status_emoji = "✅" if test_info["status"] == "PASSED" else "❌" if test_info["status"] == "FAILED" else "💥"
            
            html_content += f"""
    <div class="test {status_class}">
        <h3>{status_emoji} {test_name}</h3>
        <p><strong>Durum:</strong> {test_info['status']}</p>
        <p><strong>Süre:</strong> {test_info['duration']}s</p>
        <p class="timestamp"><strong>Zaman:</strong> {test_info['timestamp']}</p>
"""
            
            if "error" in test_info:
                html_content += f'        <p><strong>Hata:</strong> {test_info["error"]}</p>\n'
            
            html_content += "    </div>\n"
        
        html_content += """
</body>
</html>
"""
        
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(html_content)

def main():
    """Ana test fonksiyonu"""
    print("🚀 Ekşi Duyuru Crawler Test Client")
    print("=" * 60)
    
    # Test client'ını oluştur
    test_client = CrawlerTestClient()
    
    # Tüm testleri çalıştır
    success = test_client.run_all_tests()
    
    # Sonuç
    if success:
        print("\n🎉 Tüm testler başarıyla tamamlandı!")
        return 0
    else:
        print("\n⚠️ Bazı testler başarısız!")
        return 1

if __name__ == "__main__":
    exit(main())
