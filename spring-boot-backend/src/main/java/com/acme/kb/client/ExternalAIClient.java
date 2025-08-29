package com.acme.kb.client;

import com.acme.kb.config.AppConfig;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import lombok.RequiredArgsConstructor;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.time.Duration;

/**
 * External AI Provider Integration Client
 * 
 * Bu client, external AI provider API'si ile entegrasyon sağlar. Postman raw log'da
 * gösterilen format'ta JSON request/response işlemlerini yönetir. RAG sisteminde
 * Ollama'ya alternatif olarak external LLM providers kullanımını sağlar.
 * 
 * EXTERNAL AI PROVIDER API FORMAT:
 * Request:
 * {
 *   "content": "user question + context",
 *   "specialPrompt": "system prompt for behavior",
 *   "model": "huggingface/deepseek/deepseek-v3-0324", 
 *   "maxTokens": 1000,
 *   "temperature": 0.7
 * }
 * 
 * Response:
 * {
 *   "model": "huggingface/deepseek/deepseek-v3-0324",
 *   "content": "AI generated response",
 *   "processingTimeMs": 5689,
 *   "success": true,
 *   "errorMessage": null
 * }
 * 
 * AVANTAJLARI:
 * - Multiple model support: HuggingFace, OpenAI, Anthropic vs.
 * - Scalable infrastructure: Cloud-based processing
 * - Latest models: State-of-the-art LLMs
 * - Cost optimization: Pay-per-use pricing
 * - No local resource usage: CPU/GPU offloading
 * 
 * CONFIGURATION:
 * - Conditional bean: Sadece llmProvider=external iken aktif
 * - Environment-driven: application.yaml'dan config
 * - Flexible model selection: Runtime'da model değiştirilebilir
 * - Timeout handling: Long-running API calls için
 * 
 * @author AI Assistant
 * @version 1.0.0
 * @since 2024
 */
@Component
@RequiredArgsConstructor
@ConditionalOnProperty(name = "kb.llmProvider", havingValue = "external")
public class ExternalAIClient {
    
    /** Generic WebClient - external API calls için */
    private final WebClient.Builder webClientBuilder;
    
    /** App configuration - external AI settings */
    private final AppConfig cfg;

    /**
     * External AI provider ile chat completion yapar
     * 
     * RAG WORKFLOW'DA KULLANIM:
     * 1. System prompt (specialPrompt): RAG behavior guidelines
     * 2. User content: Question + retrieved context 
     * 3. Model selection: Configuration'dan veya runtime parameter
     * 4. Temperature: Factual responses için düşük değer
     * 5. MaxTokens: Response length limitation
     * 
     * API REQUEST MAPPING:
     * - content: User prompt (question + context)
     * - specialPrompt: System prompt (AI behavior instructions)
     * - model: LLM model identifier
     * - maxTokens: Response token limit
     * - temperature: Creativity control parameter
     * 
     * ERROR HANDLING:
     * - Network timeouts: Configuration'dan timeout değeri
     * - API errors: JSON response'da success=false check
     * - Model availability: External provider model support
     * - Rate limiting: External API quotas
     * 
     * PERFORMANCE CONSIDERATIONS:
     * - Async processing: Reactive Mono return type
     * - Timeout configuration: Long model inference times
     * - Connection pooling: WebClient connection reuse
     * - Retry logic: Network resilience (opsiyonel)
     * 
     * @param systemPrompt AI behavior instructions (specialPrompt field)
     * @param userContent User question + retrieved context (content field)
     * @return Mono<String> AI-generated response text
     */
    public Mono<String> chat(String systemPrompt, String userContent) {
        // External AI configuration validation
        if (cfg.getExternalAI() == null) {
            return Mono.error(new IllegalStateException("External AI configuration not found"));
        }
        
        var config = cfg.getExternalAI();
        
        // Request JSON payload oluştur (Postman format'ına uygun)
        var requestNode = JsonNodeFactory.instance.objectNode();
        requestNode.put("content", userContent);          // User prompt + context
        requestNode.put("specialPrompt", systemPrompt);   // System prompt  
        requestNode.put("model", config.getModel());      // Model identifier
        requestNode.put("maxTokens", config.getMaxTokens()); // Response limit
        requestNode.put("temperature", config.getTemperature()); // Creativity control
        
        // WebClient instance oluştur (per-request)
        WebClient webClient = webClientBuilder
            .baseUrl(config.getApiUrl()) // External AI API base URL
            .build();
        
        // HTTP POST request yap
        return webClient.post()
            .bodyValue(requestNode)     // JSON request body
            .retrieve()                 // Execute HTTP request
            .bodyToMono(JsonNode.class) // Parse JSON response
            .timeout(Duration.ofMillis(config.getTimeoutMs())) // Configurable timeout
            .map(this::extractResponseContent) // Extract AI response text
            .onErrorMap(ex -> new RuntimeException("External AI API call failed: " + ex.getMessage(), ex));
    }
    
    /**
     * External AI API response'undan content text'ini extract eder
     * 
     * RESPONSE VALIDATION:
     * - success field check: API call başarılı mı?
     * - errorMessage field: Hata durumunda detay mesaj
     * - content field: Actual AI-generated response
     * 
     * ERROR SCENARIOS:
     * - success=false: API level error
     * - Missing content: Response format error
     * - Empty content: Model generation failure
     * 
     * @param responseJson External AI API JSON response
     * @return String AI-generated content text
     * @throws RuntimeException API error veya invalid response durumunda
     */
    private String extractResponseContent(JsonNode responseJson) {
        // API success status check
        JsonNode successNode = responseJson.get("success");
        if (successNode != null && !successNode.asBoolean()) {
            // Error scenario: API returned success=false
            JsonNode errorNode = responseJson.get("errorMessage");
            String errorMessage = errorNode != null ? errorNode.asText() : "Unknown error";
            throw new RuntimeException("External AI API error: " + errorMessage);
        }
        
        // Extract AI response content
        JsonNode contentNode = responseJson.get("content");
        if (contentNode == null || contentNode.isNull()) {
            throw new RuntimeException("External AI API response missing content field");
        }
        
        String content = contentNode.asText();
        if (content == null || content.trim().isEmpty()) {
            throw new RuntimeException("External AI API returned empty content");
        }
        
        return content;
    }
}
