package com.acme.kb.controller;

import com.acme.kb.client.OllamaClient;
import com.acme.kb.client.QdrantClient;
import com.acme.kb.service.ChunkService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.util.*;

@RestController
@RequestMapping("/ingestJson")
@RequiredArgsConstructor
public class IngestJsonController {
  private final OllamaClient ollama;
  private final QdrantClient qdrant;
  private final ChunkService chunkService;

  @PostMapping
  public Mono<Map<String,Object>> ingest(@RequestBody List<Map<String,Object>> docs) {
    return Flux.fromIterable(docs)
      .flatMap(doc -> {
        String docId = Objects.toString(doc.getOrDefault("doc_id", UUID.randomUUID().toString()));
        String title = Objects.toString(doc.getOrDefault("title",""));
        String question = Objects.toString(doc.getOrDefault("question",""));
        String url = Objects.toString(doc.getOrDefault("url",""));

        StringBuilder full = new StringBuilder();
        if (!question.isBlank()) full.append("Soru: ").append(question).append("\n");
        Object answersObj = doc.get("answers");
        if (answersObj instanceof List<?> ansList) {
          for (Object a : ansList) {
            if (a instanceof Map<?,?> m) {
              Object t = m.get("text");
              if (t != null) full.append("Cevap: ").append(t.toString()).append("\n");
            }
          }
        }

        List<String> chunks = chunkService.split(full.toString());

        return Flux.fromIterable(chunks)
          .index()
          .flatMap(idxChunk -> ollama.embed(idxChunk.getT2())
            .map(vec -> new QdrantClient.QPoint(
              docId + ":" + idxChunk.getT1(),
              vec,
              Map.of(
                "doc_id", docId,
                "title", title,
                "url", url,
                "chunk_index", idxChunk.getT1(),
                "text", idxChunk.getT2()
              )
            ))
          ).collectList();
      })
      .collectList()
      .flatMap(all -> qdrant.upsert(all.stream().flatMap(List::stream).toList())
        .thenReturn(Map.of("upsertedDocs", docs.size(),
                           "chunks", all.stream().map(List::size).reduce(0,Integer::sum))));
  }
}
