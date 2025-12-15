# System Architecture Diagrams

## 1. High-Level System Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        A[Borrowing History<br/>CSV/JSON]
        B[Electronic Card Catalog<br/>Metadata]
    end
    
    subgraph "Data Processing Layer"
        C[Data Ingestion Service]
        D[Data Cleaning & Normalization]
        E[Feature Extraction]
        F[Embedding Generation]
    end
    
    subgraph "Storage Layer"
        G[(User-Item Matrix)]
        H[(Book Embeddings<br/>Vector Store)]
        I[(Book Metadata<br/>Database)]
    end
    
    subgraph "Recommendation Engine"
        J[Collaborative Filtering<br/>Module]
        K[Content-Based<br/>Module]
        L[Hybrid Orchestrator]
    end
    
    subgraph "LLM Enhancement Service"
        M[Preference Extractor]
        N[Explanation Generator]
        O[Semantic Matcher]
    end
    
    subgraph "API Layer"
        P[REST API<br/>FastAPI]
        Q[Web Interface]
    end
    
    subgraph "External Services"
        R[LLM API<br/>OpenAI/Anthropic]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    E --> I
    F --> H
    
    G --> J
    H --> K
    I --> K
    J --> L
    K --> L
    
    L --> M
    M --> R
    R --> N
    N --> O
    O --> P
    P --> Q
```

## 2. Recommendation Flow

```mermaid
sequenceDiagram
    participant L as Librarian
    participant API as API Layer
    participant CF as Collaborative Filtering
    participant CB as Content-Based
    participant Hybrid as Hybrid Orchestrator
    participant LLM as LLM Service
    participant DB as Database
    
    L->>API: Request recommendations for Student X
    API->>DB: Fetch student borrowing history
    DB-->>API: Return history
    
    par Parallel Processing
        API->>CF: Get collaborative recommendations
        CF->>DB: Query similar students
        DB-->>CF: Return similar students' books
        CF-->>API: Collaborative scores
    and
        API->>CB: Get content-based recommendations
        CB->>DB: Query book embeddings
        DB-->>CB: Return similar books
        CB-->>API: Content-based scores
    end
    
    API->>Hybrid: Combine scores
    Hybrid-->>API: Top candidates
    
    API->>LLM: Enhance with explanations
    LLM->>LLM: Extract preferences from history
    LLM->>LLM: Generate explanations
    LLM-->>API: Enhanced recommendations
    
    API-->>L: Return recommendations with explanations
```

## 3. Data Flow Architecture

```mermaid
flowchart LR
    subgraph "Input Data"
        A1[Borrowing History<br/>student_id, book_id, date]
        A2[Catalog Data<br/>book_id, title, author, genre, description]
    end
    
    subgraph "Processing"
        B1[Data Cleaning]
        B2[Feature Engineering]
        B3[Embedding Generation]
    end
    
    subgraph "Storage"
        C1[(Interaction Matrix)]
        C2[(Book Embeddings)]
        C3[(Metadata DB)]
    end
    
    subgraph "Recommendation"
        D1[CF Engine]
        D2[CB Engine]
        D3[Hybrid Scorer]
    end
    
    subgraph "Enhancement"
        E1[LLM Service]
        E2[Explanation Generator]
    end
    
    A1 --> B1
    A2 --> B1
    B1 --> B2
    B2 --> B3
    B2 --> C1
    B3 --> C2
    B2 --> C3
    
    C1 --> D1
    C2 --> D2
    C3 --> D2
    D1 --> D3
    D2 --> D3
    D3 --> E1
    E1 --> E2
```

## 4. Component Interaction Diagram

```mermaid
graph LR
    subgraph "User Interface"
        UI[Web Interface]
    end
    
    subgraph "Application Layer"
        API[FastAPI Server]
        REC[Recommendation Service]
    end
    
    subgraph "Business Logic"
        CF[Collaborative Filtering]
        CB[Content-Based Filtering]
        HYB[Hybrid Orchestrator]
        LLM_SVC[LLM Enhancement]
    end
    
    subgraph "Data Layer"
        VDB[(Vector Database)]
        SQL[(SQL Database)]
        CACHE[(Cache)]
    end
    
    subgraph "External"
        LLM_API[LLM API]
    end
    
    UI --> API
    API --> REC
    REC --> CF
    REC --> CB
    CF --> SQL
    CB --> VDB
    CB --> SQL
    CF --> HYB
    CB --> HYB
    HYB --> LLM_SVC
    LLM_SVC --> CACHE
    LLM_SVC --> LLM_API
    LLM_API --> LLM_SVC
    LLM_SVC --> API
    API --> UI
```

## 5. Deployment Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        LIB[Librarian Workstation]
        STUD[Student Portal<br/>Future]
    end
    
    subgraph "Load Balancer"
        LB[NGINX]
    end
    
    subgraph "Application Servers"
        APP1[API Server 1]
        APP2[API Server 2]
    end
    
    subgraph "Data Layer"
        DB[(PostgreSQL<br/>Primary)]
        DB_REPLICA[(PostgreSQL<br/>Replica)]
        VECTOR[(Vector DB<br/>ChromaDB)]
        REDIS[(Redis Cache)]
    end
    
    subgraph "Background Jobs"
        WORKER[Data Processing<br/>Worker]
        EMBED[Embedding<br/>Generator]
    end
    
    subgraph "External Services"
        LLM[LLM API]
    end
    
    LIB --> LB
    STUD --> LB
    LB --> APP1
    LB --> APP2
    APP1 --> DB
    APP2 --> DB
    APP1 --> VECTOR
    APP2 --> VECTOR
    APP1 --> REDIS
    APP2 --> REDIS
    
    DB --> DB_REPLICA
    
    WORKER --> DB
    EMBED --> VECTOR
    EMBED --> LLM
    
    APP1 --> LLM
    APP2 --> LLM
```

## 6. Recommendation Algorithm Flow

```mermaid
flowchart TD
    START([Student Query]) --> GET_HISTORY[Get Student Reading History]
    GET_HISTORY --> HAS_HISTORY{Has History?}
    
    HAS_HISTORY -->|Yes| CF[Collaborative Filtering]
    HAS_HISTORY -->|No| NEW_STUDENT[New Student Handler]
    
    CF --> CF_SCORES[Generate CF Scores]
    
    GET_HISTORY --> CB[Content-Based Filtering]
    CB --> CB_SCORES[Generate CB Scores]
    
    NEW_STUDENT --> POPULAR[Popular Books by Grade]
    POPULAR --> CB_SCORES
    
    CF_SCORES --> HYBRID[Hybrid Orchestrator]
    CB_SCORES --> HYBRID
    
    HYBRID --> COMBINE[Weighted Combination]
    COMBINE --> TOP_N[Select Top N Candidates]
    
    TOP_N --> LLM_PREP[Prepare LLM Context]
    LLM_PREP --> LLM_CALL[Call LLM Service]
    LLM_CALL --> EXTRACT[Extract Preferences]
    EXTRACT --> EXPLAIN[Generate Explanations]
    EXPLAIN --> RANK[Final Ranking]
    RANK --> RETURN([Return Recommendations])
```

## 7. LLM Enhancement Process

```mermaid
sequenceDiagram
    participant Engine as Recommendation Engine
    participant LLM as LLM Service
    participant Cache as Response Cache
    participant API as LLM API
    
    Engine->>LLM: Request enhancement for recommendations
    LLM->>Cache: Check for cached response
    Cache-->>LLM: Cache miss
    
    LLM->>LLM: Prepare prompt with:<br/>- Student history<br/>- Top candidates<br/>- Book metadata
    
    LLM->>API: Send enhancement request
    API-->>LLM: Return enhanced data
    
    LLM->>LLM: Parse response:<br/>- Extract preferences<br/>- Generate explanations<br/>- Semantic scores
    
    LLM->>Cache: Store in cache
    LLM-->>Engine: Return enhanced recommendations
    
    Note over Engine,API: Caching reduces API calls<br/>and improves response time
```

## Key Design Decisions

### 1. Hybrid Approach
- **Rationale**: Combines strengths of multiple techniques
- **Trade-off**: More complex but more accurate

### 2. LLM as Enhancement Layer
- **Rationale**: LLMs excel at understanding context and generating explanations
- **Trade-off**: Adds latency and cost, but significantly improves user experience

### 3. Caching Strategy
- **Rationale**: Reduces LLM API costs and improves response time
- **Implementation**: Cache based on student history hash and candidate set

### 4. Vector Database for Embeddings
- **Rationale**: Fast similarity search for content-based recommendations
- **Alternative**: Could use traditional database with cosine similarity, but slower

### 5. Modular Architecture
- **Rationale**: Easy to swap components (e.g., different LLM providers)
- **Benefit**: Future-proof and maintainable

