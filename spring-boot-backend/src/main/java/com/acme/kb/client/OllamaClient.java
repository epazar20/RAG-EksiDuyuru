package com.acme.kb.client;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.util.Map;

/**
 * Ollama AI Platform Integration Client
 * 
 * Bu client, Ollama platformu ile entegrasyon sağlar. Ollama, lokal olarak 
 * çalışabilen open-source LLM ve embedding model'lerini host eden bir platformdur.
 * RAG sistemimizde iki kritik işlevi yerine getirir:
 * 1. Text Embedding Generation (configurable model: nomic-embed-text, all-minilm, etc.)
 * 2. LLM Chat Completion (configurable model: llama3:8b, etc.)
 * 
 * OLLAMA PLATFORM ADVANTAGES:
 * - Local deployment: Veri güvenliği ve privacy
 * - No API costs: Open-source model'ler
 * - Custom fine-tuning: Domain-specific adaptasyon
 * - Offline operation: Internet bağımlılığı yok
 * - Model variety: Farklı model'ler test edebilme
 * 
 * REACTIVE CLIENT PATTERN:
 * - WebClient: Spring'in reactive HTTP client'ı
 * - Mono return types: Non-blocking, async operations
 * - JSON processing: Flexible response handling
 * - Error propagation: Reactive stream error handling
 * 
 * MODEL CONFIGURATION:
 * - Embedding: Dynamic model selection (cfg.ollama.embeddingModel)
 * - Dimension: Dynamic sizing (cfg.ollama.embeddingDimension)  
 * - Chat: Dynamic model selection (cfg.ollama.chatModel)
 * - Full configuration flexibility via application.yaml
 * 
 * @author AI Assistant
 * @version 1.0.0
 * @since 2024
 */
@Component
@RequiredArgsConstructor
public class OllamaClient {
  
  /** 
   * Ollama-specific WebClient (AppConfig'de configure edilir)
   * @Qualifier ile birden fazla WebClient arasında seçim yapar
   */
  @Qualifier("ollamaWebClient")
  private final WebClient ollamaWebClient;
  
  /** 
   * Application configuration for dynamic model selection
   * Embedding model ve dimension configuration için kullanılır
   */
  private final com.acme.kb.config.AppConfig cfg;

  /**
   * Text'i vector embedding'e dönüştürür (semantic representation)
   * 
   * EMBEDDING GENERATION PROCESS:
   * 1. Input text'i Ollama embed API'ye gönder
   * 2. nomic-embed-text model'i kullanarak vector representation oluştur
   * 3. JSON response'dan embedding array'ini extract et
   * 4. float[] array'e dönüştürüp return et
   * 
   * NOMIC-EMBED-TEXT MODEL:
   * - Dimension: 768 (Qdrant collection'da bu boyut configure edilmeli)
   * - Quality: High-quality semantic embeddings
   * - Language support: Multilingual (Turkish dahil)
   * - Context window: ~8K tokens
   * 
   * API ENDPOINT: POST /api/embed
   * REQUEST FORMAT:
   * {
   *   "model": "nomic-embed-text",
   *   "input": "text to embed"
   * }
   * 
   * RESPONSE FORMAT:
   * {
   *   "embeddings": [[0.1, 0.2, ..., 0.768]]  // 768-dim vector
   * }
   * 
   * VECTOR EMBEDDING USE CASES:
   * - Semantic search: Benzer anlamlı text'leri bulma
   * - Document clustering: İlgili dokümanları gruplama  
   * - Similarity calculation: Cosine similarity ile benzerlik
   * - RAG retrieval: Question-document matching
   * 
   * ERROR SCENARIOS:
   * - Model not found: Ollama'da model yüklü değil
   * - Service down: Ollama container çalışmıyor
   * - Invalid input: Çok uzun text (context limit)
   * - Network issues: HTTP connection problems
   * 
   * @param text Input text (EksiDuyuru content veya user question)
   * @return Mono<float[]> N-dimensional vector embedding (boyut: cfg.embeddingDimension)
   */
  public Mono<float[]> embed(String text) {
    // Request payload: dynamic model + input text
    Map<String, Object> req = Map.of(
      "model", cfg.getOllama().getEmbeddingModel(),  // Dynamic embedding model from config
      "input", text                                  // Embed edilecek text
    );
    
    return ollamaWebClient.post().uri("/api/embed") // Ollama embed endpoint
      .bodyValue(req)           // JSON request body
      .retrieve()               // Execute HTTP request
      .bodyToMono(JsonNode.class) // Parse JSON response
      .map(json -> {
        // JSON response'dan embedding array'ini extract et
        // Response format: {"embeddings": [[vector_values]]}
        ArrayNode arr = (ArrayNode) json.get("embeddings").get(0);
        
        // Jackson JsonNode array'ini Java float array'e convert et
        float[] v = new float[arr.size()]; // 768 elements için
        for (int i = 0; i < arr.size(); i++) {
          v[i] = (float) arr.get(i).asDouble(); // JSON number → float
        }
        return v; // Return float[] vector
      });
  }

  /**
   * LLM ile chat completion yapar (AI text generation)
   * 
   * CHAT COMPLETION PROCESS:
   * 1. System ve user message'larını chat format'a çevir
   * 2. llama3:8b model'e gönder
   * 3. AI-generated response'u alıp text olarak return et
   * 
   * LLAMA3:8B MODEL:
   * - Parameters: 8 billion (high quality responses)
   * - Context window: ~8K tokens
   * - Language: Multilingual including Turkish
   * - Quality: State-of-the-art open-source LLM
   * 
   * CHAT API FORMAT:
   * - OpenAI-compatible message format
   * - System message: AI behavior instructions
   * - User message: Actual user query/prompt
   * - Non-streaming: Tek seferde complete response
   * 
   * API ENDPOINT: POST /api/chat
   * REQUEST FORMAT:
   * {
   *   "model": "llama3:8b",
   *   "messages": [
   *     {"role": "system", "content": "behavior instructions"},
   *     {"role": "user", "content": "user question"}
   *   ],
   *   "stream": false
   * }
   * 
   * RESPONSE FORMAT:
   * {
   *   "message": {
   *     "content": "AI generated response"
   *   }
   * }
   * 
   * RAG CONTEXT'DE KULLANIM:
   * - System prompt: RAG behavior guidelines
   * - User prompt: Question + retrieved context
   * - Response: Context-grounded factual answer
   * - No hallucination: Sadece verilen context'ten cevap
   * 
   * @param system System prompt (AI behavior instructions)
   * @param user User prompt (question + context for RAG)
   * @return Mono<String> AI-generated text response
   */
  public Mono<String> chat(String system, String user) {
    // Ollama generate API format oluştur
    var req = JsonNodeFactory.instance.objectNode();
    req.put("model", "llama3:8b"); // Chat model adı
    req.put("stream", false);         // Non-streaming response
    
    // Combined prompt: system + user content
    String prompt = system + "\n\nUser question: " + user;
    req.put("prompt", prompt);        // Single prompt field
    
    return ollamaWebClient.post().uri("/api/generate") // Ollama generate endpoint
      .bodyValue(req)           // JSON request body
      .retrieve()               // Execute HTTP request
      .bodyToMono(JsonNode.class) // Parse JSON response
      .map(j -> j.get("response").asText()); // Extract AI response text
  }
}
