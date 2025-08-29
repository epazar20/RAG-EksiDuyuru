package com.acme.kb.config;

import lombok.Getter;
import lombok.Setter;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.reactive.function.client.WebClient;

/**
 * RAG Knowledge Base Uygulaması Ana Konfigürasyon Sınıfı
 * 
 * Bu sınıf, uygulamanın çalışması için gerekli tüm konfigürasyonları ve bean tanımlarını içerir.
 * Özellikle external service'ler (Ollama AI, Qdrant Vector DB) ile olan bağlantıları yönetir.
 * 
 * KONFİGÜRASYON ÖZELLİKLERİ:
 * - @Configuration: Bu sınıfın Spring konfigürasyon sınıfı olduğunu belirtir
 * - @ConfigurationProperties: application.yaml'daki "kb" prefix'li özellikleri otomatik map'ler
 * - @Getter @Setter: Lombok ile otomatik getter/setter oluşturur (clean code)
 * 
 * EXTERNAL SERVICE YÖNETİMİ:
 * - Ollama: LLM ve embedding model'lerini kullanmak için
 * - Qdrant: Vector similarity search ve storage için
 * - WebClient: Reactive HTTP client (async/non-blocking)
 * 
 * @author AI Assistant
 * @version 1.0.0
 * @since 2024
 */
@Configuration
@ConfigurationProperties(prefix = "kb")
@Getter @Setter
public class AppConfig {
  
  /** 
   * Ollama AI servisinin base URL'i (örn: http://localhost:11434)
   * Embedding generation ve LLM chat için kullanılır
   */
  private String ollamaUrl;
  
  /** 
   * Qdrant vector database'inin base URL'i (örn: http://localhost:6333)
   * Vector storage ve similarity search için kullanılır
   */
  private String qdrantUrl;
  
  /** 
   * Qdrant collection adı (vector'ların saklandığı koleksiyon)
   * Varsayılan: "kb_chunks" 
   */
  private String collection;
  
  /** 
   * RAG sorgularında döndürülecek maksimum benzer doküman sayısı
   * Yüksek değer: Daha kapsamlı context, ama daha fazla token
   * Düşük değer: Hızlı yanıt, ama sınırlı context
   */
  private Integer topK;
  
  /** 
   * Text chunking işleminde her chunk'ın maksimum karakter sayısı
   * Optimal değer: 500-1500 karakter (model'e ve domain'e göre değişir)
   */
  private Integer chunkSizeChars;
  
  /** 
   * Chunk'lar arası örtüşme karakter sayısı
   * Semantic continuity sağlamak için chunk'lar arası bağlamı korur
   */
  private Integer chunkOverlapChars;
  
  /** 
   * LLM provider seçimi: "ollama" veya "external"
   * RAG cevap generation için hangi LLM'in kullanılacağını belirler
   */
  private String llmProvider;
  
  /** 
   * Ollama-specific configuration (llmProvider=ollama iken aktif)
   */
  private OllamaConfig ollama;
  
  /** 
   * External AI provider configuration (llmProvider=external iken aktif) 
   */
  private ExternalAIConfig externalAI;
  
  /**
   * Ollama LLM configuration nested class
   */
  @Getter @Setter
  public static class OllamaConfig {
    /** Ollama chat model adı (örn: llama3:8b) */
    private String chatModel;
    
    /** 
     * Embedding model adı (örn: nomic-embed-text, all-minilm)
     * Farklı modeller farklı boyutlarda vektörler üretir
     */
    private String embeddingModel;
    
    /** 
     * Embedding vector dimension boyutu
     * Model ile uyumlu olmalı:
     * - nomic-embed-text: 768
     * - all-minilm: 384
     * - mxbai-embed-large: 1024
     */
    private Integer embeddingDimension;
  }
  
  /**
   * External AI provider configuration nested class
   */
  @Getter @Setter  
  public static class ExternalAIConfig {
    /** External AI API endpoint URL */
    private String apiUrl;
    
    /** Model adı (örn: huggingface/deepseek/deepseek-v3-0324) */
    private String model;
    
    /** Maximum response token count */
    private Integer maxTokens;
    
    /** Temperature for creativity control */
    private Double temperature;
    
    /** Request timeout in milliseconds */
    private Integer timeoutMs;
  }

  /**
   * Ollama AI servisi için reactive WebClient bean'i oluşturur
   * 
   * REACTIVE PROGRAMLAMA:
   * - Non-blocking I/O kullanır (yüksek concurrency)
   * - Mono/Flux reactive types döner
   * - Async request processing sağlar
   * 
   * KULLANIM ALANLARI:
   * - Text embedding generation (/api/embed)
   * - LLM chat completion (/api/chat)
   * - Model yönetimi (pull, list vs.)
   * 
   * @return Ollama için konfigüreli WebClient instance
   */
  @Bean
  WebClient ollamaWebClient() {
    return WebClient.builder()
        .baseUrl(ollamaUrl) // Base URL set edilir, relative path'ler bu base'e eklenir
        .build();
  }

  /**
   * Qdrant vector database için reactive WebClient bean'i oluşturur
   * 
   * VECTOR DATABASE OPERATIONS:
   * - Collection management (create, delete, info)
   * - Point operations (upsert, search, delete)
   * - Similarity search queries
   * - Batch operations (performance optimization)
   * 
   * QDRANT API ÖZELLİKLERİ:
   * - REST API tabanlı
   * - JSON payload'lar
   * - Cosine/Euclidean distance metrics
   * - Filtering ve metadata support
   * 
   * @return Qdrant için konfigüreli WebClient instance
   */
  @Bean
  WebClient qdrantWebClient() {
    return WebClient.builder()
        .baseUrl(qdrantUrl) // Qdrant REST API base URL'i
        .build();
  }
}
