# 🚀 Ekşi Duyuru RAG Knowledge Base API

> **Spring Boot 3.x + Java 21 RAG (Retrieval-Augmented Generation) Backend Service**

Bu proje, Ekşi Duyuru scraper tarafından toplanan verileri **RAG (Retrieval-Augmented Generation)** sistemi olarak kullanmak için geliştirilmiş Spring Boot backend servisidir. Ollama LLM ve Qdrant vector database entegrasyonu ile akıllı soru-cevap sistemi sağlar.

## ✨ RAG System Features

### 🧠 **AI-Powered Q&A Engine**
- **Hybrid LLM Support**: Local Ollama + External AI providers
- **External AI Integration**: DeepSeek, GPT-4, Claude support via configurable API
- **Semantic Search**: Vector-based content retrieval
- **Context-Aware Responses**: Source-referenced answers
- **Turkish Language Support**: Optimized for Turkish content

### 📊 **Vector Database Integration**
- **Qdrant Vector DB**: High-performance vector storage
- **Text Embeddings**: nomic-embed-text model integration
- **Chunking Strategy**: Smart text segmentation (2500 chars, 250 overlap)
- **Similarity Search**: Cosine similarity matching

### 🌐 **Modern API Architecture**
- **Spring Boot 3.3.2**: Latest framework version
- **Java 21**: Modern Java features (records, text blocks, pattern matching)
- **WebFlux**: Reactive programming support
- **JSON Processing**: Structured data ingestion

## 📁 Project Structure

```
spring-boot-backend/                          # 🚀 RAG Backend Service
├── 📜 README.md                              # Bu dosya - proje dokümantasyonu
├── 📦 pom.xml                                # Maven configuration & dependencies
├── 🐳 Dockerfile                             # Docker container configuration
│
├── 📂 src/main/java/com/acme/kb/            # Java source code
│   ├── 🚀 KbApplication.java                # Spring Boot main application
│   │
│   ├── 📊 config/
│   │   └── AppConfig.java                   # Application configuration & WebClient beans
│   │
│   ├── 🌐 controller/                       # REST API Controllers
│   │   ├── AskController.java               # Q&A endpoint (/ask)
│   │   ├── IngestController.java            # File ingest endpoint (/ingest)
│   │   └── IngestJsonController.java        # 🆕 JSON ingest endpoint (/ingestJson)
│   │
│   ├── 🔧 service/                          # Business Logic Services
│   │   ├── RagService.java                  # Core RAG logic (search + generate)
│   │   ├── ChunkService.java                # Text chunking service
│   │   └── ParseService.java                # Document parsing service
│   │
│   └── 📡 client/                           # External Service Clients
│       ├── OllamaClient.java                # Ollama LLM API client
│       ├── ExternalAIClient.java            # 🆕 External AI provider client (DeepSeek, etc.)
│       └── QdrantClient.java                # Qdrant Vector DB client
│
├── 📂 src/main/resources/
│   └── application.yaml                     # Application configuration
│
└── 📂 target/                               # Maven build output
    └── kb-api-0.0.1-SNAPSHOT.jar           # Executable JAR file
```

## 🎯 API Endpoints

### 🆕 **JSON Data Ingestion (Ekşi Duyuru Integration)**

#### **POST /ingestJson**
Ekşi Duyuru scraper'dan gelen JSON verilerini RAG sistemine aktarır.

**Request Format:**
```json
[
  {
    "id": "47823",
    "title": "yapay zeka gelişmeleri 2024",
    "category": "teknoloji",
    "question": "2024 yılında yapay zeka alanında yaşanan önemli gelişmeler nelerdir?",
    "url": "https://eksiduyuru.com/entry/47823",
    "answers": [
      {
        "text": "GPT-4 ve benzeri modellerin gelişimi dikkat çekici...",
        "author": "ai_researcher",
        "date": "2024-03-15T11:45:00",
        "vote_count": 12
      }
    ]
  }
]
```

**Response:**
```json
{
  "upsertedDocs": 1,
  "chunks": 3
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8081/ingestJson \
  -H "Content-Type: application/json" \
  -d '[
    {
      "title": "AI Developments 2024",
      "question": "What are the key AI developments in 2024?",
      "answers": [
        {"text": "GPT-4 and similar models show significant progress..."}
      ]
    }
  ]'
```

### 🤖 **AI-Powered Q&A**

#### **POST /ask**
RAG sisteminden akıllı soru-cevap hizmeti alır.

**Request:**
```json
{
  "question": "2024 yılında yapay zeka alanında neler oldu?"
}
```

**Response:**
```json
{
  "answer": "2024 yılında yapay zeka alanında GPT-4 ve benzeri büyük dil modellerinin gelişimi dikkat çekici olmuştur. Bu modeller daha gelişmiş doğal dil anlama ve üretme yetenekleri göstermektedir...",
  "sources": [
    {
      "id": "47823:0",
      "title": "yapay zeka gelişmeleri 2024",
      "url": "https://eksiduyuru.com/entry/47823",
      "score": 0.87
    }
  ]
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8081/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Yapay zeka konusunda ne biliyorsun?"}'
```

### 📄 **File Upload (Legacy)**

#### **POST /ingest**
PDF ve text dosyalarını sisteme yükler.

```bash
curl -X POST http://localhost:8081/ingest \
  -F "file=@document.pdf"
```

## ⚙️ Configuration

### **application.yaml**
```yaml
server:
  port: ${SERVER_PORT:8081}

kb:
  ollamaUrl: ${OLLAMA_URL:http://localhost:11434}
  qdrantUrl: ${QDRANT_URL:http://localhost:6333}
  collection: kb_chunks
  topK: 6
  chunkSizeChars: 2500
  chunkOverlapChars: 250
  
  # LLM Provider Configuration
  llmProvider: ${LLM_PROVIDER:external}  # "ollama" or "external"
  
  externalAI:
    apiUrl: ${EXTERNAL_AI_URL:http://localhost:8082/ai-provider/api/ai/generate}
    model: ${EXTERNAL_AI_MODEL:huggingface/deepseek/deepseek-v3-0324}
    maxTokens: ${EXTERNAL_AI_MAX_TOKENS:1000}
    temperature: ${EXTERNAL_AI_TEMPERATURE:0.2}
    timeoutMs: ${EXTERNAL_AI_TIMEOUT:30000}
```

### **Environment Variables**
```bash
# Server Configuration
export SERVER_PORT=8081

# Ollama LLM Service
export OLLAMA_URL=http://localhost:11434

# Qdrant Vector Database
export QDRANT_URL=http://localhost:6333
```

## 🚀 Getting Started

### **1. Prerequisites**

#### **Java Development Kit**
```bash
# Java 21 gerekli
java -version
# Çıktı: openjdk version "21.0.x"
```

#### **External Services**

**Ollama LLM Service:**
```bash
# Ollama kurulumu (macOS)
brew install ollama

# Ollama servisini başlat
ollama serve

# Gerekli modelleri indirin
ollama pull llama3:8b
ollama pull nomic-embed-text
```

**Qdrant Vector Database:**
```bash
# Docker ile Qdrant başlatma
docker run -p 6333:6333 qdrant/qdrant:latest

# Veya Docker Compose ile
echo "version: '3.8'
services:
  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - \"6333:6333\"
    volumes:
      - qdrant_data:/qdrant/storage
volumes:
  qdrant_data:" > docker-compose.yml

docker-compose up -d
```

### **2. Build & Run**

#### **Maven Build**
```bash
# Proje dizinine git
cd spring-boot-backend

# Dependency'leri yükle ve compile et
mvn clean compile

# JAR file oluştur
mvn clean package -DskipTests

# Uygulamayı çalıştır
java -jar target/kb-api-0.0.1-SNAPSHOT.jar
```

#### **Development Mode**
```bash
# Spring Boot dev server
mvn spring-boot:run

# Custom port ile
SERVER_PORT=8082 mvn spring-boot:run
```

### **3. Health Check**
```bash
# Uygulama durumunu kontrol et
curl http://localhost:8081/actuator/health

# Service availability
curl http://localhost:8081/actuator/info
```

## 🔧 Technical Architecture

### **RAG Pipeline Flow**

```mermaid
graph TD
    A[JSON Data from Scraper] --> B[IngestJsonController]
    B --> C[ChunkService: Text Splitting]
    C --> D[OllamaClient: Generate Embeddings]
    D --> E[QdrantClient: Store Vectors]
    
    F[User Question] --> G[AskController]
    G --> H[OllamaClient: Question Embedding]
    H --> I[QdrantClient: Similarity Search]
    I --> J[RagService: Context Assembly]
    J --> K[OllamaClient: Generate Answer]
    K --> L[Structured Response with Sources]
```

### **Data Processing Workflow**

1. **Ingestion Phase**:
   - JSON data received from Ekşi Duyuru scraper
   - Text content extracted and cleaned
   - Content split into overlapping chunks (2500 chars)
   - Each chunk embedded using nomic-embed-text
   - Vectors stored in Qdrant with metadata

2. **Query Phase**:
   - User question embedded using same model
   - Similarity search in vector database
   - Top-K relevant chunks retrieved
   - Context assembled with source information
   - LLM generates contextual answer
   - Response includes answer + source references

### **Key Components**

#### **🔧 ChunkService**
```java
// Smart text chunking with overlap
public List<String> split(String text) {
    int size = cfg.getChunkSizeChars();     // 2500 chars
    int overlap = cfg.getChunkOverlapChars(); // 250 chars overlap
    // Implementation ensures no sentence breaking
}
```

#### **📡 OllamaClient**
```java
// Embedding generation
public Mono<float[]> embed(String text) {
    // Uses nomic-embed-text model
    // Returns 768-dimensional vector
}

// Chat completion
public Mono<String> chat(String system, String user) {
    // Uses llama3:8b model
    // Supports Turkish language
}
```

#### **📊 QdrantClient**
```java
// Vector storage and search
public record QPoint(String id, float[] vector, Map<String,Object> payload) {}
public record SearchHit(String id, double score, Map<String,Object> payload) {}

// Cosine similarity search
public Mono<List<SearchHit>> search(float[] query, int topK)
```

## 🐳 Docker Deployment

### **Dockerfile**
```dockerfile
FROM openjdk:21-jdk-slim

WORKDIR /app
COPY target/kb-api-0.0.1-SNAPSHOT.jar app.jar

EXPOSE 8081

ENTRYPOINT ["java", "-jar", "app.jar"]
```

### **Build & Run**
```bash
# Docker image oluştur
docker build -t eksiduyuru-rag-api .

# Container çalıştır
docker run -p 8081:8081 \
  -e OLLAMA_URL=http://host.docker.internal:11434 \
  -e QDRANT_URL=http://host.docker.internal:6333 \
  eksiduyuru-rag-api
```

### **Docker Compose Setup**
```yaml
version: '3.8'
services:
  rag-api:
    build: .
    ports:
      - "8081:8081"
    environment:
      - OLLAMA_URL=http://ollama:11434
      - QDRANT_URL=http://qdrant:6333
    depends_on:
      - qdrant
      - ollama

  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"
    volumes:
      - qdrant_data:/qdrant/storage

  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama

volumes:
  qdrant_data:
  ollama_data:
```

## 🔄 Integration with Python Scraper

### **Automatic RAG Integration**

Python scraper'ın yeni `/api/v1/crawl-and-send` endpoint'i bu Spring Boot RAG sistemini hedefleyebilir:

```bash
# Python scraper -> Spring Boot RAG
curl -X POST \
  -H "Authorization: Bearer admin123" \
  -H "Content-Type: application/json" \
  -d '{
    "target_api": "http://localhost:8081/ingestJson",
    "pages": 10,
    "delay": 1.0
  }' \
  http://localhost:8000/api/v1/crawl-and-send
```

### **Data Flow Pipeline**
```
Ekşi Duyuru Website
    ↓ (Web Scraping)
Python Scraper
    ↓ (JSON Data)
Spring Boot RAG API (/ingestJson)
    ↓ (Text Chunking + Embedding)
Qdrant Vector Database
    ↓ (Similarity Search)
Ollama LLM
    ↓ (Context-Aware Answer)
User Q&A Interface
```

## 🧪 Testing & Development

### **End-to-End RAG Testing**
📄 **[../END_TO_END_RAG_TEST_GUIDE.md](../END_TO_END_RAG_TEST_GUIDE.md)** - Complete production testing guide

### **Unit Testing**
```bash
# Run all tests
mvn test

# Run specific test class
mvn test -Dtest=RagServiceTest

# Integration tests
mvn verify
```

### **Manual Testing**

#### **Test Data Ingestion**
```bash
# Test JSON ingestion
curl -X POST http://localhost:8081/ingestJson \
  -H "Content-Type: application/json" \
  -d '[{
    "title": "Test Entry",
    "question": "Bu bir test sorusudur",
    "answers": [{"text": "Bu da test cevabıdır"}]
  }]'
```

#### **Test Q&A**
```bash
# Test question answering
curl -X POST http://localhost:8081/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Test hakkında ne biliyorsun?"}'
```

### **Development Tools**

#### **Hot Reload**
```bash
# Spring Boot DevTools (add to pom.xml)
mvn spring-boot:run

# File changes trigger automatic restart
```

#### **Debugging**
```bash
# Debug mode
mvn spring-boot:run -Dspring-boot.run.jvmArguments="-Xdebug -Xrunjdwp:transport=dt_socket,server=y,suspend=n,address=5005"
```

## 🚨 Troubleshooting

### **Common Issues**

#### **1. Java Version Mismatch**
```bash
# Error: Unsupported class file major version
# Solution: Install Java 21
brew install openjdk@21
export JAVA_HOME=/opt/homebrew/opt/openjdk@21
```

#### **2. Lombok Not Working**
```bash
# Error: Cannot find symbol method getXxx()
# Solution: Enable annotation processing in IDE
# IntelliJ: Settings -> Build -> Compiler -> Annotation Processors -> Enable
```

#### **3. Port Already in Use**
```bash
# Error: Port 8081 already in use
# Solution: Change port or kill existing process
lsof -i :8081
kill -9 <PID>

# Or use different port
SERVER_PORT=8082 java -jar target/kb-api-0.0.1-SNAPSHOT.jar
```

#### **4. Ollama Connection Failed**
```bash
# Error: Connection refused to Ollama
# Solution: Start Ollama service
ollama serve

# Verify models are available
ollama list
ollama pull llama3:8b
ollama pull nomic-embed-text
```

#### **5. Qdrant Connection Failed**
```bash
# Error: Connection refused to Qdrant
# Solution: Start Qdrant service
docker run -p 6333:6333 qdrant/qdrant:latest

# Verify Qdrant is running
curl http://localhost:6333/collections
```

### **Health Checks**

```bash
# Application health
curl http://localhost:8081/actuator/health

# Ollama health
curl http://localhost:11434/api/version

# Qdrant health
curl http://localhost:6333/cluster
```

### **Logging Configuration**

```yaml
# application.yaml
logging:
  level:
    com.acme.kb: DEBUG
    org.springframework.web: DEBUG
  pattern:
    console: "%d{HH:mm:ss.SSS} [%thread] %-5level %logger{36} - %msg%n"
```

## 📈 Performance Optimization

### **Memory Tuning**
```bash
# JVM memory settings
java -Xms512m -Xmx2g -jar target/kb-api-0.0.1-SNAPSHOT.jar

# Garbage collection tuning
java -XX:+UseG1GC -XX:G1HeapRegionSize=16m -jar target/kb-api-0.0.1-SNAPSHOT.jar
```

### **Vector Database Optimization**
```bash
# Qdrant performance settings
# - Index type: HNSW (default)
# - Distance metric: Cosine
# - Vector dimension: 768 (nomic-embed-text)
```

### **Chunking Strategy**
```yaml
# Optimal settings for Turkish content
kb:
  chunkSizeChars: 2500    # ~500 words in Turkish
  chunkOverlapChars: 250  # 10% overlap for context preservation
```

## 🔮 Future Enhancements

### **Planned Features (v2.0)**
- [ ] **Multi-model Support**: GPT-4, Claude, Gemini integrations
- [ ] **Advanced Chunking**: Semantic chunking based on content structure
- [ ] **Caching Layer**: Redis cache for frequent queries
- [ ] **Rate Limiting**: API throttling and quota management
- [ ] **User Management**: Authentication and user-specific knowledge bases
- [ ] **Analytics Dashboard**: Usage metrics and performance monitoring

### **AI/ML Enhancements**
- [ ] **Hybrid Search**: Combine semantic and keyword search
- [ ] **Conversation Memory**: Multi-turn dialogue support
- [ ] **Content Classification**: Auto-tagging and categorization
- [ ] **Quality Scoring**: Content relevance and accuracy metrics
- [ ] **Custom Embeddings**: Domain-specific embedding models

### **Integration Improvements**
- [ ] **GraphQL API**: Flexible query interface
- [ ] **WebSocket Support**: Real-time Q&A streaming
- [ ] **Webhook System**: Event-driven notifications
- [ ] **Batch Processing**: Bulk data ingestion optimization

## 📄 License & Contributing

### **License**
Bu proje eğitim ve araştırma amaçlı geliştirilmiştir. Production kullanımı için gerekli lisansları kontrol edin.

### **Contributing**
1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 📈 Success Metrics

- **✅ Modern Java Stack**: Java 21 + Spring Boot 3.x
- **✅ RAG Implementation**: Complete Retrieval-Augmented Generation pipeline
- **✅ Vector Database**: Qdrant integration with embeddings
- **✅ LLM Integration**: Ollama local model support
- **✅ Production Ready**: Docker support and health monitoring
- **✅ Ekşi Duyuru Compatible**: Seamless integration with Python scraper

---

**🚀 Ekşi Duyuru RAG Knowledge Base API - Modern AI-powered Q&A system for Turkish content!**

**Powered by**: Spring Boot 3.x, Java 21, Ollama, Qdrant  
**Version**: 1.0.0 - Initial RAG Implementation  
**Last Updated**: 2024  
**AI-Ready**: ✅ Vector search, LLM integration, Turkish language support
