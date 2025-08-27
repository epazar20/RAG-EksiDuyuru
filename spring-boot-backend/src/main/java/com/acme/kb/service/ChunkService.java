package com.acme.kb.service;

import com.acme.kb.config.AppConfig;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;

@Service
@RequiredArgsConstructor
public class ChunkService {
  private final AppConfig cfg;

  public List<String> split(String text) {
    int size = cfg.getChunkSizeChars();
    int overlap = cfg.getChunkOverlapChars();
    List<String> chunks = new ArrayList<>();
    int i = 0;
    while (i < text.length()) {
      int end = Math.min(text.length(), i + size);
      chunks.add(text.substring(i, end));
      if (end == text.length()) break;
      i = end - Math.min(overlap, end);
    }
    return chunks;
  }
}
