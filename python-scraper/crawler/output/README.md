# 📁 Crawler Output Dizini

Bu dizin, crawler modülünün ürettiği tüm çıktı dosyalarını içerir.

## 📊 Çıktı Dosyaları

### 1. **`eksiduyuru.json`**
- **Açıklama**: Crawl edilen tüm verilerin JSON formatında saklandığı dosya
- **İçerik**: Entry'ler, sorular, cevaplar, yazarlar, tarihler
- **Format**: Standart JSON
- **Boyut**: Crawl edilen veri miktarına göre değişir

### 2. **`crawl_memory.json.gz`**
- **Açıklama**: Sıkıştırılmış memory dosyası
- **İçerik**: Daha önce crawl edilen entry'lerin bilgileri
- **Format**: Gzip sıkıştırılmış JSON
- **Boyut**: Orijinal dosyadan %70-80 daha küçük
- **Kullanım**: Incremental crawling için gerekli

### 3. **`eksiduyuru.db`**
- **Açıklama**: SQLite veritabanı dosyası
- **İçerik**: Entry'ler ve cevaplar tablolar halinde
- **Format**: SQLite database
- **Kullanım**: Hızlı arama ve filtreleme için

## 🔧 Kullanım

### JSON Dosyasını Okuma
```python
import json

with open('eksiduyuru.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
    
entries = data['entries']
print(f"Toplam {len(entries)} entry bulundu")
```

### Memory Dosyasını Okuma
```python
import gzip
import json

with gzip.open('crawl_memory.json.gz', 'rt', encoding='utf-8') as f:
    memory = json.load(f)
    
print(f"Memory'de {len(memory['entries'])} entry var")
```

### Veritabanını Kullanma
```python
import sqlite3

conn = sqlite3.connect('eksiduyuru.db')
cursor = conn.cursor()

# Tüm entry'leri getir
cursor.execute("SELECT * FROM entries")
entries = cursor.fetchall()

conn.close()
```

## 🧹 Temizlik

### Eski Dosyaları Silme
```bash
# Eski JSON dosyalarını sil
rm eksiduyuru_*.json

# Eski memory dosyalarını sil
rm crawl_memory_*.json*

# Eski veritabanlarını sil
rm eksiduyuru_*.db
```

### Otomatik Temizlik
```bash
# 30 günden eski dosyaları sil
find . -name "*.json" -mtime +30 -delete
find . -name "*.db" -mtime +30 -delete
```

## 📈 Performans

### Dosya Boyutları
- **JSON**: ~1-10 MB (1000 entry için)
- **Memory (sıkıştırılmış)**: ~100-500 KB
- **Database**: ~2-20 MB

### Okuma Hızları
- **JSON**: Yavaş (tüm dosya yüklenir)
- **Memory**: Hızlı (sıkıştırılmış)
- **Database**: Çok hızlı (index'li sorgular)

## ⚠️ Dikkat Edilecekler

1. **Memory dosyasını silmeyin**: Incremental crawling için gerekli
2. **Veritabanı dosyasını koruyun**: Hızlı arama için gerekli
3. **Düzenli yedekleme**: Önemli verileri yedekleyin
4. **Disk alanı**: Büyük crawl'ler için yeterli alan bırakın

## 🔍 Hata Ayıklama

### Dosya Bulunamadı
```bash
# Dosya varlığını kontrol et
ls -la *.json *.db *.gz

# Dosya izinlerini kontrol et
chmod 644 *.json *.db *.gz
```

### Veritabanı Hatası
```bash
# Veritabanı bütünlüğünü kontrol et
sqlite3 eksiduyuru.db "PRAGMA integrity_check;"

# Veritabanını yeniden oluştur
rm eksiduyuru.db
python crawl_eksiduyuru.py --database
```

## 📚 İlgili Dokümantasyon

- [Crawler Modülü](../README.md)
- [Ana Proje README](../../README.md)
- [API Server](../../api-server/README.md)
- [Scheduling](../../scheduling/README.md)
