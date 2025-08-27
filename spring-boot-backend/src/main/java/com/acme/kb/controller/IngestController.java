package com.acme.kb.controller;

import com.acme.kb.client.OllamaClient;
import com.acme.kb.client.QdrantClient;
import com.acme.kb.service.ChunkService;
import com.acme.kb.service.ParseService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.io.InputStream;
import java.util.*;

@RestController
@RequestMapping("/ingest")
@RequiredArgsConstructor
public class IngestController {
  private final ParseService parseService;
  private final ChunkService chunkService;
  private final OllamaClient ollama;
  private final QdrantClient qdrant;

  @PostMapping(consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
  public Mono<ResponseEntity<Map<String,Object>>> ingest(@RequestPart("files") List<MultipartFile> files) {
    return Flux.fromIterable(files)
      .flatMap(file -> Mono.fromCallable(() -> {
        try (InputStream in = file.getInputStream()) {
          String text = parseService.extractText(in);
          return Map.entry(file.getOriginalFilename(), text);
        }
      }))
      .flatMap(entry -> {
        String docId = UUID.randomUUID().toString();
        List<String> chunks = chunkService.split(entry.getValue());
        return Flux.fromIterable(chunks).index()
          .flatMap(idxChunk -> ollama.embed(idxChunk.getT2())
            .map(vec -> new QdrantClient.QPoint(
              docId + ":" + idxChunk.getT1(),
              vec,
              Map.of(
                "doc_id", docId,
                "filename", entry.getKey(),
                "chunk_index", idxChunk.getT1(),
                "text", idxChunk.getT2()
              )
            ))
          ).collectList();
      })
      .collectList()
      .flatMap(all -> qdrant.upsert(all.stream().flatMap(List::stream).toList())
        .thenReturn(ResponseEntity.ok(Map.of("upsertedPoints",
          all.stream().map(List::size).reduce(0,Integer::sum))))
      );
  }
}
