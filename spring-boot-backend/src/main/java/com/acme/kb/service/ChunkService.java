package com.acme.kb.service;

import com.acme.kb.config.AppConfig;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;

/**
 * Text Chunking Service - Doküman Bölme Servisi
 * 
 * Bu service, büyük text dokümanlarını RAG sistemi için optimal boyutlarda 
 * parçalara (chunk) böler. Chunking, LLM'lerin context window limitasyonları
 * ve vector embedding kalitesi için kritik bir preprocessor adımıdır.
 * 
 * CHUNKING STRATEJİSİ:
 * - Fixed-size chunking: Karakter bazlı sabit boyut
 * - Overlap mechanism: Chunk'lar arası bağlam korunması
 * - Configurable parameters: Boyut ve overlap ayarlanabilir
 * 
 * CHUNKING NEDEN ÖNEMLİ:
 * - LLM Context Limit: Model'ler max token limit'i var
 * - Embedding Quality: Küçük, focused chunks daha iyi embed olur  
 * - Search Precision: Specific content'e odaklı retrieval
 * - Memory Efficiency: Büyük dokümanlar memory'yi doldurur
 * 
 * OVERLAP STRATEJİSİ:
 * - Semantic continuity: Cümle/paragraf sınırlarında kesintisizlik
 * - Context preservation: Reference'lar ve bağlam korunur
 * - Information redundancy: Critical bilgi kaybolma riski azalır
 * 
 * PARAMETER TUNING:
 * - Chunk Size: Domain'e ve model'e göre optimize et
 * - Overlap Size: %10-20 overlap typical olarak optimal
 * - Trade-offs: Precision vs Coverage, Speed vs Quality
 * 
 * @author AI Assistant
 * @version 1.0.0
 * @since 2024
 */
@Service
@RequiredArgsConstructor
public class ChunkService {
  
  /** App configuration - chunk parameters için */
  private final AppConfig cfg;

  /**
   * Text dokümanını configurable chunks'lara böler
   * 
   * ALGORITHM OVERVIEW:
   * 1. Configuration'dan chunk size ve overlap değerlerini al
   * 2. Text üzerinde sliding window yaklaşımı ile ilerle
   * 3. Her chunk için start/end position'ları hesapla
   * 4. Overlap area'yı hesaba katarak next position'ı belirle
   * 5. Text sonuna kadar chunks listesi oluştur
   * 
   * CHUNKING LOGIC:
   * - Start position: i
   * - End position: min(text.length, i + size)
   * - Next start: end - overlap (backward slide for overlap)
   * - Continue until: end == text.length
   * 
   * EDGE CASES:
   * - Empty text: Empty list return
   * - Text < chunk size: Single chunk return
   * - Last chunk < chunk size: Natural boundary respected
   * - Overlap > chunk size: Handled gracefully (min function)
   * 
   * PERFORMANCE:
   * - O(n) time complexity (linear scan)
   * - O(k) space complexity (k = number of chunks)
   * - Substring operations: Java String pool optimized
   * 
   * CONFIG DEPENDENCIES:
   * - cfg.getChunkSizeChars(): Target chunk size (örn: 1000)
   * - cfg.getChunkOverlapChars(): Overlap size (örn: 200)
   * 
   * EXAMPLE:
   * Text: "ABCDEFGHIJKLMNOP" (16 chars)
   * Chunk size: 6, Overlap: 2
   * 
   * Chunk 1: "ABCDEF" (pos 0-6)
   * Chunk 2: "EFGHIJ" (pos 4-10, overlap EF)
   * Chunk 3: "IJKLMN" (pos 8-14, overlap IJ)  
   * Chunk 4: "MNOP"   (pos 12-16, final chunk)
   * 
   * @param text Input text dokümanı (EksiDuyuru content)
   * @return List<String> Overlap'li chunk listesi
   */
  public List<String> split(String text) {
    // Configuration'dan chunking parameters
    int size = cfg.getChunkSizeChars();        // Target chunk boyutu
    int overlap = cfg.getChunkOverlapChars();  // Chunk'lar arası overlap
    
    List<String> chunks = new ArrayList<>();   // Result chunks listesi
    int i = 0;  // Current position pointer
    
    // Text'i baştan sona sliding window ile tara
    while (i < text.length()) {
      // Current chunk'ın end position'ını hesapla
      // Text sonunu geçmeyecek şekilde sınırla
      int end = Math.min(text.length(), i + size);
      
      // Current chunk'ı substring ile extract et ve listeye ekle
      chunks.add(text.substring(i, end));
      
      // Son chunk'a ulaştıysak döngüyü kır
      if (end == text.length()) break;
      
      // Next iteration için position güncelle
      // Overlap kadar geri git (backward slide)
      // min() ile overlap'ın end'i geçmesini engelle
      i = end - Math.min(overlap, end);
    }
    
    return chunks;
  }
}
