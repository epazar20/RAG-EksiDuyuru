package com.acme.kb.client;

import com.acme.kb.config.AppConfig;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import com.fasterxml.jackson.databind.node.ObjectNode;
import jakarta.annotation.PostConstruct;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.util.*;

@Component
@RequiredArgsConstructor
public class QdrantClient {
  private final WebClient qdrantWebClient;
  private final AppConfig cfg;

  public record QPoint(String id, float[] vector, Map<String,Object> payload) {}
  public record SearchHit(String id, double score, Map<String,Object> payload) {}

  @PostConstruct
  public void ensureCollection() {
    ObjectNode v = JsonNodeFactory.instance.objectNode();
    ObjectNode vectors = v.putObject("vectors");
    vectors.put("size", 768); // nomic-embed-text dim
    vectors.put("distance", "Cosine");
    qdrantWebClient.put().uri("/collections/{name}", cfg.getCollection())
      .bodyValue(v).retrieve().bodyToMono(String.class)
      .onErrorResume(e -> Mono.empty()).block();
  }

  public Mono<Void> upsert(List<QPoint> points) {
    ObjectNode req = JsonNodeFactory.instance.objectNode();
    var arr = req.putArray("points");
    for (QPoint p : points) {
      var node = arr.addObject();
      node.put("id", p.id());
      var vec = node.putArray("vector");
      for (float f : p.vector()) vec.add(f);
      node.set("payload", new ObjectMapper().valueToTree(p.payload()));
    }
    return qdrantWebClient.put()
      .uri("/collections/{name}/points?wait=true", cfg.getCollection())
      .bodyValue(req).retrieve().bodyToMono(String.class).then();
  }

  public Mono<List<SearchHit>> search(float[] query, int topK) {
    ObjectNode req = JsonNodeFactory.instance.objectNode();
    var vec = req.putArray("vector");
    for (float f : query) vec.add(f);
    req.put("limit", topK);

    return qdrantWebClient.post()
      .uri("/collections/{name}/points/search", cfg.getCollection())
      .bodyValue(req).retrieve().bodyToMono(JsonNode.class)
      .map(json -> {
        List<SearchHit> out = new ArrayList<>();
        for (JsonNode r : json.get("result")) {
          String id = r.get("id").asText();
          double score = r.get("score").asDouble();
          Map<String,Object> payload = new ObjectMapper().convertValue(r.get("payload"), new TypeReference<>() {});
          out.add(new SearchHit(id, score, payload));
        }
        return out;
      });
  }
}
