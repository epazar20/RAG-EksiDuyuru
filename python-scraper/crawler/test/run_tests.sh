#!/bin/bash
# -*- coding: utf-8 -*-
# Ekşi Duyuru Crawler - Test Başlatıcı Script
#
# Bu script, crawler modülünün tüm testlerini çalıştırmak için kullanılır.
# Farklı test senaryolarını destekler ve sonuçları raporlar.
#
# ÖZELLİKLER:
# - Otomatik test çalıştırma
# - Farklı test modları
# - Sonuç raporlama
# - Hata yakalama
# - Test temizliği
#
# Yazar: AI Assistant
# Tarih: 2024

# Script bilgileri
SCRIPT_NAME="run_tests.sh"
SCRIPT_VERSION="1.0.0"
SCRIPT_AUTHOR="AI Assistant"
SCRIPT_DESCRIPTION="Crawler Test Başlatıcı"

# Renk kodları
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
WHITE='\033[1;37m'
NC='\033[0m' # No Color

# Konfigürasyon
TEST_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$TEST_DIR")"
PYTHON_CMD="python3"
TEST_CLIENT="test_crawler_client.py"
TEST_RESULTS_DIR="test_results"
LOG_FILE="test_run.log"

# Test modları
TEST_MODES=(
    "all"           # Tüm testler
    "quick"         # Hızlı test (sadece import ve oluşturma)
    "memory"        # Memory sistemi testleri
    "database"      # Veritabanı testleri
    "web"           # Web bağlantı testleri
    "compression"   # Sıkıştırma testleri
    "clean"         # Test temizliği
)

# Fonksiyonlar
print_header() {
    echo -e "${CYAN}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║                Ekşi Duyuru Crawler                          ║"
    echo "║                    Test Başlatıcı                           ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo -e "${WHITE}Versiyon:${NC} $SCRIPT_VERSION"
    echo -e "${WHITE}Yazar:${NC} $SCRIPT_AUTHOR"
    echo -e "${WHITE}Açıklama:${NC} $SCRIPT_DESCRIPTION"
    echo ""
}

print_usage() {
    echo -e "${YELLOW}Kullanım:${NC}"
    echo "  $0 [test_modu] [parametreler]"
    echo ""
    echo -e "${YELLOW}Test Modları:${NC}"
    echo "  all         - Tüm testleri çalıştır (varsayılan)"
    echo "  quick       - Hızlı test (sadece temel özellikler)"
    echo "  memory      - Memory sistemi testleri"
    echo "  database    - Veritabanı entegrasyon testleri"
    echo "  web         - Web bağlantı testleri"
    echo "  compression - Sıkıştırma sistemi testleri"
    echo "  clean       - Test dosyalarını temizle"
    echo "  help        - Bu yardım mesajını göster"
    echo ""
    echo -e "${YELLOW}Parametreler:${NC}"
    echo "  --verbose   - Detaylı çıktı"
    echo "  --no-clean  - Test sonrası temizlik yapma"
    echo "  --output    - Test sonuç dizini belirt"
    echo ""
    echo -e "${YELLOW}Örnekler:${NC}"
    echo "  $0                    # Tüm testler"
    echo "  $0 quick             # Hızlı test"
    echo "  $0 memory --verbose  # Memory testleri (detaylı)"
    echo "  $0 clean             # Test temizliği"
    echo ""
}

log_message() {
    local level="$1"
    local message="$2"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    
    # Konsola yazdır
    case $level in
        "INFO")
            echo -e "${GREEN}[$timestamp] INFO: $message${NC}"
            ;;
        "WARN")
            echo -e "${YELLOW}[$timestamp] WARN: $message${NC}"
            ;;
        "ERROR")
            echo -e "${RED}[$timestamp] ERROR: $message${NC}"
            ;;
        *)
            echo -e "${WHITE}[$timestamp] $level: $message${NC}"
            ;;
    esac
    
    # Log dosyasına yaz
    echo "[$timestamp] $level: $message" >> "$LOG_FILE"
}

check_requirements() {
    echo -e "${BLUE}🔍 Gereksinimler kontrol ediliyor...${NC}"
    
    # Python kontrolü
    if ! command -v $PYTHON_CMD &> /dev/null; then
        echo -e "${RED}❌ Python3 bulunamadı!${NC}"
        echo "Python3'ü yükleyin: https://python.org"
        return 1
    fi
    
    echo -e "${GREEN}✅ Python3 bulundu: $($PYTHON_CMD --version)${NC}"
    
    # Test client dosyası kontrolü
    if [ ! -f "$TEST_CLIENT" ]; then
        echo -e "${RED}❌ Test client dosyası bulunamadı: $TEST_CLIENT${NC}"
        return 1
    fi
    
    echo -e "${GREEN}✅ Test client dosyası bulundu${NC}"
    
    # Crawler script kontrolü
    if [ ! -f "$PROJECT_ROOT/crawl_eksiduyuru.py" ]; then
        echo -e "${RED}❌ Crawler script bulunamadı: $PROJECT_ROOT/crawl_eksiduyuru.py${NC}"
        return 1
    fi
    
    echo -e "${GREEN}✅ Crawler script bulundu${NC}"
    
    return 0
}

setup_test_environment() {
    echo -e "${BLUE}🔧 Test ortamı hazırlanıyor...${NC}"
    
    # Test sonuç dizinini oluştur
    if [ ! -d "$TEST_RESULTS_DIR" ]; then
        mkdir -p "$TEST_RESULTS_DIR"
        echo -e "${GREEN}✅ Test sonuç dizini oluşturuldu: $TEST_RESULTS_DIR${NC}"
    fi
    
    # Log dosyasını başlat
    echo "=== Crawler Test Log - $(date) ===" > "$LOG_FILE"
    log_message "INFO" "Test ortamı hazırlandı"
    
    # Python path'i ayarla
    export PYTHONPATH="$PROJECT_ROOT:$PYTHONPATH"
    echo -e "${GREEN}✅ Python path ayarlandı${NC}"
}

run_quick_tests() {
    echo -e "${BLUE}⚡ Hızlı testler başlatılıyor...${NC}"
    
    # Sadece temel testleri çalıştır
    $PYTHON_CMD -c "
import sys
sys.path.append('$PROJECT_ROOT')

try:
    from crawl_eksiduyuru import IncrementalCrawler, SQLiteManager
    print('✅ Modül import başarılı')
    
    # Basit crawler oluştur
    crawler = IncrementalCrawler()
    print('✅ Crawler oluşturma başarılı')
    
    # Memory istatistikleri
    stats = crawler.get_memory_stats()
    print(f'📊 Memory durumu: {stats}')
    
    print('🎉 Hızlı testler başarılı!')
    
except Exception as e:
    print(f'❌ Hızlı test hatası: {e}')
    sys.exit(1)
"
    
    local result=$?
    if [ $result -eq 0 ]; then
        log_message "INFO" "Hızlı testler başarılı"
        return 0
    else
        log_message "ERROR" "Hızlı testler başarısız"
        return 1
    fi
}

run_memory_tests() {
    echo -e "${BLUE}🧠 Memory sistemi testleri başlatılıyor...${NC}"
    
    # Memory testlerini çalıştır
    $PYTHON_CMD -c "
import sys
sys.path.append('$PROJECT_ROOT')

try:
    from crawl_eksiduyuru import IncrementalCrawler
    import os
    
    # Test memory dosyası
    test_memory = 'test_memory.json'
    
    # Crawler oluştur
    crawler = IncrementalCrawler(memory_file=test_memory)
    
    # Memory istatistikleri
    stats = crawler.get_memory_stats()
    print(f'📊 Memory istatistikleri: {stats}')
    
    # Memory'yi kaydet
    crawler.save_memory()
    
    # Dosya oluştu mu kontrol et
    if os.path.exists(test_memory):
        print('✅ Memory dosyası oluşturuldu')
        os.remove(test_memory)  # Temizlik
    else:
        print('❌ Memory dosyası oluşturulamadı')
        sys.exit(1)
    
    print('🎉 Memory testleri başarılı!')
    
except Exception as e:
    print(f'❌ Memory test hatası: {e}')
    sys.exit(1)
"
    
    local result=$?
    if [ $result -eq 0 ]; then
        log_message "INFO" "Memory testleri başarılı"
        return 0
    else
        log_message "ERROR" "Memory testleri başarısız"
        return 1
    fi
}

run_database_tests() {
    echo -e "${BLUE}🗄️ Veritabanı testleri başlatılıyor...${NC}"
    
    # Veritabanı testlerini çalıştır
    $PYTHON_CMD -c "
import sys
sys.path.append('$PROJECT_ROOT')

try:
    from crawl_eksiduyuru import SQLiteManager
    import os
    
    # Test veritabanı
    test_db = 'test_database.db'
    
    # SQLite manager oluştur
    db_manager = SQLiteManager(test_db)
    
    # Bağlantı kontrolü
    if db_manager.connection is None:
        print('❌ Veritabanı bağlantısı kurulamadı')
        sys.exit(1)
    
    print('✅ Veritabanı bağlantısı kuruldu')
    
    # Tabloları kontrol et
    cursor = db_manager.connection.cursor()
    cursor.execute('SELECT name FROM sqlite_master WHERE type=\"table\"')
    tables = [row[0] for row in cursor.fetchall()]
    
    required_tables = ['entries', 'answers']
    for table in required_tables:
        if table not in tables:
            print(f'❌ Gerekli tablo bulunamadı: {table}')
            sys.exit(1)
    
    print('✅ Gerekli tablolar mevcut')
    
    # Veritabanını kapat
    db_manager.close()
    
    # Temizlik
    if os.path.exists(test_db):
        os.remove(test_db)
    
    print('🎉 Veritabanı testleri başarılı!')
    
except Exception as e:
    print(f'❌ Veritabanı test hatası: {e}')
    sys.exit(1)
"
    
    local result=$?
    if [ $result -eq 0 ]; then
        log_message "INFO" "Veritabanı testleri başarılı"
        return 0
    else
        log_message "ERROR" "Veritabanı testleri başarısız"
        return 1
    fi
}

run_web_tests() {
    echo -e "${BLUE}🌐 Web bağlantı testleri başlatılıyor...${NC}"
    
    # Web testlerini çalıştır
    $PYTHON_CMD -c "
import sys
sys.path.append('$PROJECT_ROOT')

try:
    from crawl_eksiduyuru import BASE
    import requests
    from bs4 import BeautifulSoup
    
    print(f'🔗 Test edilen URL: {BASE_URL}')
    
    # Ana sayfaya bağlan
    response = requests.get(BASE_URL, timeout=10)
    
    if response.status_code == 200:
        print('✅ Ana sayfa bağlantısı başarılı')
    else:
        print(f'❌ Ana sayfa bağlantısı başarısız: {response.status_code}')
        sys.exit(1)
    
    # HTML içeriğini parse et
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Entry'leri bul
    entries = soup.find_all('div', class_='entry')
    
    if entries:
        print(f'✅ {len(entries)} adet entry bulundu')
    else:
        print('❌ Entry bulunamadı')
        sys.exit(1)
    
    print('🎉 Web testleri başarılı!')
    
except Exception as e:
    print(f'❌ Web test hatası: {e}')
    sys.exit(1)
"
    
    local result=$?
    if [ $result -eq 0 ]; then
        log_message "INFO" "Web testleri başarılı"
        return 0
    else
        log_message "ERROR" "Web testleri başarısız"
        return 1
    fi
}

run_compression_tests() {
    echo -e "${BLUE}🗜️ Sıkıştırma testleri başlatılıyor...${NC}"
    
    # Sıkıştırma testlerini çalıştır
    $PYTHON_CMD -c "
import sys
sys.path.append('$PROJECT_ROOT')

try:
    import json
    import gzip
    import os
    from datetime import datetime
    
    # Test verisi
    test_data = {
        'test': 'veri',
        'timestamp': datetime.now().isoformat(),
        'numbers': list(range(1000))
    }
    
    # Sıkıştırılmamış dosya
    uncompressed_file = 'test_uncompressed.json'
    with open(uncompressed_file, 'w', encoding='utf-8') as f:
        json.dump(test_data, f, ensure_ascii=False, indent=2)
    
    # Sıkıştırılmış dosya
    compressed_file = 'test_compressed.json.gz'
    with gzip.open(compressed_file, 'wt', encoding='utf-8') as f:
        json.dump(test_data, f, ensure_ascii=False, indent=2)
    
    # Boyutları karşılaştır
    uncompressed_size = os.path.getsize(uncompressed_file)
    compressed_size = os.path.getsize(compressed_file)
    
    print(f'📏 Sıkıştırılmamış boyut: {uncompressed_size} bytes')
    print(f'🗜️ Sıkıştırılmış boyut: {compressed_size} bytes')
    print(f'💾 Tasarruf: {((uncompressed_size - compressed_size) / uncompressed_size * 100):.1f}%')
    
    # Sıkıştırılmış dosyayı oku
    with gzip.open(compressed_file, 'rt', encoding='utf-8') as f:
        loaded_data = json.load(f)
    
    if loaded_data == test_data:
        print('✅ Sıkıştırma/çözme işlemi başarılı')
    else:
        print('❌ Sıkıştırma/çözme işlemi başarısız')
        sys.exit(1)
    
    # Temizlik
    for file in [uncompressed_file, compressed_file]:
        if os.path.exists(file):
            os.remove(file)
    
    print('🎉 Sıkıştırma testleri başarılı!')
    
except Exception as e:
    print(f'❌ Sıkıştırma test hatası: {e}')
    sys.exit(1)
"
    
    local result=$?
    if [ $result -eq 0 ]; then
        log_message "INFO" "Sıkıştırma testleri başarılı"
        return 0
    else
        log_message "ERROR" "Sıkıştırma testleri başarısız"
        return 1
    fi
}

run_all_tests() {
    echo -e "${BLUE}🚀 Tüm testler başlatılıyor...${NC}"
    
    # Test client'ını çalıştır
    if [ -f "$TEST_CLIENT" ]; then
        echo -e "${BLUE}📋 Test client çalıştırılıyor...${NC}"
        $PYTHON_CMD "$TEST_CLIENT"
        local result=$?
        
        if [ $result -eq 0 ]; then
            log_message "INFO" "Tüm testler başarılı"
            return 0
        else
            log_message "ERROR" "Bazı testler başarısız"
            return 1
        fi
    else
        echo -e "${YELLOW}⚠️ Test client bulunamadı, manuel testler çalıştırılıyor...${NC}"
        
        # Manuel testler
        run_quick_tests || return 1
        run_memory_tests || return 1
        run_database_tests || return 1
        run_web_tests || return 1
        run_compression_tests || return 1
        
        log_message "INFO" "Manuel testler tamamlandı"
        return 0
    fi
}

cleanup_tests() {
    echo -e "${BLUE}🧹 Test temizliği yapılıyor...${NC}"
    
    # Test dosyalarını temizle
    local test_files=(
        "test_memory.json"
        "test_memory.json.gz"
        "test_database.db"
        "test_uncompressed.json"
        "test_compressed.json.gz"
        "test_crawl_memory.json"
        "test.db"
    )
    
    local cleaned_count=0
    for file in "${test_files[@]}"; do
        if [ -f "$file" ]; then
            rm -f "$file"
            echo -e "${GREEN}🗑️ Temizlendi: $file${NC}"
            cleaned_count=$((cleaned_count + 1))
        fi
    done
    
    # Test sonuç dizinini temizle
    if [ -d "$TEST_RESULTS_DIR" ]; then
        rm -rf "$TEST_RESULTS_DIR"
        echo -e "${GREEN}🗑️ Test sonuç dizini temizlendi${NC}"
        cleaned_count=$((cleaned_count + 1))
    fi
    
    # Log dosyasını temizle
    if [ -f "$LOG_FILE" ]; then
        rm -f "$LOG_FILE"
        echo -e "${GREEN}🗑️ Log dosyası temizlendi${NC}"
        cleaned_count=$((cleaned_count + 1))
    fi
    
    if [ $cleaned_count -gt 0 ]; then
        echo -e "${GREEN}✅ $cleaned_count dosya/dizin temizlendi${NC}"
    else
        echo -e "${YELLOW}ℹ️ Temizlenecek dosya bulunamadı${NC}"
    fi
    
    log_message "INFO" "Test temizliği tamamlandı"
}

show_test_results() {
    echo -e "${BLUE}📊 Test sonuçları gösteriliyor...${NC}"
    
    if [ -d "$TEST_RESULTS_DIR" ]; then
        echo -e "${GREEN}📁 Test sonuç dizini: $TEST_RESULTS_DIR${NC}"
        ls -la "$TEST_RESULTS_DIR"
        
        # JSON sonuçları göster
        if [ -f "$TEST_RESULTS_DIR/test_results.json" ]; then
            echo -e "\n${BLUE}📄 Test sonuçları (JSON):${NC}"
            $PYTHON_CMD -c "
import json
with open('$TEST_RESULTS_DIR/test_results.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
    summary = data.get('summary', {})
    print(f'Toplam Test: {summary.get(\"total_tests\", 0)}')
    print(f'Başarılı: {summary.get(\"passed\", 0)}')
    print(f'Başarısız: {summary.get(\"failed\", 0)}')
    print(f'Atlanan: {summary.get(\"skipped\", 0)}')
"
        fi
        
        # HTML rapor varsa göster
        if [ -f "$TEST_RESULTS_DIR/test_report.html" ]; then
            echo -e "\n${BLUE}🌐 HTML rapor: $TEST_RESULTS_DIR/test_report.html${NC}"
        fi
    else
        echo -e "${YELLOW}⚠️ Test sonuç dizini bulunamadı${NC}"
    fi
}

# Ana script
main() {
    # Komut kontrolü
    if [ $# -eq 0 ]; then
        test_mode="all"
    else
        test_mode="$1"
    fi
    
    # Parametreleri işle
    local verbose=false
    local no_clean=false
    local custom_output=""
    
    shift
    while [[ $# -gt 0 ]]; do
        case $1 in
            --verbose)
                verbose=true
                shift
                ;;
            --no-clean)
                no_clean=true
                shift
                ;;
            --output)
                custom_output="$2"
                shift 2
                ;;
            *)
                shift
                ;;
        esac
    done
    
    # Özel çıktı dizini
    if [ -n "$custom_output" ]; then
        TEST_RESULTS_DIR="$custom_output"
    fi
    
    # Header göster
    print_header
    
    # Test modunu kontrol et
    case $test_mode in
        "all")
            echo -e "${BLUE}🎯 Test Modu: Tüm Testler${NC}"
            ;;
        "quick")
            echo -e "${BLUE}🎯 Test Modu: Hızlı Test${NC}"
            ;;
        "memory")
            echo -e "${BLUE}🎯 Test Modu: Memory Testleri${NC}"
            ;;
        "database")
            echo -e "${BLUE}🎯 Test Modu: Veritabanı Testleri${NC}"
            ;;
        "web")
            echo -e "${BLUE}🎯 Test Modu: Web Testleri${NC}"
            ;;
        "compression")
            echo -e "${BLUE}🎯 Test Modu: Sıkıştırma Testleri${NC}"
            ;;
        "clean")
            echo -e "${BLUE}🎯 Test Modu: Temizlik${NC}"
            cleanup_tests
            return 0
            ;;
        "help"|"--help"|"-h")
            print_usage
            return 0
            ;;
        *)
            echo -e "${RED}❌ Geçersiz test modu: $test_mode${NC}"
            echo ""
            print_usage
            return 1
            ;;
    esac
    
    # Gereksinimleri kontrol et
    if ! check_requirements; then
        echo -e "${RED}❌ Gereksinimler karşılanamadı${NC}"
        return 1
    fi
    
    # Test ortamını hazırla
    setup_test_environment
    
    # Testleri çalıştır
    local test_result=0
    case $test_mode in
        "all")
            run_all_tests
            test_result=$?
            ;;
        "quick")
            run_quick_tests
            test_result=$?
            ;;
        "memory")
            run_memory_tests
            test_result=$?
            ;;
        "database")
            run_database_tests
            test_result=$?
            ;;
        "web")
            run_web_tests
            test_result=$?
            ;;
        "compression")
            run_compression_tests
            test_result=$?
            ;;
    esac
    
    # Test sonuçlarını göster
    show_test_results
    
    # Temizlik (eğer --no-clean belirtilmemişse)
    if [ "$no_clean" = false ]; then
        echo -e "\n${BLUE}🧹 Test sonrası temizlik yapılıyor...${NC}"
        cleanup_tests
    fi
    
    # Sonuç
    if [ $test_result -eq 0 ]; then
        echo -e "\n🎉 Tüm testler başarıyla tamamlandı!"
        log_message "INFO" "Test süreci başarıyla tamamlandı"
        return 0
    else
        echo -e "\n⚠️ Bazı testler başarısız!"
        log_message "ERROR" "Test süreci başarısız"
        return 1
    fi
}

# Script başlatıldığında
if [ "${BASH_SOURCE[0]}" = "${0}" ]; then
    main "$@"
fi
