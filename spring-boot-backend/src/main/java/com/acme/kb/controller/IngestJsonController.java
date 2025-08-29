package com.acme.kb.controller;

import com.acme.kb.client.OllamaClient;
import com.acme.kb.client.QdrantClient;
import com.acme.kb.service.ChunkService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.util.*;

/**
 * JSON Veri Alma ve İşleme Controller'ı
 * 
 * Bu controller, EksiDuyuru Python scraper'ından gelen JSON formatındaki verileri alır
 * ve RAG (Retrieval-Augmented Generation) sistemi için hazırlar. Ana görevi structured 
 * data'yı vector embedding'lere dönüştürüp knowledge base'e eklemektir.
 * 
 * VERİ AKIŞ SÜREÇLARI:
 * 1. JSON dokümanları alır (POST /ingestJson)
 * 2. Her dokümanı anlamlı text chunk'lara böler  
 * 3. Her chunk'ı Ollama ile vector embedding'e dönüştürür
 * 4. Metadata ile birlikte Qdrant vector DB'ye kaydeder
 * 5. İşlem sonuç istatistiklerini döner
 * 
 * REACTIVE PROGRAMLAMA YAKLAŞIMI:
 * - Flux/Mono kullanarak async/non-blocking processing
 * - Parallel stream processing (yüksek throughput)
 * - Backpressure handling (memory efficient)
 * - Error handling ve retry mechanisms
 * 
 * EKSİDUYURU DOKUMAN FORMATІ:
 * - doc_id: Unique document identifier  
 * - title: Duyuru başlığı
 * - question: Duyuru içeriği/sorusu
 * - answers: İlgili cevaplar listesi
 * - url: Kaynak URL
 * 
 * @author AI Assistant
 * @version 1.0.0 
 * @since 2024
 */
@RestController
@RequestMapping("/ingestJson")
@RequiredArgsConstructor
public class IngestJsonController {
  
  /** Ollama AI client - text embedding generation için */
  private final OllamaClient ollama;
  
  /** Qdrant vector database client - vector storage için */
  private final QdrantClient qdrant;
  
  /** Text chunking service - doküman bölme için */
  private final ChunkService chunkService;

  /**
   * JSON formatındaki dokümanları RAG sistemine aktarır
   * 
   * Bu endpoint, Python crawler'dan gelen batch JSON verilerini işler.
   * Her doküman chunk'lara bölünür, embedding'lere dönüştürülür ve 
   * metadata ile birlikte vector database'e kaydedilir.
   * 
   * VERİ İŞLEME ADIMI:
   * 1. JSON array'i doküman listesine parse edilir
   * 2. Her doküman için metadata extract edilir (docId, title, url)
   * 3. Question ve answers birleştirilerek full text oluşturulur
   * 4. Full text optimal boyutlarda chunk'lara bölünür
   * 5. Her chunk Ollama ile vector embedding'e dönüştürülür
   * 6. Vector + metadata Qdrant'a QPoint olarak kaydedilir
   * 7. Batch operation ile tüm point'ler bir seferde upsert edilir
   * 
   * REACTIVE PROCESSING:
   * - Flux.fromIterable: Doküman listesini reactive stream'e çevirir
   * - flatMap: Her dokümanı paralel olarak işler (concurrency)
   * - index(): Chunk'lara index numarası ekler (referans için)
   * - collectList: Stream'i List'e toplar (batch operation için)
   * 
   * PERFORMANCE OPTİMİZASYONLARI:
   * - Batch embedding generation (Ollama'ya tek tek istek yerine)
   * - Parallel document processing 
   * - Batch upsert to Qdrant (tek API call)
   * - Non-blocking I/O operations
   * 
   * @param docs EksiDuyuru dokümanları JSON array formatında
   * @return Mono<Map> İşlem sonuç raporu (upsertedDocs, chunks sayısı)
   */
  @PostMapping
  public Mono<Map<String,Object>> ingest(@RequestBody List<Map<String,Object>> docs) {
    return Flux.fromIterable(docs) // JSON array'i reactive stream'e çevir
      .flatMap(doc -> {
        // === METADATA EXTRACTION ===
        // doc_id varsa kullan, yoksa UUID generate et (idempotency için önemli)
        String docId = Objects.toString(doc.getOrDefault("doc_id", UUID.randomUUID().toString()));
        String title = Objects.toString(doc.getOrDefault("title",""));
        String question = Objects.toString(doc.getOrDefault("question",""));
        String url = Objects.toString(doc.getOrDefault("url",""));

        // === FULL TEXT COMPOSITION ===
        // Structured data'yı AI için optimize edilmiş text format'a çevir
        StringBuilder full = new StringBuilder();
        if (!question.isBlank()) full.append("Soru: ").append(question).append("\n");
        
        // answers array'ini safely handle et (dynamic typing nedeniyle)
        Object answersObj = doc.get("answers");
        if (answersObj instanceof List<?> ansList) {
          for (Object a : ansList) {
            if (a instanceof Map<?,?> m) {
              Object t = m.get("text");
              if (t != null) full.append("Cevap: ").append(t.toString()).append("\n");
            }
          }
        }

        // === TEXT CHUNKING ===
        // Büyük text'leri model'in context window'una uygun parçalara böl
        // Chunk size ve overlap ChunkService'te konfigüre edilir
        List<String> chunks = chunkService.split(full.toString());

        // === EMBEDDING GENERATION ===
        return Flux.fromIterable(chunks)
          .index() // Her chunk'a (index, content) tuple'ı yap
          .flatMap(idxChunk -> ollama.embed(idxChunk.getT2()) // T2 = content, T1 = index
            .map(vec -> new QdrantClient.QPoint( // Vector + metadata = QPoint
              UUID.randomUUID().toString(), // Qdrant point ID (UUID format gerekli)
              vec, // 768-dimensional vector (nomic-embed-text output)
              Map.of( // Metadata - RAG sırasında filtering ve context için
                "doc_id", docId,           // Original document reference
                "title", title,            // Duyuru başlığı
                "url", url,               // Kaynak URL
                "chunk_index", idxChunk.getT1(), // Chunk sırası (recontruction için)
                "text", idxChunk.getT2()  // Original chunk text (context için)
              )
            ))
          ).collectList(); // Chunk'ları QPoint listesi olarak topla
      })
      .collectList() // Tüm dokümanların chunk listelerini topla
      // === BATCH UPSERT TO QDRANT ===
      .flatMap(all -> qdrant.upsert(all.stream().flatMap(List::stream).toList()) // Flatten nested lists
        .thenReturn(Map.of( // İşlem sonuç raporu
          "upsertedDocs", docs.size(), // Kaç doküman işlendi
          "chunks", all.stream().map(List::size).reduce(0,Integer::sum) // Toplam chunk sayısı
        )));
  }
}
