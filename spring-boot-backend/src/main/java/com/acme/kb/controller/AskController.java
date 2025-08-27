package com.acme.kb.controller;

import com.acme.kb.service.RagService;
import jakarta.validation.constraints.NotBlank;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Mono;

import java.util.Map;

@RestController
@RequestMapping("/ask")
@RequiredArgsConstructor
public class AskController {
  private final RagService rag;

  public record AskRequest(@NotBlank String question) {}

  @PostMapping
  public Mono<Map<String,Object>> ask(@RequestBody AskRequest req) {
    return rag.ask(req.question());
  }
}
