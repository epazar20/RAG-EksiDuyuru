# -*- coding: utf-8 -*-
"""
Ekşi Duyuru Crawler Modülü

Bu modül, eksiduyuru.com sitesinden veri toplamak için gerekli fonksiyonları içerir.
"""

__version__ = "2.0.0"
__author__ = "AI Assistant"
__description__ = "Ekşi Duyuru Web Crawler"

try:
    from .crawl_eksiduyuru import crawl, IncrementalCrawler, SQLiteManager
    __all__ = ['crawl', 'IncrementalCrawler', 'SQLiteManager']
    MODULE_AVAILABLE = True
except ImportError as e:
    MODULE_AVAILABLE = False
    __all__ = []
    print(f"⚠️ Crawler modülü import edilemedi: {e}")

MODULE_INFO = {
    "name": "crawler",
    "version": __version__,
    "description": __description__,
    "author": __author__,
    "available": MODULE_AVAILABLE,
    "main_function": "crawl",
    "classes": ["IncrementalCrawler", "SQLiteManager"]
}

def get_module_info():
    """Modül bilgilerini döndür"""
    return MODULE_INFO

def is_available():
    """Modülün kullanılabilir olup olmadığını kontrol et"""
    return MODULE_AVAILABLE

# Fallback fonksiyonlar
def crawl(*args, **kwargs):
    """Fallback crawl fonksiyonu"""
    if not MODULE_AVAILABLE:
        raise ImportError("Crawler modülü kullanılamıyor")
    from .crawl_eksiduyuru import crawl as _crawl
    return _crawl(*args, **kwargs)

def get_crawler_class():
    """Crawler sınıfını döndür"""
    if not MODULE_AVAILABLE:
        raise ImportError("Crawler modülü kullanılamıyor")
    from .crawl_eksiduyuru import IncrementalCrawler
    return IncrementalCrawler
