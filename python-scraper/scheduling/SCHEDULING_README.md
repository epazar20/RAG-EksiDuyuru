# Ekşi Duyuru Crawler - Scheduling Sistemi

Bu dokümantasyon, Ekşi Duyuru Crawler için otomatik zamanlanmış crawl işlemlerini nasıl kuracağınızı ve kullanacağınızı açıklar.

## 🎯 Genel Bakış

Scheduling sistemi, crawler'ı otomatik olarak belirli zamanlarda çalıştırmak için tasarlanmıştır. Bu sistem sayesinde:

- ✅ **Günlük güncellemeler** otomatik olarak yapılır
- ✅ **Haftalık taramalar** belirlenen günlerde çalışır
- ✅ **Test crawl'ları** düzenli aralıklarla yapılır
- ✅ **Log yönetimi** otomatik olarak gerçekleşir
- ✅ **Process monitoring** ile sistem durumu takip edilir

## 🚀 Kurulum

### 1. Gerekli Paketler

```bash
# Python paketlerini yükle
python3 -m pip install beautifulsoup4 schedule requests

# Veya pip3 ile
pip3 install beautifulsoup4 schedule requests
```

### 2. Script'i Çalıştırılabilir Yap

```bash
chmod +x start_scheduler.sh
```

## 📋 Kullanım

### Temel Komutlar

```bash
# Yardım mesajını göster
./start_scheduler.sh help

# Konfigürasyon ayarlarını göster
./start_scheduler.sh config

# Sistem durumunu kontrol et
./start_scheduler.sh status

# Test crawl yap
./start_scheduler.sh test

# Scheduling sistemini başlat
./start_scheduler.sh start

# Scheduling sistemini durdur
./start_scheduler.sh stop

# Scheduling sistemini yeniden başlat
./start_scheduler.sh restart

# Log dosyalarını göster
./start_scheduler.sh logs
```

### Parametreler

```bash
# Sayfa sayısını belirle
./start_scheduler.sh start -p 10

# Gecikme süresini ayarla
./start_scheduler.sh start -d 2.0

# Sıkıştırma kullan
./start_scheduler.sh start -c

# Veritabanı kullan
./start_scheduler.sh start -b

# Günlük crawl saatini değiştir
./start_scheduler.sh start -t 14:00

# Haftalık crawl günlerini değiştir
./start_scheduler.sh start -w "monday,friday"

# Detaylı çıktı
./start_scheduler.sh start -v
```

## ⚙️ Konfigürasyon

### Varsayılan Ayarlar

Script'in başında aşağıdaki değişkenleri düzenleyebilirsiniz:

```bash
# Crawl parametreleri
PAGES=5                                         # Varsayılan sayfa sayısı
DELAY=1.0                                       # Varsayılan gecikme süresi
USE_COMPRESSION=true                            # Memory sıkıştırma kullan
USE_DATABASE=true                               # SQLite veritabanı kullan

# Zamanlama ayarları
DAILY_TIME="09:00"                             # Günlük crawl saati (HH:MM)
WEEKLY_DAYS="monday,wednesday,friday"           # Haftalık crawl günleri
WEEKLY_TIME="14:00"                            # Haftalık crawl saati
```

### Örnek Konfigürasyonlar

#### Senaryo 1: Günlük Güncelleme (Varsayılan)
```bash
# Her gün saat 9:00'da 5 sayfa crawl
./start_scheduler.sh start
```

#### Senaryo 2: Hafta İçi Güncelleme
```bash
# Pazartesi-Cuma saat 14:00'da 3 sayfa crawl
./start_scheduler.sh start -p 3 -t 14:00 -w "monday,tuesday,wednesday,thursday,friday"
```

#### Senaryo 3: Hafta Sonu Tarama
```bash
# Cumartesi-Pazar saat 11:00'da 2 sayfa crawl
./start_scheduler.sh start -p 2 -t 11:00 -w "saturday,sunday"
```

#### Senaryo 4: Yüksek Performans
```bash
# 10 sayfa, sıkıştırma + veritabanı ile
./start_scheduler.sh start -p 10 -c -b
```

## 📁 Dosya Yapısı

Scheduling sistemi çalıştığında aşağıdaki dosyalar oluşturulur:

```
python-scraper/
├── start_scheduler.sh          # Ana scheduling script'i
├── simple_scheduler.py         # Otomatik oluşturulan Python scheduler
├── scheduler.pid              # Process ID dosyası
├── logs/                      # Log dosyaları dizini
│   └── scheduler.log         # Ana log dosyası
└── backups/                   # Backup dosyaları dizini
```

## 🔍 Monitoring ve Loglar

### Log Dosyası

Tüm scheduling işlemleri `logs/scheduler.log` dosyasında kayıt altına alınır:

```bash
# Son log satırlarını göster
./start_scheduler.sh logs

# Log dosyasını canlı takip et
tail -f logs/scheduler.log
```

### Sistem Durumu

```bash
# Sistem durumunu kontrol et
./start_scheduler.sh status

# Process bilgilerini göster
ps aux | grep simple_scheduler
```

## 🛠️ Sorun Giderme

### Yaygın Sorunlar

#### 1. Paket Bulunamadı Hatası
```bash
# Paketleri yeniden yükle
python3 -m pip install --upgrade beautifulsoup4 schedule requests
```

#### 2. Permission Hatası
```bash
# Script'i çalıştırılabilir yap
chmod +x start_scheduler.sh
```

#### 3. Process Zaten Çalışıyor
```bash
# Mevcut process'i durdur
./start_scheduler.sh stop

# PID dosyasını temizle
rm -f scheduler.pid
```

#### 4. Log Dizini Bulunamadı
```bash
# Log dizinini manuel oluştur
mkdir -p logs
```

### Debug Modu

```bash
# Detaylı çıktı ile çalıştır
./start_scheduler.sh start -v
```

## 📊 Performans İpuçları

### 1. Sayfa Sayısı Optimizasyonu
- **Günlük güncelleme**: 3-5 sayfa
- **Haftalık tarama**: 5-10 sayfa
- **Aylık tam tarama**: 20-50 sayfa

### 2. Gecikme Süresi
- **Normal kullanım**: 1.0-2.0 saniye
- **Hızlı tarama**: 0.5-1.0 saniye
- **Sunucu dostu**: 2.0-5.0 saniye

### 3. Zamanlama Stratejisi
- **Günlük**: Saat 09:00 (düşük trafik)
- **Haftalık**: Çarşamba 14:00 (orta trafik)
- **Test**: Her 6 saatte bir (küçük crawl)

## 🔒 Güvenlik ve Bakım

### 1. Log Rotasyonu
Log dosyaları büyüdükçe disk alanı kullanır. Düzenli olarak temizleyin:

```bash
# Eski logları temizle
find logs/ -name "*.log" -mtime +30 -delete
```

### 2. Backup
Önemli verileri düzenli olarak yedekleyin:

```bash
# Memory dosyasını yedekle
cp crawl_memory.json backups/crawl_memory_$(date +%Y%m%d).json

# Veritabanını yedekle
cp eksiduyuru.db backups/eksiduyuru_$(date +%Y%m%d).db
```

### 3. Monitoring
Sistemin düzgün çalıştığını kontrol edin:

```bash
# Cron job ekle (her saat kontrol)
0 * * * * /path/to/start_scheduler.sh status >> /var/log/scheduler_monitor.log
```

## 📞 Destek

### Hata Raporlama

Hata durumunda aşağıdaki bilgileri toplayın:

1. **Hata mesajı**: Tam hata metni
2. **Log dosyası**: `logs/scheduler.log` içeriği
3. **Sistem durumu**: `./start_scheduler.sh status` çıktısı
4. **Python versiyonu**: `python3 --version`
5. **Paket versiyonları**: `pip3 list | grep -E "(beautifulsoup4|schedule|requests)"`

### Test Senaryoları

```bash
# 1. Basit test
./start_scheduler.sh test -p 1

# 2. Konfigürasyon testi
./start_scheduler.sh config

# 3. Başlatma testi
./start_scheduler.sh start
sleep 10
./start_scheduler.sh status
./start_scheduler.sh stop
```

## 🎯 Gelecek Geliştirmeler

- [ ] **Web Dashboard**: Tarayıcı üzerinden yönetim
- [ ] **Email Bildirimleri**: Crawl sonuçları için email
- [ ] **Telegram Bot**: Mobil bildirimler
- [ ] **Grafik Raporlar**: Crawl istatistikleri
- [ ] **Otomatik Backup**: Cloud storage entegrasyonu
- [ ] **Load Balancing**: Çoklu sunucu desteği

## 📄 Lisans

Bu scheduling sistemi eğitim amaçlı geliştirilmiştir. Kullanım öncesi sitenin kullanım şartlarını kontrol edin.

---

**Not**: Bu sistem, Python `schedule` kütüphanesi kullanarak basit scheduling yapar. Daha gelişmiş özellikler için `scheduler_manager.py` dosyasını kullanabilirsiniz.
