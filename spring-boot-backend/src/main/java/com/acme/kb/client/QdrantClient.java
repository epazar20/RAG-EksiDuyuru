package com.acme.kb.client;

import com.acme.kb.config.AppConfig;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import com.fasterxml.jackson.databind.node.ObjectNode;
import jakarta.annotation.PostConstruct;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.util.*;

/**
 * Qdrant Vector Database Integration Client
 * 
 * Bu client, Qdrant vector database ile entegrasyon sağlar. Qdrant, yüksek performanslı
 * vector similarity search ve storage için tasarlanmış bir açık kaynak veritabanıdır.
 * RAG sistemimizin storage ve retrieval backbone'unu oluşturur.
 * 
 * QDRANT VECTOR DATABASE:
 * - High-performance vector search (ANN algorithms)
 * - Cosine/Euclidean distance metrics
 * - Metadata filtering capabilities  
 * - Horizontal scaling support
 * - CRUD operations for vectors
 * 
 * RAG WORKFLOW'DA ROLÜ:
 * 1. Document chunks → vector embeddings storage
 * 2. User questions → semantic search queries
 * 3. Similarity-based retrieval için foundation
 * 4. Metadata preservation (title, URL, text)
 * 
 * VECTOR OPERATIONS:
 * - Collection management (create, configure)
 * - Point operations (upsert, search, delete)
 * - Batch processing (performance optimization)
 * - Async/reactive processing (Spring WebFlux)
 * 
 * @author AI Assistant
 * @version 1.0.0
 * @since 2024
 */
@Component
@RequiredArgsConstructor
public class QdrantClient {
  
  /** Qdrant-specific WebClient (AppConfig'de configure edilir) */
  @Qualifier("qdrantWebClient") 
  private final WebClient qdrantWebClient;
  
  /** App configuration - collection name ve diğer settings */
  private final AppConfig cfg;

  /**
   * Qdrant Point data model - vector + metadata combination
   * @param id Unique point identifier (UUID format)
   * @param vector N-dimensional embedding vector (boyut: cfg.embeddingDimension)
   * @param payload Metadata (title, url, text, etc.)
   */
  public record QPoint(String id, float[] vector, Map<String,Object> payload) {}
  
  /**
   * Search result data model - vector similarity match
   * @param id Point identifier
   * @param score Cosine similarity score (0.0-1.0)
   * @param payload Associated metadata
   */
  public record SearchHit(String id, double score, Map<String,Object> payload) {}

  /**
   * Uygulama başlatılırken collection'ın var olduğundan emin ol
   * 
   * COLLECTION CONFIGURATION:
   * - Vector dimension: Dynamic (cfg.ollama.embeddingDimension)
   * - Distance metric: Cosine (semantic similarity için optimal)
   * - Auto-indexing: Qdrant optimal index'leri otomatik oluşturur
   * 
   * @PostConstruct: Spring container initialization sonrası çalışır
   * block(): Sync operation (startup'ta gerekli)
   */
  @PostConstruct
  public void ensureCollection() {
    // Collection configuration JSON oluştur
    ObjectNode v = JsonNodeFactory.instance.objectNode();
    ObjectNode vectors = v.putObject("vectors");
    vectors.put("size", cfg.getOllama().getEmbeddingDimension()); // Dynamic embedding dimension
    vectors.put("distance", "Cosine"); // Semantic similarity metric
    
    // Collection create/update API call (idempotent)
    qdrantWebClient.put().uri("/collections/{name}", cfg.getCollection())
      .bodyValue(v).retrieve().bodyToMono(String.class)
      .onErrorResume(e -> Mono.empty()) // Collection zaten varsa error ignore
      .block(); // Sync wait (startup critical)
  }

  /**
   * Vector points'leri batch olarak Qdrant'a upsert eder
   * 
   * BATCH UPSERT ADVANTAGES:
   * - Network efficiency: Tek HTTP call
   * - Transaction-like behavior: All-or-nothing
   * - Performance optimization: Bulk indexing
   * - Reduced latency: Minimal round-trips
   * 
   * POINT STRUCTURE:
   * - id: UUID string (unique identifier)
   * - vector: float[] embedding (N-dim, cfg.embeddingDimension)
   * - payload: metadata Map (searchable fields)
   * 
   * API: PUT /collections/{collection}/points?wait=true
   * wait=true: Operation completion'ı bekle (consistency)
   */
  public Mono<Void> upsert(List<QPoint> points) {
    // Batch upsert request JSON oluştur
    ObjectNode req = JsonNodeFactory.instance.objectNode();
    var arr = req.putArray("points");
    
    // Her QPoint'i JSON node'a convert et
    for (QPoint p : points) {
      var node = arr.addObject();
      node.put("id", p.id()); // Point unique ID
      
      // Vector array'ini JSON array'e çevir
      var vec = node.putArray("vector");
      for (float f : p.vector()) vec.add(f);
      
      // Payload metadata'yı JSON object'e çevir
      node.set("payload", new ObjectMapper().valueToTree(p.payload()));
    }
    
    // Batch upsert API call
    return qdrantWebClient.put()
      .uri("/collections/{name}/points?wait=true", cfg.getCollection())
      .bodyValue(req).retrieve().bodyToMono(String.class).then();
  }

  /**
   * Vector similarity search - RAG retrieval'ın kalbi
   * 
   * SEMANTIC SEARCH PROCESS:
   * 1. Query vector ile collection'daki tüm vectors arasında similarity hesapla
   * 2. Cosine distance kullanarak en benzer topK point'i bul
   * 3. Score + metadata ile SearchHit listesi return et
   * 
   * SIMILARITY SCORING:
   * - Cosine similarity: [-1, 1] range
   * - 1.0: Perfect match (identical vectors)
   * - 0.0: Orthogonal (no similarity) 
   * - Higher score: More relevant content
   * 
   * PERFORMANCE:
   * - ANN (Approximate Nearest Neighbor) algorithms
   * - Index-based fast search (sub-linear time)
   * - Configurable precision vs speed trade-offs
   * 
   * API: POST /collections/{collection}/points/search
   */
  public Mono<List<SearchHit>> search(float[] query, int topK) {
    // Search request JSON oluştur
    ObjectNode req = JsonNodeFactory.instance.objectNode();
    
    // Query vector'ü JSON array'e çevir
    var vec = req.putArray("vector");
    for (float f : query) vec.add(f);
    req.put("limit", topK); // Return top K most similar
    req.put("with_payload", true); // Payload metadata'yı da getir
    
    // Vector search API call
    return qdrantWebClient.post()
      .uri("/collections/{name}/points/search", cfg.getCollection())
      .bodyValue(req).retrieve().bodyToMono(JsonNode.class)
      .map(json -> {
        List<SearchHit> out = new ArrayList<>();
        
        // JSON response'u SearchHit list'e convert et
        for (JsonNode r : json.get("result")) {
          String id = r.get("id").asText();           // Point ID
          double score = r.get("score").asDouble();   // Similarity score
          
          // Payload metadata'yı Map'e convert et (null check ile)
          Map<String,Object> payload = null;
          JsonNode payloadNode = r.get("payload");
          if (payloadNode != null && !payloadNode.isNull()) {
            payload = new ObjectMapper()
              .convertValue(payloadNode, new TypeReference<>() {});
          }
          
          out.add(new SearchHit(id, score, payload));
        }
        return out; // Similarity-sorted result list
      });
  }
}
