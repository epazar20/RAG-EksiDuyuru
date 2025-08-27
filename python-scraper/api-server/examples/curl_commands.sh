#!/bin/bash
# -*- coding: utf-8 -*-
"""
Ekşi Duyuru Crawler API - cURL Komut Örnekleri

Bu dosya, API'yi cURL ile test etmek için örnek komutlar içerir.

Kullanım:
    chmod +x curl_commands.sh
    ./curl_commands.sh

Yazar: AI Assistant
Tarih: 2024
"""

# ===== KONFİGÜRASYON =====
BASE_URL="http://localhost:8000"
ADMIN_KEY="admin123"
USER_KEY="user123"
READONLY_KEY="readonly123"

# Renk kodları
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ===== UTILITY FONKSİYONLAR =====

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

print_info() {
    echo -e "${YELLOW}ℹ️  $1${NC}"
}

# ===== TEST FONKSİYONLAR =====

test_health_check() {
    print_header "🏥 Health Check Test"
    
    echo "GET $BASE_URL/api/v1/health"
    response=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/v1/health")
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n -1)
    
    if [ "$http_code" -eq 200 ]; then
        print_success "Health check başarılı"
        echo "$body" | jq '.' 2>/dev/null || echo "$body"
    else
        print_error "Health check başarısız (HTTP $http_code)"
        echo "$body"
    fi
}

test_system_status() {
    print_header "📊 System Status Test"
    
    echo "GET $BASE_URL/api/v1/status"
    response=$(curl -s -w "\n%{http_code}" \
        -H "Authorization: Bearer $ADMIN_KEY" \
        "$BASE_URL/api/v1/status")
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n -1)
    
    if [ "$http_code" -eq 200 ]; then
        print_success "System status başarılı"
        echo "$body" | jq '.' 2>/dev/null || echo "$body"
    else
        print_error "System status başarısız (HTTP $http_code)"
        echo "$body"
    fi
}

test_start_crawl() {
    print_header "🕷️ Start Crawl Test"
    
    echo "POST $BASE_URL/api/v1/crawl"
    response=$(curl -s -w "\n%{http_code}" \
        -H "Authorization: Bearer $ADMIN_KEY" \
        -H "Content-Type: application/json" \
        -d '{
            "pages": 2,
            "delay": 0.5,
            "use_compression": true,
            "use_database": true,
            "memory_file": "crawl_memory.json",
            "db_path": "eksiduyuru.db"
        }' \
        "$BASE_URL/api/v1/crawl")
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n -1)
    
    if [ "$http_code" -eq 200 ]; then
        print_success "Crawl işlemi başlatıldı"
        echo "$body" | jq '.' 2>/dev/null || echo "$body"
        
        # Job ID'yi kaydet
        JOB_ID=$(echo "$body" | jq -r '.job_id' 2>/dev/null)
        if [ "$JOB_ID" != "null" ] && [ "$JOB_ID" != "" ]; then
            echo "JOB_ID=$JOB_ID" > /tmp/job_id.txt
            print_info "Job ID kaydedildi: $JOB_ID"
        fi
    else
        print_error "Crawl başlatma başarısız (HTTP $http_code)"
        echo "$body"
    fi
}

test_get_crawl_status() {
    print_header "📋 Get Crawl Status Test"
    
    # Job ID'yi oku
    if [ -f /tmp/job_id.txt ]; then
        source /tmp/job_id.txt
        if [ -n "$JOB_ID" ]; then
            echo "GET $BASE_URL/api/v1/crawl/$JOB_ID"
            response=$(curl -s -w "\n%{http_code}" \
                -H "Authorization: Bearer $ADMIN_KEY" \
                "$BASE_URL/api/v1/crawl/$JOB_ID")
            http_code=$(echo "$response" | tail -n1)
            body=$(echo "$response" | head -n -1)
            
            if [ "$http_code" -eq 200 ]; then
                print_success "Crawl status alındı"
                echo "$body" | jq '.' 2>/dev/null || echo "$body"
            else
                print_error "Crawl status alınamadı (HTTP $http_code)"
                echo "$body"
            fi
        else
            print_error "Job ID bulunamadı"
        fi
    else
        print_error "Job ID dosyası bulunamadı"
    fi
}

test_list_crawl_jobs() {
    print_header "📋 List Crawl Jobs Test"
    
    echo "GET $BASE_URL/api/v1/crawl"
    response=$(curl -s -w "\n%{http_code}" \
        -H "Authorization: Bearer $ADMIN_KEY" \
        "$BASE_URL/api/v1/crawl")
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n -1)
    
    if [ "$http_code" -eq 200 ]; then
        print_success "Crawl jobs listesi alındı"
        echo "$body" | jq '.' 2>/dev/null || echo "$body"
    else
        print_error "Crawl jobs listesi alınamadı (HTTP $http_code)"
        echo "$body"
    fi
}

test_get_statistics() {
    print_header "📈 Get Statistics Test"
    
    echo "GET $BASE_URL/api/v1/stats"
    response=$(curl -s -w "\n%{http_code}" \
        -H "Authorization: Bearer $ADMIN_KEY" \
        "$BASE_URL/api/v1/stats")
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n -1)
    
    if [ "$http_code" -eq 200 ]; then
        print_success "Statistics alındı"
        echo "$body" | jq '.' 2>/dev/null || echo "$body"
    else
        print_error "Statistics alınamadı (HTTP $http_code)"
        echo "$body"
    fi
}

test_export_data() {
    print_header "📤 Export Data Test"
    
    timestamp=$(date +"%Y%m%d_%H%M%S")
    
    echo "POST $BASE_URL/api/v1/export"
    response=$(curl -s -w "\n%{http_code}" \
        -H "Authorization: Bearer $ADMIN_KEY" \
        -H "Content-Type: application/json" \
        -d "{
            \"output_file\": \"export_${timestamp}.json\",
            \"use_compression\": false,
            \"format\": \"json\"
        }" \
        "$BASE_URL/api/v1/export")
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n -1)
    
    if [ "$http_code" -eq 200 ]; then
        print_success "Data export başarılı"
        echo "$body" | jq '.' 2>/dev/null || echo "$body"
    else
        print_error "Data export başarısız (HTTP $http_code)"
        echo "$body"
    fi
}

test_export_compressed() {
    print_header "🗜️ Export Compressed Data Test"
    
    timestamp=$(date +"%Y%m%d_%H%M%S")
    
    echo "POST $BASE_URL/api/v1/export"
    response=$(curl -s -w "\n%{http_code}" \
        -H "Authorization: Bearer $ADMIN_KEY" \
        -H "Content-Type: application/json" \
        -d "{
            \"output_file\": \"export_compressed_${timestamp}.json\",
            \"use_compression\": true,
            \"format\": \"json\"
        }" \
        "$BASE_URL/api/v1/export")
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n -1)
    
    if [ "$http_code" -eq 200 ]; then
        print_success "Compressed data export başarılı"
        echo "$body" | jq '.' 2>/dev/null || echo "$body"
    else
        print_error "Compressed data export başarısız (HTTP $http_code)"
        echo "$body"
    fi
}

test_get_logs() {
    print_header "📝 Get Logs Test"
    
    echo "GET $BASE_URL/api/v1/logs?lines=20"
    response=$(curl -s -w "\n%{http_code}" \
        -H "Authorization: Bearer $ADMIN_KEY" \
        "$BASE_URL/api/v1/logs?lines=20")
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n -1)
    
    if [ "$http_code" -eq 200 ]; then
        print_success "Logs alındı"
        echo "$body" | jq '.' 2>/dev/null || echo "$body"
    else
        print_error "Logs alınamadı (HTTP $http_code)"
        echo "$body"
    fi
}

test_authentication() {
    print_header "🔐 Authentication Tests"
    
    # Test 1: Geçersiz API key
    print_info "Test 1: Geçersiz API key"
    response=$(curl -s -w "\n%{http_code}" \
        -H "Authorization: Bearer invalid_key" \
        "$BASE_URL/api/v1/status")
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n -1)
    
    if [ "$http_code" -eq 401 ]; then
        print_success "Geçersiz API key testi başarılı (401)"
    else
        print_error "Geçersiz API key testi başarısız (HTTP $http_code)"
    fi
    echo "$body"
    
    # Test 2: API key olmadan
    print_info "Test 2: API key olmadan"
    response=$(curl -s -w "\n%{http_code}" \
        "$BASE_URL/api/v1/status")
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n -1)
    
    if [ "$http_code" -eq 403 ]; then
        print_success "API key olmadan testi başarılı (403)"
    else
        print_error "API key olmadan testi başarısız (HTTP $http_code)"
    fi
    echo "$body"
    
    # Test 3: Farklı API key'ler
    print_info "Test 3: User API key"
    response=$(curl -s -w "\n%{http_code}" \
        -H "Authorization: Bearer $USER_KEY" \
        "$BASE_URL/api/v1/status")
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n -1)
    
    if [ "$http_code" -eq 200 ]; then
        print_success "User API key testi başarılı"
    else
        print_error "User API key testi başarısız (HTTP $http_code)"
    fi
    echo "$body"
}

test_cancel_job() {
    print_header "⏹️ Cancel Job Test"
    
    # Job ID'yi oku
    if [ -f /tmp/job_id.txt ]; then
        source /tmp/job_id.txt
        if [ -n "$JOB_ID" ]; then
            echo "DELETE $BASE_URL/api/v1/crawl/$JOB_ID"
            response=$(curl -s -w "\n%{http_code}" \
                -H "Authorization: Bearer $ADMIN_KEY" \
                -X DELETE \
                "$BASE_URL/api/v1/crawl/$JOB_ID")
            http_code=$(echo "$response" | tail -n1)
            body=$(echo "$response" | head -n -1)
            
            if [ "$http_code" -eq 200 ]; then
                print_success "Job iptal edildi"
                echo "$body" | jq '.' 2>/dev/null || echo "$body"
            else
                print_error "Job iptal edilemedi (HTTP $http_code)"
                echo "$body"
            fi
        else
            print_error "Job ID bulunamadı"
        fi
    else
        print_error "Job ID dosyası bulunamadı"
    fi
}

# ===== ANA FONKSİYON =====

main() {
    echo "🚀 Ekşi Duyuru Crawler API - cURL Test Komutları"
    echo "=================================================="
    echo "Base URL: $BASE_URL"
    echo "Admin Key: $ADMIN_KEY"
    echo "=================================================="
    
    # API'nin çalıştığını kontrol et
    print_info "API server'ın çalıştığını kontrol ediliyor..."
    if ! curl -s "$BASE_URL/api/v1/health" > /dev/null; then
        print_error "API server çalışmıyor! Lütfen önce API server'ı başlatın:"
        echo "python api_server.py"
        exit 1
    fi
    print_success "API server çalışıyor"
    
    # Testleri çalıştır
    test_health_check
    test_system_status
    test_start_crawl
    test_get_crawl_status
    test_list_crawl_jobs
    test_get_statistics
    test_export_data
    test_export_compressed
    test_get_logs
    test_authentication
    
    # Job iptal testi (isteğe bağlı)
    echo -e "\n${YELLOW}Job iptal testi yapmak istiyor musunuz? (y/n)${NC}"
    read -r response
    if [[ "$response" =~ ^[Yy]$ ]]; then
        test_cancel_job
    fi
    
    # Temizlik
    rm -f /tmp/job_id.txt
    
    print_header "✅ Tüm testler tamamlandı!"
    echo "API dokümantasyonu: $BASE_URL/docs"
    echo "ReDoc: $BASE_URL/redoc"
}

# ===== SCRIPT BAŞLATMA =====

# jq kurulu mu kontrol et
if ! command -v jq &> /dev/null; then
    print_error "jq kurulu değil. JSON formatlaması için jq gerekli."
    print_info "Kurulum:"
    echo "  macOS: brew install jq"
    echo "  Ubuntu: sudo apt-get install jq"
    echo "  CentOS: sudo yum install jq"
    echo ""
    print_info "jq olmadan da testler çalışır ama JSON formatlaması olmaz."
    echo ""
fi

# Script'i çalıştır
main "$@"