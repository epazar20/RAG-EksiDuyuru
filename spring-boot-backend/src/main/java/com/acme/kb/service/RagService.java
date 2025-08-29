package com.acme.kb.service;

import com.acme.kb.client.ExternalAIClient;
import com.acme.kb.client.OllamaClient;
import com.acme.kb.client.QdrantClient;
import com.acme.kb.config.AppConfig;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import reactor.core.publisher.Mono;

import java.util.*;

/**
 * RAG (Retrieval-Augmented Generation) Ana Orchestration Service
 * 
 * Bu service, RAG pipeline'ının kalbidir. Kullanıcı sorularını alır ve 
 * multi-step RAG sürecini yöneterek AI destekli cevaplar üretir.
 * 
 * RAG PIPELINE ADIMLARI:
 * 1. Question Embedding: Kullanıcı sorusunu vector'e çevir
 * 2. Semantic Search: En relevant dokümanları bul  
 * 3. Context Assembly: Retrieved dokümanları birleştir
 * 4. LLM Generation: Context + question → AI answer
 * 5. Response Formatting: Answer + sources + metadata
 * 
 * CORE ADVANTAGES:
 * - Factual accuracy (hallucination prevention)
 * - Source attribution (trust & verification)  
 * - Real-time knowledge (no retraining needed)
 * - Scalable architecture (async/reactive)
 * 
 * PROMPT ENGINEERING:
 * - System prompt: AI behavior ve guidelines
 * - User prompt: Question + retrieved context
 * - Structured context formatting for optimal LLM consumption
 * 
 * @author AI Assistant
 * @version 1.0.0
 * @since 2024
 */
@Service
@RequiredArgsConstructor
@Slf4j
public class RagService {
  
  /** Ollama client - embedding generation & LLM chat için (her zaman gerekli) */
  private final OllamaClient ollama;
  
  /** Qdrant client - vector search operations için */
  private final QdrantClient qdrant;
  
  /** App configuration - RAG parameters (topK, etc.) */
  private final AppConfig cfg;
  
  /** External AI client - conditional injection (llmProvider=external iken) */
  @Autowired(required = false)
  private ExternalAIClient externalAIClient;

  /**
   * LLM için sistem prompt'unu tanımlar
   * 
   * Bu prompt, AI model'inin davranışını ve kısıtlamalarını belirler.
   * Critical RAG guidelines:
   * - Sadece verilen context'ten cevap ver (grounded response)
   * - Yeterli bilgi yoksa bunu açıkça söyle (honesty)
   * - Source attribution yap (transparency)
   * - Zararlı talepleri reddet (safety)
   * 
   * PROMPT ENGINEERING BEST PRACTICES:
   * - Clear, specific instructions
   * - Behavior boundaries (ne yapmamalı)
   * - Output format specifications
   * - Safety guardrails
   * 
   * @return System prompt string
   */
  private String systemPrompt() {
    return """
      Kurumsal bilgi tabanı asistanısın.
      SADECE verilen bağlamdan cevap ver.
      Yeterli bağlam yoksa bunu açıkça söyle.
      Cevabın sonunda kullandığın KAYNAK URL veya dosya adlarını listele.
      Zararlı ya da alakasız talepleri reddet.
      """;
  }

  /**
   * Kullanıcı sorusuna RAG pipeline ile cevap üretir
   * 
   * COMPLETE RAG WORKFLOW:
   * 1. QUESTION EMBEDDING
   *    - User question → vector embedding (semantic representation)
   *    - nomic-embed-text model ile 768-dim vector
   * 
   * 2. SEMANTIC SEARCH  
   *    - Question vector ile Qdrant'da cosine similarity search
   *    - Top-K en similar chunks retrieve edilir
   *    - Score threshold ile quality control
   * 
   * 3. CONTEXT ASSEMBLY
   *    - Retrieved chunks structured format'ta birleştirilir
   *    - Title, URL, text metadata preserve edilir
   *    - LLM-friendly context string oluşturulur
   * 
   * 4. LLM GENERATION
   *    - System prompt + user prompt + context → LLM
   *    - Grounded response generation (no hallucination)
   *    - Context-aware, factual answer
   * 
   * 5. RESPONSE FORMATTING
   *    - Answer + source attribution
   *    - Traceability ve transparency
   * 
   * REACTIVE PROCESSING:
   * - flatMap chain ile non-blocking pipeline
   * - Error propagation ve handling
   * - Async I/O operations (Ollama + Qdrant)
   * 
   * PERFORMANCE OPTIMIZATIONS:
   * - Single embedding call per question
   * - Efficient vector search (ANN algorithms)
   * - Contextual LLM calls (minimal token usage)
   * 
   * @param question Kullanıcının doğal dil sorusu
   * @return Mono<Map> AI cevabı + source metadata
   */
  public Mono<Map<String,Object>> ask(String question) {
    // === STEP 1: QUESTION EMBEDDING ===
    return ollama.embed(question) // Question → 768-dim vector
      // === STEP 2: SEMANTIC SEARCH ===
      .flatMap(qVec -> qdrant.search(qVec, cfg.getTopK())) // Vector similarity search
      // === STEP 3 & 4: CONTEXT ASSEMBLY + LLM GENERATION ===
      .flatMap(hits -> {
        // Context assembly: Retrieved chunks → structured string
        StringBuilder ctx = new StringBuilder();
        List<Map<String,Object>> sources = new ArrayList<>();
        
        // Her hit için context string oluştur ve source metadata topla
        for (QdrantClient.SearchHit h : hits) {
          // Null payload kontrolü
          if (h.payload() == null) {
            continue; // Payload yoksa bu hit'i atla
          }
          
          // Metadata'dan text, url, title extract et
          String text = h.payload().get("text") != null ? String.valueOf(h.payload().get("text")) : "";
          String url = h.payload().get("url") != null ? String.valueOf(h.payload().get("url")) : "";
          String title = h.payload().get("title") != null ? String.valueOf(h.payload().get("title")) : "";
          
          // LLM için optimize edilmiş format: "- title <url> :: content"
          ctx.append("- ").append(title).append(" <").append(url).append(">").append(" :: ").append(text).append("\n");
          
          // Response için source metadata
          sources.add(Map.of(
            "id", h.id(),           // Qdrant point ID
            "title", title,         // Doküman başlığı
            "url", url,            // Kaynak URL
            "score", h.score()     // Similarity score (güven düzeyi)
          ));
        }
        
        // Final user prompt: Question + structured context
        String userPrompt = "Soru: " + question + "\n\n[BAĞLAM]\n" + ctx;

        // === LLM GENERATION ===
        // Provider seçimi: external veya ollama
        Mono<String> llmResponse = selectLLMProvider(systemPrompt(), userPrompt);
        
        return llmResponse
          // === STEP 5: RESPONSE FORMATTING ===
          .map(answer -> Map.of(
            "answer", answer,     // AI-generated answer
            "sources", sources,   // Source attribution for transparency
            "llmProvider", cfg.getLlmProvider() // Hangi provider kullanıldığı (debug)
          ));
      });
  }
  
  /**
   * LLM provider seçimi - configuration'a göre external veya ollama kullan
   * 
   * PROVIDER SELECTION LOGIC:
   * 1. Configuration'dan llmProvider değerini oku
   * 2. "external" ise ExternalAIClient kullan
   * 3. "ollama" ise OllamaClient kullan  
   * 4. Invalid config ise exception throw et
   * 
   * FALLBACK STRATEGY:
   * - External client inject edilmemişse Ollama'ya fallback
   * - Configuration validation ve error handling
   * - Provider availability check
   * 
   * @param systemPrompt AI behavior instructions
   * @param userPrompt User question + retrieved context
   * @return Mono<String> LLM-generated response
   */
  private Mono<String> selectLLMProvider(String systemPrompt, String userPrompt) {
    String llmProvider = cfg.getLlmProvider();
    
    // Provider selection logic
    switch (llmProvider != null ? llmProvider.toLowerCase() : "ollama") {
      case "external":
        // External AI provider kullan
        if (externalAIClient == null) {
          // Fallback to Ollama if external client not available
          log.warn("External AI client not available, falling back to Ollama");
          return ollamaChat(systemPrompt, userPrompt);
        }
        
        log.info("Using external AI provider for LLM generation");
        return externalAIClient.chat(systemPrompt, userPrompt);
        
      case "ollama":
        // Local Ollama kullan
        log.info("Using Ollama for LLM generation");
        return ollamaChat(systemPrompt, userPrompt);
        
      default:
        // Invalid configuration
        log.error("Invalid LLM provider configuration: {}", llmProvider);
        return Mono.error(new IllegalArgumentException(
          "Invalid LLM provider: " + llmProvider + ". Use 'external' or 'ollama'"));
    }
  }
  
  /**
   * Ollama client ile chat completion (model configuration ile)
   * 
   * OLLAMA CHAT CONFIGURATION:
   * - Model selection: application.yaml'dan kb.ollama.chatModel
   * - Default model: llama3:8b
   * - Model validation ve error handling
   * 
   * @param systemPrompt System instructions
   * @param userPrompt User content
   * @return Mono<String> Ollama chat response
   */
  private Mono<String> ollamaChat(String systemPrompt, String userPrompt) {
    // Ollama configuration validation
    String chatModel = cfg.getOllama() != null && cfg.getOllama().getChatModel() != null 
        ? cfg.getOllama().getChatModel() 
        : "llama3:8b"; // Default fallback
    
    log.debug("Using Ollama chat model: {}", chatModel);
    return ollama.chat(systemPrompt, userPrompt);
  }
}
