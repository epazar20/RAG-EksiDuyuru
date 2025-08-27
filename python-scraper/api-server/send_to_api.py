import requests, json, argparse

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--api", default="http://localhost:8080/ingestJson")
    ap.add_argument("--json", default="eksiduyuru.json")
    args = ap.parse_args()

    with open(args.json, encoding="utf-8") as f:
        data = json.load(f)
    print(f"Gönderiliyor: {len(data)} kayıt → {args.api}")
    r = requests.post(args.api, json=data, timeout=60)
    print(r.status_code)
    print(r.text[:1000])


#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API'ye JSON Veri Gönderme Script'i

Bu script, crawl edilen JSON verilerini belirtilen API endpoint'ine POST isteği ile gönderir.
Özellikle RAG (Retrieval-Augmented Generation) sistemlerine veri aktarımı için tasarlanmıştır.

Kullanım:
    python send_to_api.py                                    # Varsayılan ayarlarla
    python send_to_api.py --api http://example.com/api      # Özel API endpoint
    python send_to_api.py --json veri.json                  # Özel JSON dosyası

Yazar: AI Assistant
Tarih: 2024
"""

# Gerekli kütüphaneleri import ediyoruz
import requests          # HTTP istekleri için (POST, GET gibi)
import json             # JSON formatında veri okuma/yazma için
import argparse         # Komut satırı parametrelerini işlemek için

def main():
    """
    Ana fonksiyon - JSON verilerini API'ye gönderir
    """
    
    # ===== KOMUT SATIRI PARAMETRELERİNİ TANIMLA =====
    # ArgumentParser ile komut satırından gelen parametreleri işle
    ap = argparse.ArgumentParser(
        description="JSON verilerini API endpoint'ine gönderir",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Örnekler:
  python send_to_api.py                                    # Varsayılan ayarlarla
  python send_to_api.py --api http://example.com/api      # Özel API endpoint
  python send_to_api.py --json veri.json                  # Özel JSON dosyası
        """
    )
    
    # API endpoint parametresi - verinin gönderileceği URL
    ap.add_argument(
        "--api", 
        default="http://localhost:8080/ingestJson",
        help="Veri gönderilecek API endpoint URL'i (varsayılan: http://localhost:8080/ingestJson)"
    )
    
    # JSON dosyası parametresi - gönderilecek verinin bulunduğu dosya
    ap.add_argument(
        "--json", 
        default="eksiduyuru.json",
        help="Gönderilecek JSON verilerinin bulunduğu dosya (varsayılan: eksiduyuru.json)"
    )
    
    # Komut satırı parametrelerini parse et
    args = ap.parse_args()
    
    # ===== JSON DOSYASINI OKU =====
    print(f"📁 JSON dosyası okunuyor: {args.json}")
    
    try:
        # JSON dosyasını UTF-8 encoding ile aç ve oku
        # encoding="utf-8" Türkçe karakterlerin doğru okunmasını sağlar
        with open(args.json, encoding="utf-8") as f:
            # JSON dosyasındaki veriyi Python dictionary/list'ine çevir
            data = json.load(f)
        
        print(f"✅ JSON dosyası başarıyla okundu")
        print(f"📊 Toplam kayıt sayısı: {len(data)}")
        
    except FileNotFoundError:
        print(f"❌ Hata: {args.json} dosyası bulunamadı!")
        print(f"   💡 Dosyanın mevcut dizinde olduğundan emin olun")
        return
    except json.JSONDecodeError as e:
        print(f"❌ Hata: JSON dosyası parse edilemedi!")
        print(f"   🔍 Hata detayı: {e}")
        return
    except Exception as e:
        print(f"❌ Beklenmeyen hata: {e}")
        return
    
    # ===== API'YE VERİ GÖNDER =====
    print(f"\n🚀 Veri gönderiliyor...")
    print(f"   📤 Hedef: {args.api}")
    print(f"   📦 Veri boyutu: {len(data)} kayıt")
    
    try:
        # POST isteği ile JSON verisini API'ye gönder
        # json=data: Veriyi otomatik olarak JSON formatına çevirir
        # timeout=60: 60 saniye sonra istek zaman aşımına uğrar
        r = requests.post(args.api, json=data, timeout=60)
        
        # ===== SONUÇLARI GÖSTER =====
        print(f"\n📡 API Yanıtı:")
        print(f"   🔢 HTTP Status Code: {r.status_code}")
        
        # HTTP status code'a göre sonucu değerlendir
        if r.status_code == 200:
            print(f"   ✅ Başarılı! Veri başarıyla gönderildi")
        elif r.status_code == 201:
            print(f"   ✅ Başarılı! Veri oluşturuldu")
        elif r.status_code == 400:
            print(f"   ⚠️ Hata: Geçersiz istek (Bad Request)")
        elif r.status_code == 401:
            print(f"   🔒 Hata: Yetkilendirme gerekli (Unauthorized)")
        elif r.status_code == 403:
            print(f"   🚫 Hata: Erişim reddedildi (Forbidden)")
        elif r.status_code == 404:
            print(f"   🔍 Hata: API endpoint bulunamadı (Not Found)")
        elif r.status_code == 500:
            print(f"   💥 Hata: Sunucu hatası (Internal Server Error)")
        else:
            print(f"   ❓ Bilinmeyen status code: {r.status_code}")
        
        # API'den dönen yanıt metnini göster (ilk 1000 karakter)
        print(f"\n📝 API Yanıt Metni (ilk 1000 karakter):")
        print(f"   {r.text[:1000]}")
        
        # Yanıt çok uzunsa kısaltıldığını belirt
        if len(r.text) > 1000:
            print(f"   ... (toplam {len(r.text)} karakter, kısaltıldı)")
        
    except requests.exceptions.Timeout:
        print(f"❌ Hata: İstek zaman aşımına uğradı (60 saniye)")
        print(f"   💡 API sunucusunun çalıştığından ve erişilebilir olduğundan emin olun")
    except requests.exceptions.ConnectionError:
        print(f"❌ Hata: Bağlantı hatası!")
        print(f"   💡 API sunucusunun çalıştığından ve URL'in doğru olduğundan emin olun")
    except requests.exceptions.RequestException as e:
        print(f"❌ Hata: İstek hatası: {e}")
    except Exception as e:
        print(f"❌ Beklenmeyen hata: {e}")
    
    print(f"\n🏁 İşlem tamamlandı!")

# Script doğrudan çalıştırıldığında main() fonksiyonunu çağır
if __name__ == "__main__":
    main()