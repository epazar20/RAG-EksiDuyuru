package com.acme.kb;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * RAG-EksiDuyuru Knowledge Base Uygulaması Ana Sınıfı
 * 
 * Bu sınıf, Spring Boot uygulamasının giriş noktasıdır. RAG (Retrieval-Augmented Generation)
 * sistemi için geliştirilmiş bir knowledge base (bilgi tabanı) uygulamasını başlatır.
 * 
 * TEMEL ÖZELLİKLER:
 * - @SpringBootApplication: Spring Boot'un auto-configuration, component scanning ve 
 *   configuration özelliklerini otomatik olarak etkinleştirir
 * - Web server (Tomcat) başlatır ve REST API endpoint'lerini dinlemeye başlar
 * - Dependency injection container'ını kurar ve bean'leri yönetir
 * - Application context'i oluşturur ve tüm Spring bileşenlerini hazırlar
 * 
 * RAG SİSTEMİNDEKİ ROLÜ:
 * - EksiDuyuru'dan gelen JSON verilerini alır ve işler
 * - Metinleri Ollama modeli ile vector embedding'lere dönüştürür  
 * - Qdrant vector database'ine veri yazar ve sorgular
 * - Kullanıcı sorularına benzer dokümanları bulur ve AI ile cevap üretir
 * 
 * @author AI Assistant
 * @version 1.0.0
 * @since 2024
 */
@SpringBootApplication
public class KbApplication {
  
  /**
   * Uygulamanın ana metodu - JVM tarafından çağrılır
   * 
   * Spring Boot uygulamasını başlatır ve embedded Tomcat server'ı çalıştırır.
   * Varsayılan olarak 8080 portunda dinlemeye başlar (application.yaml'da değiştirilebilir).
   * 
   * BAŞLATMA SÜRECİ:
   * 1. Spring Application Context oluşturulur
   * 2. Auto-configuration çalışır (WebMVC, Jackson, vs.)
   * 3. Component scanning yapılır (@Controller, @Service, @Component'ler bulunur)
   * 4. Bean'ler instantiate edilir ve dependency injection gerçekleşir
   * 5. Web server başlatılır ve endpoint'ler hazır hale gelir
   * 6. External service bağlantıları kurulur (Qdrant, Ollama)
   * 
   * @param args Komut satırı argümanları (--spring.profiles.active=prod gibi)
   */
  public static void main(String[] args) {
    SpringApplication.run(KbApplication.class, args);
  }
}
