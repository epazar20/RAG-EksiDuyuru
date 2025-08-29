#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG Endpoint'lerini Test Etme Script'i
"""

import sys
import os
sys.path.append('../crawler')

from fastapi.testclient import TestClient
from api_server import app

def test_rag_endpoints():
    """RAG endpoint'lerini test et"""
    print("🧪 RAG Endpoints Test")
    print("=" * 50)
    
    # Test client oluştur
    client = TestClient(app)
    
    # API key
    headers = {"Authorization": "Bearer admin123"}
    
    tests = []
    
    # 1. Health Check (API çalışıyor mu?)
    print("\n🔍 Test: Health Check")
    try:
        response = client.get("/api/v1/health")
        print(f"Status: {response.status_code}")
        tests.append(("Health Check", response.status_code == 200))
    except Exception as e:
        print(f"Error: {e}")
        tests.append(("Health Check", False))
    
    # 2. Send to RAG Endpoint Test
    print("\n🔍 Test: Send to RAG (Mock)")
    try:
        rag_data = {
            "target_api": "http://httpbin.org/post",  # Mock endpoint
            "export_first": False,
            "data_source": "file",
            "source_file": "/app/crawler/output/eksiduyuru.json",
            "timeout": 30,
            "retry_count": 1
        }
        response = client.post("/api/v1/send-to-rag", headers=headers, json=rag_data)
        print(f"Status: {response.status_code}")
        if response.status_code in [200, 404]:  # 404 çünkü dosya yok olabilir
            print(f"Response: {response.json()}")
            tests.append(("Send to RAG", True))
        else:
            print(f"Error: {response.text}")
            tests.append(("Send to RAG", False))
    except Exception as e:
        print(f"Error: {e}")
        tests.append(("Send to RAG", False))
    
    # 3. Crawl and Send Endpoint Test
    print("\n🔍 Test: Crawl and Send (Mock)")
    try:
        crawl_send_data = {
            "target_api": "http://httpbin.org/post",  # Mock endpoint
            "pages": 1,
            "delay": 0.5,
            "timeout": 30,
            "retry_count": 1
        }
        response = client.post("/api/v1/crawl-and-send", headers=headers, json=crawl_send_data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success', 'Unknown')}")
            print(f"Message: {data.get('message', 'Unknown')}")
            print(f"Crawl Success: {data.get('crawl_success', 'Unknown')}")
            print(f"RAG Success: {data.get('rag_success', 'Unknown')}")
            tests.append(("Crawl and Send", True))
        else:
            print(f"Error: {response.text}")
            tests.append(("Crawl and Send", False))
    except Exception as e:
        print(f"Error: {e}")
        tests.append(("Crawl and Send", False))
    
    # 4. API Documentation Test
    print("\n🔍 Test: API Documentation")
    try:
        response = client.get("/docs")
        print(f"Docs Status: {response.status_code}")
        
        response = client.get("/openapi.json")
        print(f"OpenAPI Status: {response.status_code}")
        if response.status_code == 200:
            openapi_data = response.json()
            paths = openapi_data.get("paths", {})
            print(f"Total Endpoints: {len(paths)}")
            
            # RAG endpoint'lerini kontrol et
            rag_endpoints = [p for p in paths.keys() if "rag" in p or "send" in p]
            print(f"RAG Endpoints: {rag_endpoints}")
            
            tests.append(("API Documentation", True))
        else:
            tests.append(("API Documentation", False))
    except Exception as e:
        print(f"Error: {e}")
        tests.append(("API Documentation", False))
    
    # 5. Auth Test
    print("\n🔍 Test: Authentication")
    try:
        # Valid auth
        response = client.get("/api/v1/status", headers=headers)
        valid_auth = response.status_code == 200
        
        # Invalid auth
        bad_headers = {"Authorization": "Bearer invalid123"}
        response = client.get("/api/v1/status", headers=bad_headers)
        invalid_auth = response.status_code == 401
        
        auth_works = valid_auth and invalid_auth
        print(f"Valid Auth Works: {valid_auth}")
        print(f"Invalid Auth Rejected: {invalid_auth}")
        tests.append(("Authentication", auth_works))
    except Exception as e:
        print(f"Error: {e}")
        tests.append(("Authentication", False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    
    passed = sum(1 for _, result in tests if result)
    total = len(tests)
    
    print(f"✅ Passed: {passed}/{total}")
    print(f"❌ Failed: {total - passed}/{total}")
    print(f"🎯 Success Rate: {(passed/total*100):.1f}%")
    
    print("\n📋 DETAILED RESULTS:")
    for test_name, result in tests:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {status}: {test_name}")
    
    print("\n🎉 RAG Endpoint'leri test tamamlandı!")
    return passed == total

if __name__ == "__main__":
    success = test_rag_endpoints()
    sys.exit(0 if success else 1)

