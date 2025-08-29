# 🚀 Enhanced Scheduler - Ekşi Duyuru RAG Entegrasyonu

## 📝 Genel Bakış

Enhanced Scheduler, Ekşi Duyuru crawler'ını **yeni `/api/v1/crawl-and-send` endpoint'ini** kullanarak otomatik olarak çalıştırır ve toplanan verileri **RAG sistemine** gönderir. Bu sistem, properties dosyası ile tam olarak konfigüre edilebilir.

## 🎯 Yeni Özellikler

### ✅ **API Tabanlı Crawl+RAG**
- Tek işlemde hem crawl hem RAG gönderimi
- Sadece **yeni veriler** RAG sistemine gönderilir
- Retry ve error handling desteği
- Hybrid AI support (Ollama + External providers)

### ✅ **Properties Tabanlı Konfigürasyon**
- `scheduler_config.properties` ile tüm ayarlar
- Scheduler yeniden başlatmadan ayar değişikliği
- Multiple job desteği (daily, weekly, test, custom)

### ✅ **Gelişmiş Yönetim**
- `start_enhanced_scheduler.sh` management script'i
- Real-time durum takibi
- Detaylı log sistemi

## 🚀 Kurulum ve Kullanım

### 1. Gereksinimler
```bash
# Python paketlerini yükle
pip install schedule requests configparser psutil

# Veya requirements.txt ile
pip install -r requirements.txt
```

### 2. Konfigürasyon
`scheduler_config.properties` dosyasını düzenleyin:

```ini
[api]
base_url = http://localhost:8000
key = admin123
timeout = 300
retry_count = 3

[rag]
target_api = http://localhost:8080/ingestJson

[daily]
enabled = true
pages = 5
delay = 1.0
schedule = 09:00

[weekly]
enabled = true
pages = 20
delay = 1.5
schedule = monday:02:00
```

### 3. Çalıştırma
```bash
# Scheduler'ı başlat
./start_enhanced_scheduler.sh start

# Durumu kontrol et
./start_enhanced_scheduler.sh status

# Durdur
./start_enhanced_scheduler.sh stop

# Yeniden başlat
./start_enhanced_scheduler.sh restart

# Konfigürasyonu düzenle
./start_enhanced_scheduler.sh config

# Log'ları görüntüle
./start_enhanced_scheduler.sh logs
```

## ⚙️ Konfigürasyon Detayları

### 📡 **API Ayarları**
| Parameter | Açıklama | Varsayılan |
|-----------|----------|------------|
| `api.base_url` | API server URL'i | `http://localhost:8000` |
| `api.key` | API authentication key | `admin123` |
| `api.timeout` | Request timeout (saniye) | `300` |
| `api.retry_count` | Hata durumunda retry sayısı | `3` |

### 🎯 **RAG Ayarları**
| Parameter | Açıklama | Varsayılan |
|-----------|----------|------------|
| `rag.target_api` | RAG sistem endpoint'i | `http://localhost:8080/ingestJson` |

### 📅 **Job Ayarları**
Her job için ayarlanabilir parametreler:

| Parameter | Açıklama | Örnek |
|-----------|----------|-------|
| `enabled` | Job aktif mi? | `true/false` |
| `pages` | Crawl edilecek sayfa sayısı | `5` |
| `delay` | Sayfalar arası gecikme (saniye) | `1.0` |
| `schedule` | Çalışma zamanı | `09:00` veya `monday:02:00` |
| `description` | Job açıklaması (opsiyonel) | `Günlük güncelleme` |

### 🕐 **Schedule Formatları**

#### **1. Günlük Saat**
```ini
schedule = 09:00      # Her gün saat 09:00'da
schedule = 14:30      # Her gün saat 14:30'da
schedule = 23:59      # Her gün saat 23:59'da
```

#### **2. Haftalık**
```ini
schedule = monday:09:00      # Her Pazartesi 09:00'da
schedule = friday:18:00      # Her Cuma 18:00'da
schedule = sunday:02:00      # Her Pazar 02:00'da
```

Günler: `monday`, `tuesday`, `wednesday`, `thursday`, `friday`, `saturday`, `sunday`

#### **3. Dakikalık (Basit Cron)**
```ini
schedule = */1 * * * *       # Her dakika
schedule = */5 * * * *       # Her 5 dakikada
schedule = */15 * * * *      # Her 15 dakikada
schedule = */30 * * * *      # Her 30 dakikada
```

## 📊 **Önceden Tanımlı Job'lar**

### 🌅 **Daily Job**
- **Amaç:** Günlük küçük güncelleme
- **Varsayılan Zamanlama:** Her gün 09:00
- **Sayfa Sayısı:** 5
- **Özellik:** Günlük yeni duyuruları yakalar

### 📅 **Weekly Job**
- **Amaç:** Haftalık büyük tarama
- **Varsayılan Zamanlama:** Her Pazartesi 02:00
- **Sayfa Sayısı:** 20
- **Özellik:** Comprehensive veri toplama

### 🧪 **Test Job**
- **Amaç:** Test ve debug
- **Varsayılan Durum:** Pasif
- **Zamanlama:** 15 dakikada bir
- **Özellik:** Development ve testing için

### 🎯 **Custom Jobs**
- **custom1** ve **custom2**: Özel gereksinimler için
- Tamamen konfigüre edilebilir
- İhtiyaca göre aktifleştirilebilir

## 📝 **Log Sistemi**

### **Log Dosyaları**
- `logs/enhanced_scheduler.log` - Ana scheduler log'u
- `logs/scheduler_output.log` - Process output log'u

### **Log Levels**
- `DEBUG` - Detaylı debug bilgileri
- `INFO` - Genel bilgilendirme (varsayılan)
- `WARNING` - Uyarı mesajları  
- `ERROR` - Hata mesajları

### **Log Rotation**
```ini
[log]
level = INFO
max_size = 10        # MB
backup_count = 5     # Eski log dosyası sayısı
```

## 🔧 **Yönetim Komutları**

### **Durum Kontrolü**
```bash
./start_enhanced_scheduler.sh status
```
Gösterir:
- Process durumu (PID, uptime)
- Log dosyası boyutları
- Son log mesajları
- Aktif job'lar
- Konfigürasyon özeti

### **Live Monitoring**
```bash
# Log'ları canlı takip et
tail -f logs/enhanced_scheduler.log

# Son 50 satırı göster
tail -n 50 logs/enhanced_scheduler.log

# Tüm log'u filtrele
grep "başarılı" logs/enhanced_scheduler.log
```

## 🎭 **Kullanım Senaryoları**

### **1. Development Environment**
```ini
[daily]
enabled = true
pages = 2
delay = 0.5
schedule = */30 * * * *    # Her 30 dakikada test

[test]
enabled = true
pages = 1
delay = 0.3
schedule = */5 * * * *     # Her 5 dakikada hızlı test
```

### **2. Production Environment**
```ini
[daily]
enabled = true
pages = 5
delay = 1.0
schedule = 09:00           # Günlük 09:00'da

[weekly]
enabled = true
pages = 30
delay = 2.0
schedule = sunday:02:00    # Haftalık Pazar 02:00'da

[test]
enabled = false            # Production'da test kapalı
```

### **3. High Frequency Updates**
```ini
[daily]
enabled = true
pages = 3
delay = 0.8
schedule = 06:00

[custom1]
enabled = true
pages = 3
delay = 0.8  
schedule = 12:00
description = Öğle Güncellemesi

[custom2]
enabled = true
pages = 3
delay = 0.8
schedule = 18:00
description = Akşam Güncellemesi
```

## 🚨 **Troubleshooting**

### **Scheduler Başlamıyor**
```bash
# Konfigürasyon dosyasını kontrol et
./start_enhanced_scheduler.sh config

# Log'ları kontrol et
cat logs/scheduler_output.log

# Manuel başlatma (debug için)
python3 enhanced_scheduler.py
```

### **Job Çalışmıyor**
1. Job `enabled = true` mi?
2. Schedule formatı doğru mu?
3. API server çalışıyor mu?
4. RAG server çalışıyor mu?

```bash
# API server kontrolü
curl http://localhost:8000/api/v1/health

# RAG server kontrolü  
curl http://localhost:8080/health
```

### **RAG Gönderim Hatası**
1. RAG endpoint URL'i doğru mu?
2. Network connectivity var mı?
3. Timeout çok düşük mü?

```ini
[api]
timeout = 600              # Timeout'u artır
retry_count = 5            # Retry sayısını artır

[rag]
target_api = http://correct-rag-url/ingest
```

## 🔄 **Migration from Old Scheduler**

Eski `simple_scheduler.py`'den geçiş:

1. **Backup:** Eski scheduler'ı durdur
```bash
pkill -f simple_scheduler
```

2. **Config:** `scheduler_config.properties` oluştur
```bash
cp scheduler_config.properties.example scheduler_config.properties
```

3. **Customize:** Ayarları ihtiyaçlarınıza göre düzenleyin

4. **Start:** Yeni scheduler'ı başlatın
```bash
./start_enhanced_scheduler.sh start
```

## 📈 **Performance Tips**

### **Optimal Settings**
- **Günlük kullanım:** `pages=5`, `delay=1.0`
- **Yoğun kullanım:** `pages=10`, `delay=0.8`
- **Conservative:** `pages=3`, `delay=2.0`

### **Resource Management**
```ini
[api]
timeout = 300              # Reasonable timeout
retry_count = 3            # Don't overdo retries

[log]
max_size = 5               # Keep logs manageable
backup_count = 3           # Don't keep too many old logs
```

## 🎯 **Best Practices**

1. **🕐 Zamanlama**
   - Yoğun saatleri avoid edin
   - Staggered schedule kullanın (09:00, 14:00, 19:00)
   - Weekend'lerde daha kapsamlı crawl'lar

2. **📊 Monitoring**
   - Log'ları düzenli kontrol edin
   - RAG server kapasitesini izleyin
   - API rate limit'lerini göz önünde bulundurun

3. **⚡ Performance**
   - `delay` parametresini server yükü bazında ayarlayın
   - Concurrent job'ları minimize edin
   - Network durumuna göre `timeout` ayarlayın

4. **🔒 Security**
   - API key'leri secure tutun
   - Log dosyalarındaki sensitive bilgileri maskeleyin
   - Regular security updates yapın

---

## 📞 **Destek**

Herhangi bir sorun yaşıyorsanız:

1. **Log'ları kontrol edin:**
   ```bash
   ./start_enhanced_scheduler.sh logs
   ```

2. **Status raporu alın:**
   ```bash
   ./start_enhanced_scheduler.sh status
   ```

3. **Manuel test yapın:**
   ```bash
   # API endpoint'i manuel test et
   curl -X POST \
     -H "Authorization: Bearer admin123" \
     -H "Content-Type: application/json" \
     -d '{"target_api": "http://localhost:8080/ingestJson", "pages": 1}' \
     http://localhost:8000/api/v1/crawl-and-send
   ```

**🎉 Enhanced Scheduler ile RAG entegrasyonunuz artık tamamen otomatik!** 🚀
