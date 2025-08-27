package com.acme.kb.client;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.util.Map;

@Component
@RequiredArgsConstructor
public class OllamaClient {
  private final WebClient ollamaWebClient;

  public Mono<float[]> embed(String text) {
    Map<String, Object> req = Map.of(
      "model", "nomic-embed-text",
      "input", text
    );
    return ollamaWebClient.post().uri("/api/embeddings")
      .bodyValue(req)
      .retrieve()
      .bodyToMono(JsonNode.class)
      .map(json -> {
        ArrayNode arr = (ArrayNode) json.get("embedding");
        float[] v = new float[arr.size()];
        for (int i=0;i<arr.size();i++) v[i] = (float) arr.get(i).asDouble();
        return v;
      });
  }

  public Mono<String> chat(String system, String user) {
    var req = JsonNodeFactory.instance.objectNode();
    req.put("model", "llama3:8b");
    var msgs = req.putArray("messages");
    msgs.addObject().put("role","system").put("content", system);
    msgs.addObject().put("role","user").put("content", user);
    req.put("stream", false);

    return ollamaWebClient.post().uri("/api/chat")
      .bodyValue(req)
      .retrieve()
      .bodyToMono(JsonNode.class)
      .map(j -> j.get("message").get("content").asText());
  }
}
