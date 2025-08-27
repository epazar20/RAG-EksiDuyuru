package com.acme.kb.service;

import com.acme.kb.client.OllamaClient;
import com.acme.kb.client.QdrantClient;
import com.acme.kb.config.AppConfig;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import reactor.core.publisher.Mono;

import java.util.*;

@Service
@RequiredArgsConstructor
public class RagService {
  private final OllamaClient ollama;
  private final QdrantClient qdrant;
  private final AppConfig cfg;

  private String systemPrompt() {
    return """
      Kurumsal bilgi tabanı asistanısın.
      SADECE verilen bağlamdan cevap ver.
      Yeterli bağlam yoksa bunu açıkça söyle.
      Cevabın sonunda kullandığın KAYNAK URL veya dosya adlarını listele.
      Zararlı ya da alakasız talepleri reddet.
      """;
  }

  public Mono<Map<String,Object>> ask(String question) {
    return ollama.embed(question)
      .flatMap(qVec -> qdrant.search(qVec, cfg.getTopK()))
      .flatMap(hits -> {
        StringBuilder ctx = new StringBuilder();
        List<Map<String,Object>> sources = new ArrayList<>();
        for (QdrantClient.SearchHit h : hits) {
          String text = String.valueOf(h.payload().get("text"));
          String url = h.payload().get("url") != null ? String.valueOf(h.payload().get("url")) : "";
          String title = h.payload().get("title") != null ? String.valueOf(h.payload().get("title")) : "";
          ctx.append("- ").append(title).append(" <").append(url).append(">").append(" :: ").append(text).append("\n");
          sources.add(Map.of(
            "id", h.id(),
            "title", title,
            "url", url,
            "score", h.score()
          ));
        }
        String userPrompt = "Soru: " + question + "\n\n[BAĞLAM]\n" + ctx;

        return ollama.chat(systemPrompt(), userPrompt)
          .map(answer -> Map.of("answer", answer, "sources", sources));
      });
  }
}
