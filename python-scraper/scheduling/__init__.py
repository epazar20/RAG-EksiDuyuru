# -*- coding: utf-8 -*-
"""
Ekşi Duyuru Scheduling Modülü

Bu modül, crawler'ı otomatik olarak zamanlanmış görevler olarak çalıştırır.
"""

__version__ = "2.0.0"
__author__ = "AI Assistant"
__description__ = "Ekşi Duyuru Scheduler"

try:
    from .simple_scheduler import SimpleScheduler
    from .scheduler_manager import SchedulerManager
    __all__ = ['SimpleScheduler', 'SchedulerManager']
    MODULE_AVAILABLE = True
except ImportError as e:
    MODULE_AVAILABLE = False
    __all__ = []
    print(f"⚠️ Scheduling modülü import edilemedi: {e}")

MODULE_INFO = {
    "name": "scheduling",
    "version": __version__,
    "description": __description__,
    "author": __author__,
    "available": MODULE_AVAILABLE,
    "main_classes": ["SimpleScheduler", "SchedulerManager"],
    "scripts": ["start_scheduler.sh"]
}

def get_module_info():
    """Modül bilgilerini döndür"""
    return MODULE_INFO

def is_available():
    """Modülün kullanılabilir olup olmadığını kontrol et"""
    return MODULE_AVAILABLE

# Fallback fonksiyonlar
def get_scheduler():
    """Scheduler instance'ını döndür"""
    if not MODULE_AVAILABLE:
        raise ImportError("Scheduling modülü kullanılamıyor")
    from .simple_scheduler import SimpleScheduler
    return SimpleScheduler()

def get_manager():
    """Scheduler manager instance'ını döndür"""
    if not MODULE_AVAILABLE:
        raise ImportError("Scheduling modülü kullanılamıyor")
    from .scheduler_manager import SchedulerManager
    return SchedulerManager()
