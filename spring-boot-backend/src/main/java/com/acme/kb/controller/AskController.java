package com.acme.kb.controller;

import com.acme.kb.service.RagService;
import jakarta.validation.constraints.NotBlank;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Mono;

import java.util.Map;

/**
 * RAG (Retrieval-Augmented Generation) Soru-Cevap Controller'ı
 * 
 * Bu controller, kullanıcıların EksiDuyuru knowledge base'ine doğal dilde 
 * sorular sormasını ve AI destekli cevaplar almasını sağlar. RAG pipeline'ının
 * kullanıcı-facing endpoint'idir.
 * 
 * RAG SÜRECI:
 * 1. Kullanıcı sorusunu alır
 * 2. Soruyu vector embedding'e dönüştürür
 * 3. Qdrant'dan en benzer dokümanları bulur (semantic search)
 * 4. Context olarak Ollama LLM'e gönderir
 * 5. AI-generated cevabı kullanıcıya döner
 * 
 * KULLANIM ÖRNEĞİ:
 * POST /ask
 * {
 *   "question": "İstanbul'da kan bağışı nereden yapabilirim?"
 * }
 * 
 * RESPONSE:
 * {
 *   "answer": "İstanbul'da kan bağışı...",
 *   "sources": [...],
 *   "confidence": 0.85
 * }
 * 
 * AVANTAJLARI:
 * - Real-time knowledge retrieval
 * - Context-aware AI responses  
 * - Source attribution (hangi dokümanlardan geldiği)
 * - Scalable ve fast response
 * 
 * @author AI Assistant
 * @version 1.0.0
 * @since 2024
 */
@RestController
@RequestMapping("/ask")
@RequiredArgsConstructor
public class AskController {
  
  /** RAG service - complete RAG pipeline'ını yönetir */
  private final RagService rag;

  /**
   * Kullanıcı soru request modeli
   * 
   * Jakarta Validation kullanarak request validation sağlar.
   * Record syntax ile immutable, concise data structure.
   * 
   * @param question Kullanıcının doğal dildeki sorusu (boş olamaz)
   */
  public record AskRequest(@NotBlank String question) {}

  /**
   * Kullanıcı sorusuna RAG ile cevap üretir
   * 
   * Bu endpoint, RAG pipeline'ının tammanını orchestrate eder:
   * 1. Soruyu embedding'e çevirir (semantic representation)
   * 2. Vector similarity search yapar (relevant docs)
   * 3. LLM'e context + question gönderir  
   * 4. Generated answer + metadata döner
   * 
   * SEMANTIC SEARCH:
   * - Keyword matching yerine meaning-based search
   * - Cosine similarity ile en relevant chunks bulur
   * - Top-K en iyi sonuçları context olarak kullanır
   * 
   * LLM GENERATION:
   * - Retrieved context'i system prompt olarak kullanır
   * - User question'ı user message olarak gönderir
   * - AI model context'e dayalı factual cevap üretir
   * - Hallucination riskini minimize eder
   * 
   * RESPONSE FORMAT:
   * - answer: AI-generated main answer
   * - sources: Cevabın dayandığı dokümanlar  
   * - confidence: AI confidence score
   * - query_embedding: Debug amaçlı (optional)
   * 
   * ERROR HANDLING:
   * - Invalid question validation
   * - Ollama service downtime
   * - Qdrant connection issues
   * - Empty knowledge base scenarios
   * 
   * @param req Kullanıcı soru request'i
   * @return Mono<Map> AI cevabı ve metadata
   */
  @PostMapping
  public Mono<Map<String,Object>> ask(@RequestBody AskRequest req) {
    return rag.ask(req.question());
  }
}
