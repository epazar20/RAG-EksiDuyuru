# 🧪 Test Modülü

Bu modül, crawler'ın tüm özelliklerini test etmek için geliştirilmiştir. Kapsamlı test senaryoları ve otomatik test çalıştırma özellikleri sağlar.

## ✨ Özellikler

- **Kapsamlı Test Coverage**: Tüm crawler özelliklerini test eder
- **Otomatik Test Çalıştırma**: Bash script ile kolay test yönetimi
- **Detaylı Raporlama**: JSON ve HTML formatında test sonuçları
- **Modüler Test Yapısı**: Farklı test kategorileri
- **Otomatik Temizlik**: Test sonrası dosya temizliği
- **Hata Yakalama**: Kapsamlı hata yönetimi

## 📁 Dosya Yapısı

```
test/
├── README.md                    # Bu dosya
├── requirements.txt             # Test gereksinimleri
├── test_crawler_client.py      # Ana test client
├── run_tests.sh                # Test başlatıcı script
└── test_results/               # Test sonuçları (otomatik oluşur)
    ├── test_results.json       # JSON test sonuçları
    └── test_report.html        # HTML test raporu
```

## 🚀 Kurulum

### 1. Gereksinimleri Yükle

```bash
cd python-scraper/test
pip install -r requirements.txt
```

### 2. Script'i Çalıştırılabilir Yap

```bash
chmod +x run_tests.sh
```

## 📖 Kullanım

### Test Başlatıcı Script

```bash
# Tüm testleri çalıştır
./run_tests.sh

# Hızlı test (sadece temel özellikler)
./run_tests.sh quick

# Belirli test kategorisi
./run_tests.sh memory
./run_tests.sh database
./run_tests.sh web
./run_tests.sh compression

# Test temizliği
./run_tests.sh clean

# Yardım
./run_tests.sh help
```

### Parametreler

```bash
# Detaylı çıktı
./run_tests.sh all --verbose

# Test sonrası temizlik yapma
./run_tests.sh all --no-clean

# Özel çıktı dizini
./run_tests.sh all --output custom_results
```

### Python Test Client

```bash
# Doğrudan Python ile test
python3 test_crawler_client.py
```

## 🔍 Test Kategorileri

### 1. **Modül Import Testleri**
- Crawler modülünün import edilebilirliği
- Gerekli sınıfların varlığı
- Bağımlılık kontrolü

### 2. **Crawler Oluşturma Testleri**
- Basit crawler oluşturma
- Sıkıştırmalı crawler oluşturma
- Veritabanı ile crawler oluşturma
- Tam özellikli crawler oluşturma

### 3. **Memory Sistemi Testleri**
- Memory dosyası oluşturma
- Memory istatistikleri
- Memory kaydetme/yükleme

### 4. **Sıkıştırma Testleri**
- Gzip sıkıştırma
- Sıkıştırma oranı hesaplama
- Sıkıştırılmış dosya okuma

### 5. **Veritabanı Entegrasyon Testleri**
- SQLite bağlantısı
- Tablo oluşturma
- Veritabanı işlemleri

### 6. **Web Bağlantı Testleri**
- Site erişilebilirliği
- HTML parsing
- Entry bulma

### 7. **Crawl Fonksiyonalite Testleri**
- Crawl fonksiyonları
- Sayfa işleme
- Veri çıkarma

## 📊 Test Sonuçları

### JSON Formatı

```json
{
  "test_start_time": "2024-01-15T10:30:00",
  "tests": {
    "Modül Import Testleri": {
      "status": "PASSED",
      "duration": 0.123,
      "timestamp": "2024-01-15T10:30:00",
      "result": true
    }
  },
  "summary": {
    "total_tests": 7,
    "passed": 7,
    "failed": 0,
    "skipped": 0
  }
}
```

### HTML Raporu

Test sonuçları otomatik olarak HTML formatında da oluşturulur. Bu rapor tarayıcıda açılabilir ve görsel olarak test sonuçlarını gösterir.

## ⚙️ Konfigürasyon

### Test Ortamı

Test script'i otomatik olarak:
- Python path'i ayarlar
- Test sonuç dizinini oluşturur
- Log dosyasını başlatır
- Gereksinimleri kontrol eder

### Test Parametreleri

- `--verbose`: Detaylı çıktı
- `--no-clean`: Test sonrası temizlik yapma
- `--output`: Özel test sonuç dizini

## 🧹 Test Temizliği

Test script'i otomatik olarak:
- Test dosyalarını temizler
- Geçici veritabanlarını kaldırır
- Memory dosyalarını siler
- Test sonuç dizinini temizler

### Manuel Temizlik

```bash
# Test dosyalarını temizle
./run_tests.sh clean

# Belirli dosyaları manuel temizle
rm -f test_*.json test_*.db test_*.gz
rm -rf test_results/
```

## 🔧 Geliştirme

### Yeni Test Ekleme

1. `test_crawler_client.py` dosyasına yeni test metodu ekle
2. `run_tests.sh` script'ine test kategorisi ekle
3. Test listesine yeni testi ekle

### Test Örneği

```python
def test_new_feature(self):
    """Yeni özellik testi"""
    try:
        # Test kodları
        result = some_function()
        
        # Sonucu kontrol et
        if result:
            print("✅ Yeni özellik testi başarılı")
            return True
        else:
            print("❌ Yeni özellik testi başarısız")
            return False
            
    except Exception as e:
        print(f"❌ Test hatası: {e}")
        return False
```

## 📝 Loglar

Test çalıştırılırken detaylı loglar `test_run.log` dosyasına kaydedilir:

- Test başlangıç/bitiş zamanları
- Test sonuçları
- Hata mesajları
- Performans bilgileri

## 🚨 Hata Yönetimi

### Yaygın Hatalar

1. **Import Hatası**: Crawler modülü bulunamadı
   - Çözüm: Python path'i kontrol et

2. **Bağımlılık Hatası**: Gerekli paketler eksik
   - Çözüm: `pip install -r requirements.txt`

3. **Web Bağlantı Hatası**: Site erişilemiyor
   - Çözüm: İnternet bağlantısını kontrol et

4. **Dosya İzin Hatası**: Test dosyaları oluşturulamıyor
   - Çözüm: Dizin izinlerini kontrol et

### Hata Ayıklama

```bash
# Detaylı çıktı ile test
./run_tests.sh all --verbose

# Belirli test kategorisini çalıştır
./run_tests.sh memory

# Test sonuçlarını incele
cat test_results/test_results.json
```

## 📈 Performans

### Test Süreleri

- **Hızlı Test**: ~5-10 saniye
- **Memory Testleri**: ~2-5 saniye
- **Veritabanı Testleri**: ~3-8 saniye
- **Web Testleri**: ~5-15 saniye
- **Sıkıştırma Testleri**: ~1-3 saniye
- **Tüm Testler**: ~20-50 saniye

### Optimizasyon

- Test dosyaları otomatik temizlenir
- Sadece gerekli testler çalıştırılır
- Paralel test çalıştırma (gelecek sürümde)

## 🔗 İlgili Dokümantasyon

- [Crawler Modülü](../crawler/README.md)
- [API Server Modülü](../api-server/README.md)
- [Scheduling Modülü](../scheduling/README.md)
- [Ana Proje README](../README.md)

## 📞 Destek

Test sürecinde sorun yaşarsanız:

1. Log dosyalarını kontrol edin
2. Gereksinimlerin yüklendiğinden emin olun
3. Python path ayarlarını kontrol edin
4. Test temizliği yapın ve tekrar deneyin

## 📄 Lisans

Bu test modülü eğitim amaçlı geliştirilmiştir. Crawler modülünün güvenilirliğini artırmak için kullanılır.
