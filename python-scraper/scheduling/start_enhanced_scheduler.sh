#!/bin/bash
# -*- coding: utf-8 -*-
"""
Enhanced Scheduler Başlatma Script'i

Bu script, yeni enhanced scheduler'ı başlatmak ve yönetmek için kullanılır.
Konfigürasyon dosyası ile esnek ayarlama imkanı sunar.

Kullanım:
    ./start_enhanced_scheduler.sh [start|stop|restart|status|config]

Yazar: AI Assistant
Tarih: 2024
"""

# Renk kodları
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Script dizini
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCHEDULER_SCRIPT="$SCRIPT_DIR/enhanced_scheduler.py"
CONFIG_FILE="$SCRIPT_DIR/scheduler_config.properties"
PID_FILE="$SCRIPT_DIR/enhanced_scheduler.pid"
LOG_DIR="$SCRIPT_DIR/logs"

# Utility fonksiyonlar
print_header() {
    echo -e "\n${BLUE}================================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}================================================${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo -e "${CYAN}ℹ️  $1${NC}"
}

# Python ve bağımlılık kontrolü
check_dependencies() {
    print_info "Bağımlılıklar kontrol ediliyor..."
    
    # Python kontrolü
    if ! command -v python3 &> /dev/null; then
        print_error "Python3 bulunamadı!"
        exit 1
    fi
    
    # Gerekli paketleri kontrol et
    python3 -c "
import sys
packages = ['schedule', 'requests', 'configparser']
missing = []
for pkg in packages:
    try:
        __import__(pkg)
    except ImportError:
        missing.append(pkg)

if missing:
    print('❌ Eksik paketler:', ', '.join(missing))
    print('💡 Kurulum: pip3 install ' + ' '.join(missing))
    sys.exit(1)
else:
    print('✅ Tüm paketler mevcut')
" || exit 1
}

# Konfigürasyon dosyası kontrolü
check_config() {
    if [ ! -f "$CONFIG_FILE" ]; then
        print_error "Konfigürasyon dosyası bulunamadı: $CONFIG_FILE"
        print_info "Önce konfigürasyon dosyasını oluşturun"
        exit 1
    fi
    print_success "Konfigürasyon dosyası mevcut: $CONFIG_FILE"
}

# Log dizini oluştur
setup_logs() {
    mkdir -p "$LOG_DIR"
    print_success "Log dizini hazır: $LOG_DIR"
}

# Scheduler durumunu kontrol et
get_scheduler_status() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if kill -0 "$PID" 2>/dev/null; then
            return 0  # Çalışıyor
        else
            rm -f "$PID_FILE"  # Eski PID dosyasını temizle
            return 1  # Çalışmıyor
        fi
    else
        return 1  # Çalışmıyor
    fi
}

# Scheduler'ı başlat
start_scheduler() {
    print_header "🚀 Enhanced Scheduler Başlatılıyor"
    
    # Zaten çalışıyor mu kontrol et
    if get_scheduler_status; then
        PID=$(cat "$PID_FILE")
        print_warning "Scheduler zaten çalışıyor (PID: $PID)"
        return 0
    fi
    
    # Bağımlılıkları kontrol et
    check_dependencies
    check_config
    setup_logs
    
    # Scheduler'ı başlat
    print_info "Enhanced Scheduler başlatılıyor..."
    
    cd "$SCRIPT_DIR"
    nohup python3 "$SCHEDULER_SCRIPT" > "$LOG_DIR/scheduler_output.log" 2>&1 &
    PID=$!
    echo $PID > "$PID_FILE"
    
    # Başlatma kontrolü
    sleep 3
    if kill -0 "$PID" 2>/dev/null; then
        print_success "Enhanced Scheduler başarıyla başlatıldı (PID: $PID)"
        print_info "Log dosyası: $LOG_DIR/enhanced_scheduler.log"
        print_info "Output: $LOG_DIR/scheduler_output.log"
        print_info "Durumu kontrol etmek için: $0 status"
    else
        print_error "Enhanced Scheduler başlatılamadı"
        rm -f "$PID_FILE"
        exit 1
    fi
}

# Scheduler'ı durdur
stop_scheduler() {
    print_header "🛑 Enhanced Scheduler Durduruluyor"
    
    if get_scheduler_status; then
        PID=$(cat "$PID_FILE")
        print_info "Scheduler durduruluyor (PID: $PID)..."
        
        # SIGTERM gönder
        kill -TERM "$PID" 2>/dev/null
        
        # 10 saniye bekle
        for i in {1..10}; do
            if ! kill -0 "$PID" 2>/dev/null; then
                break
            fi
            sleep 1
        done
        
        # Hala çalışıyorsa SIGKILL gönder
        if kill -0 "$PID" 2>/dev/null; then
            print_warning "Graceful shutdown başarısız, zorla kapatılıyor..."
            kill -KILL "$PID" 2>/dev/null
        fi
        
        rm -f "$PID_FILE"
        print_success "Enhanced Scheduler durduruldu"
    else
        print_warning "Enhanced Scheduler zaten durmuş durumda"
    fi
}

# Scheduler'ı yeniden başlat
restart_scheduler() {
    print_header "🔄 Enhanced Scheduler Yeniden Başlatılıyor"
    stop_scheduler
    sleep 2
    start_scheduler
}

# Scheduler durumunu göster
show_status() {
    print_header "📊 Enhanced Scheduler Durumu"
    
    # Temel durum
    if get_scheduler_status; then
        PID=$(cat "$PID_FILE")
        print_success "Scheduler çalışıyor (PID: $PID)"
        
        # Process bilgileri
        if command -v ps &> /dev/null; then
            echo -e "\n${CYAN}📋 Process Bilgileri:${NC}"
            ps -p "$PID" -o pid,ppid,user,etime,pcpu,pmem,cmd 2>/dev/null || echo "Process bilgileri alınamadı"
        fi
        
        # Log dosyası durumu
        echo -e "\n${CYAN}📝 Log Dosyaları:${NC}"
        if [ -f "$LOG_DIR/enhanced_scheduler.log" ]; then
            LOG_SIZE=$(du -h "$LOG_DIR/enhanced_scheduler.log" | cut -f1)
            LOG_LINES=$(wc -l < "$LOG_DIR/enhanced_scheduler.log" 2>/dev/null || echo "?")
            echo "   📄 enhanced_scheduler.log: $LOG_SIZE ($LOG_LINES satır)"
        fi
        
        if [ -f "$LOG_DIR/scheduler_output.log" ]; then
            OUT_SIZE=$(du -h "$LOG_DIR/scheduler_output.log" | cut -f1)
            OUT_LINES=$(wc -l < "$LOG_DIR/scheduler_output.log" 2>/dev/null || echo "?")
            echo "   📄 scheduler_output.log: $OUT_SIZE ($OUT_LINES satır)"
        fi
        
        # Son log satırları
        echo -e "\n${CYAN}📝 Son Log Mesajları:${NC}"
        if [ -f "$LOG_DIR/enhanced_scheduler.log" ]; then
            tail -5 "$LOG_DIR/enhanced_scheduler.log" | sed 's/^/   /'
        else
            echo "   Log dosyası bulunamadı"
        fi
        
    else
        print_error "Scheduler çalışmıyor"
    fi
    
    # Konfigürasyon bilgileri
    echo -e "\n${CYAN}⚙️ Konfigürasyon:${NC}"
    if [ -f "$CONFIG_FILE" ]; then
        echo "   📁 Config dosyası: $CONFIG_FILE"
        
        # API ayarları
        if command -v grep &> /dev/null; then
            API_URL=$(grep "^api.base_url" "$CONFIG_FILE" 2>/dev/null | cut -d'=' -f2 || echo "N/A")
            RAG_URL=$(grep "^rag.target_api" "$CONFIG_FILE" 2>/dev/null | cut -d'=' -f2 || echo "N/A")
            echo "   🔗 API URL: $API_URL"
            echo "   🎯 RAG URL: $RAG_URL"
            
            # Aktif job'ları göster
            echo -e "\n${CYAN}📅 Aktif Job'lar:${NC}"
            for job in daily weekly test custom1 custom2; do
                if grep -q "^${job}.enabled=true" "$CONFIG_FILE" 2>/dev/null; then
                    SCHEDULE=$(grep "^${job}.schedule" "$CONFIG_FILE" 2>/dev/null | cut -d'=' -f2 || echo "N/A")
                    PAGES=$(grep "^${job}.pages" "$CONFIG_FILE" 2>/dev/null | cut -d'=' -f2 || echo "N/A")
                    echo "   ✅ $job: $SCHEDULE (${PAGES} sayfa)"
                fi
            done
        fi
    else
        echo "   ❌ Konfigürasyon dosyası bulunamadı"
    fi
}

# Konfigürasyon dosyasını düzenle
edit_config() {
    print_header "⚙️ Konfigürasyon Düzenleme"
    
    if [ ! -f "$CONFIG_FILE" ]; then
        print_error "Konfigürasyon dosyası bulunamadı: $CONFIG_FILE"
        exit 1
    fi
    
    # Editör seç
    if [ -n "$EDITOR" ]; then
        SELECTED_EDITOR="$EDITOR"
    elif command -v nano &> /dev/null; then
        SELECTED_EDITOR="nano"
    elif command -v vim &> /dev/null; then
        SELECTED_EDITOR="vim"
    elif command -v vi &> /dev/null; then
        SELECTED_EDITOR="vi"
    else
        print_error "Hiçbir editör bulunamadı"
        print_info "Dosyayı manuel olarak düzenleyin: $CONFIG_FILE"
        exit 1
    fi
    
    print_info "Konfigürasyon dosyası açılıyor: $SELECTED_EDITOR"
    "$SELECTED_EDITOR" "$CONFIG_FILE"
    
    # Yeniden başlatma öner
    if get_scheduler_status; then
        echo ""
        read -p "Değişikliklerin etkili olması için scheduler'ı yeniden başlatmak ister misiniz? (y/N): " -n 1 -r
        echo ""
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            restart_scheduler
        else
            print_info "Değişiklikler bir sonraki yeniden başlatmada etkili olacak"
        fi
    fi
}

# Log dosyalarını göster
show_logs() {
    print_header "📝 Log Görüntüleme"
    
    echo "Hangi log dosyasını görüntülemek istiyorsunuz?"
    echo "1) Enhanced Scheduler Log"
    echo "2) Scheduler Output Log"
    echo "3) Her ikisi de"
    echo ""
    read -p "Seçiminiz (1-3): " choice
    
    case $choice in
        1)
            if [ -f "$LOG_DIR/enhanced_scheduler.log" ]; then
                print_info "Enhanced Scheduler Log (son 50 satır):"
                tail -50 "$LOG_DIR/enhanced_scheduler.log"
            else
                print_error "Log dosyası bulunamadı"
            fi
            ;;
        2)
            if [ -f "$LOG_DIR/scheduler_output.log" ]; then
                print_info "Scheduler Output Log (son 50 satır):"
                tail -50 "$LOG_DIR/scheduler_output.log"
            else
                print_error "Output log dosyası bulunamadı"
            fi
            ;;
        3)
            if [ -f "$LOG_DIR/enhanced_scheduler.log" ]; then
                print_info "Enhanced Scheduler Log (son 30 satır):"
                tail -30 "$LOG_DIR/enhanced_scheduler.log"
                echo ""
            fi
            if [ -f "$LOG_DIR/scheduler_output.log" ]; then
                print_info "Scheduler Output Log (son 30 satır):"
                tail -30 "$LOG_DIR/scheduler_output.log"
            fi
            ;;
        *)
            print_error "Geçersiz seçim"
            ;;
    esac
}

# Yardım mesajı
show_help() {
    echo -e "${PURPLE}🚀 Enhanced Scheduler Yönetim Script'i${NC}"
    echo ""
    echo -e "${CYAN}Kullanım:${NC}"
    echo "  $0 [komut]"
    echo ""
    echo -e "${CYAN}Komutlar:${NC}"
    echo "  start     - Scheduler'ı başlat"
    echo "  stop      - Scheduler'ı durdur"  
    echo "  restart   - Scheduler'ı yeniden başlat"
    echo "  status    - Scheduler durumunu göster"
    echo "  config    - Konfigürasyon dosyasını düzenle"
    echo "  logs      - Log dosyalarını görüntüle"
    echo "  help      - Bu yardım mesajını göster"
    echo ""
    echo -e "${CYAN}Örnekler:${NC}"
    echo "  $0 start                    # Scheduler'ı başlat"
    echo "  $0 status                   # Durumu kontrol et"
    echo "  $0 config                   # Ayarları düzenle"
    echo ""
    echo -e "${CYAN}Dosyalar:${NC}"
    echo "  Scheduler: $SCHEDULER_SCRIPT"
    echo "  Config:    $CONFIG_FILE"
    echo "  Logs:      $LOG_DIR/"
}

# Ana fonksiyon
main() {
    case "${1:-help}" in
        start)
            start_scheduler
            ;;
        stop)
            stop_scheduler
            ;;
        restart)
            restart_scheduler
            ;;
        status)
            show_status
            ;;
        config)
            edit_config
            ;;
        logs)
            show_logs
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            print_error "Bilinmeyen komut: $1"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

# Script'i çalıştır
main "$@"
