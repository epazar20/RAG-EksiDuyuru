# -*- coding: utf-8 -*-
"""
Ekşi Duyuru API Server Modülü

Bu modül, crawler'ı uzaktan kontrol etmek için REST API sağlar.
"""

__version__ = "1.0.0"
__author__ = "AI Assistant"
__description__ = "Ekşi Duyuru REST API Server"

try:
    from .api_server import app, start_crawl_job, get_system_status
    __all__ = ['app', 'start_crawl_job', 'get_system_status']
    MODULE_AVAILABLE = True
except ImportError as e:
    MODULE_AVAILABLE = False
    __all__ = []
    print(f"⚠️ API Server modülü import edilemedi: {e}")

MODULE_INFO = {
    "name": "api-server",
    "version": __version__,
    "description": __description__,
    "author": __author__,
    "available": MODULE_AVAILABLE,
    "main_class": "app",
    "functions": ["start_crawl_job", "get_system_status"]
}

def get_module_info():
    """Modül bilgilerini döndür"""
    return MODULE_INFO

def is_available():
    """Modülün kullanılabilir olup olmadığını kontrol et"""
    return MODULE_AVAILABLE

# Fallback fonksiyonlar
def get_app():
    """FastAPI app instance'ını döndür"""
    if not MODULE_AVAILABLE:
        raise ImportError("API Server modülü kullanılamıyor")
    from .api_server import app
    return app
