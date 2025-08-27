package com.acme.kb.config;

import lombok.Getter;
import lombok.Setter;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.reactive.function.client.WebClient;

@Configuration
@ConfigurationProperties(prefix = "kb")
@Getter @Setter
public class AppConfig {
  private String ollamaUrl;
  private String qdrantUrl;
  private String collection;
  private Integer topK;
  private Integer chunkSizeChars;
  private Integer chunkOverlapChars;

  @Bean
  WebClient ollamaWebClient() {
    return WebClient.builder().baseUrl(ollamaUrl).build();
  }

  @Bean
  WebClient qdrantWebClient() {
    return WebClient.builder().baseUrl(qdrantUrl).build();
  }
}
