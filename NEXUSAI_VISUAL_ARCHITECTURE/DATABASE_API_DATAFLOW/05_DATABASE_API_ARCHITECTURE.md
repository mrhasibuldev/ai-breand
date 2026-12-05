# NexusAI Database & API Architecture

## Database ERD (Logical Model)

```mermaid
erDiagram
    USERS ||--o{ CONVERSATIONS : has
    USERS ||--o{ MESSAGES : sends
    USERS ||--o{ USER_MEMORY : owns
    USERS ||--o{ TASKS : initiates
    USERS ||--o{ AGENT_RUNS : authorizes
    
    CONVERSATIONS ||--o{ MESSAGES : contains
    CONVERSATIONS ||--o{ SHORT_TERM_MEMORY : stores
    CONVERSATIONS ||--o{ TASKS : contains
    
    MESSAGES ||--o{ EPISODIC_MEMORY : records
    MESSAGES ||--o{ MULTIMODAL_REFERENCES : links
    
    USER_MEMORY ||--o{ LONG_TERM_MEMORY : includes
    USER_MEMORY ||--o{ SEMANTIC_MEMORY : contains
    USER_MEMORY ||--o{ PROCEDURAL_MEMORY : stores
    
    KNOWLEDGE ||--o{ KNOWLEDGE_ENTITIES : contains
    KNOWLEDGE ||--o{ KNOWLEDGE_RELATIONSHIPS : defines
    
    MODEL_REGISTRY ||--o{ MODEL_VERSIONS : has
    MODEL_REGISTRY ||--o{ MODEL_CHECKPOINTS : stores
    
    AGENT_REGISTRY ||--o{ AGENT_RUNS : executes
    AGENT_REGISTRY ||--o{ SKILL_REGISTRY : uses
    
    TASKS ||--o{ TASK_MEMORY : tracks
    TASKS ||--o{ AGENT_RUNS : delegated to
    
    AUDIT_LOG ||--o{ API_REQUESTS : logs
    AUDIT_LOG ||--o{ MODEL_INFERENCE : tracks
    AUDIT_LOG ||--o{ AGENT_EXECUTION : records
    
    USERS {
        uuid PK
        email UK
        password_hash
        created_at
        updated_at
    }
    
    CONVERSATIONS {
        uuid PK
        user_id FK
        title
        created_at
        updated_at
    }
    
    MESSAGES {
        uuid PK
        conversation_id FK
        user_id FK
        role
        content
        model_used
        created_at
    }
    
    MODEL_REGISTRY {
        id PK
        model_name
        model_type
        specialization
        status
    }
    
    USER_MEMORY {
        uuid PK
        user_id FK
        memory_type
        content
        metadata
        created_at
    }
    
    KNOWLEDGE {
        uuid PK
        entity_type
        entity_name
        attributes
        source
        confidence
    }
    
    AGENT_REGISTRY {
        id PK
        agent_name
        agent_type
        capabilities
        permissions
    }
    
    AUDIT_LOG {
        uuid PK
        event_type
        user_id FK
        resource_id
        action
        timestamp
    }
```

## Data Flow Diagram (DFD)

```mermaid
graph TB
    USER[User] --> UI[Web/Mobile Interface]
    UI --> API[API Gateway]
    
    API --> AUTH[Authentication Service]
    API --> CB[Central Brain]
    API --> DB[(PostgreSQL Database)]
    
    CB --> MODEL[ML Service]
    CB --> MEMORY[Memory System]
    CB --> KNOWLEDGE[Knowledge System]
    CB --> AGENT[Agent System]
    
    MODEL --> MODEL_REG[Model Registry]
    MODEL_REG --> CHECKPOINTS[Model Storage]
    
    MEMORY --> DB
    KNOWLEDGE --> DB
    AGENT --> DB
    
    API --> AUDIT[Audit Logging]
    AUDIT --> DB
    
    UI --> FS[File Storage]
    AGENT --> FS
    
    classDef user fill:#2ECC71,stroke:#27AE60
    classDef api fill:#3498DB,stroke:#2980B9
    classDef brain fill:#9B59B6,stroke:#6C3483
    classDef data fill:#E67E22,stroke:#D68910
    
    class USER user
    class UI,AUTH,API api
    class CB,MODEL,MEMORY,KNOWLEDGE,AGENT brain
    class DB,CHECKPOINTS,FS,AUDIT data
```

## API Architecture

```mermaid
graph TB
    subgraph API_LAYER[API Layer]
        GATEWAY[API Gateway]
        AUTH[Auth Middleware]
        RATE[Rate Limiter]
    end
    
    subgraph ENDPOINTS[API Endpoints]
        CONV[Conversation Endpoints]
        MSG[Message Endpoints]
        USER[User Endpoints]
        MODEL[Model Endpoints]
        MEMORY[Memory Endpoints]
        AGENT[Agent Endpoints]
        ADMIN[Admin Endpoints]
    end
    
    subgraph SERVICES[Backend Services]
        WEB[Web Server]
        API_SVC[API Server]
        ML_SVC[ML Service]
    end
    
    USER[User] --> GATEWAY
    GATEWAY --> AUTH
    AUTH --> RATE
    RATE --> ENDPOINTS
    
    ENDPOINTS --> API_SVC
    ENDPOINTS --> ML_SVC
    
    API_SVC --> DB[(Database)]
    ML_SVC --> MODEL_REG[Model Registry]
    
    classDef gateway fill:#E74C3C,stroke:#C0392B
    classDef endpoint fill:#3498DB,stroke:#2980B9
    classDef service fill:#2ECC71,stroke:#27AE60
    
    class GATEWAY,AUTH,RATE gateway
    class CONV,MSG,USER,MEMORY,AGENT,ADMIN endpoint
    class WEB,API_SVC,ML_SVC service
```

## Service Communication Diagram

```mermaid
graph LR
    WEB[Web Server:3000] --> API[API Server:4000]
    API --> ML[ML Service:8000]
    API --> DB[(PostgreSQL)]
    
    API --> STAGE_C7[Stage C7:8003]
    
    WEB --> USER_USERS[User Browser]
    
    classDef service fill:#3498DB,stroke:#2980B9
    classDef database fill:#E67E22,stroke:#D68910
    
    class WEB,API,ML,STAGE_C7 service
    class DB database
```

## Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant API
    participant Auth
    participant DB
    
    User->>UI: Login Request
    UI->>API: POST /auth/login
    API->>Auth: Validate Credentials
    Auth->>DB: Query User
    DB-->>Auth: User Record
    Auth->>Auth: Verify Password
    Auth-->>API: JWT Token
    API-->>UI: JWT Token
    UI->>UI: Store Token
    UI-->>User: Login Success
    
    User->>UI: Protected Request
    UI->>API: Request with JWT
    API->>Auth: Validate JWT
    Auth-->>API: User Context
    API->>DB: Execute Query
    DB-->>API: Data
    API-->>UI: Response
    UI-->>User: Response
```

## File and Multimodal Data Flow

```mermaid
graph TB
    USER[User] --> UPLOAD[File Upload]
    UPLOAD --> VALIDATE[File Validation]
    VALIDATE --> STORE[File Storage]
    STORE --> PROCESS[Multimodal Processing]
    PROCESS --> VISION[Vision Processing]
    PROCESS --> AUDIO[Audio Processing]
    PROCESS --> VIDEO[Video Processing]
    
    VISION --> REF[Create Reference]
    AUDIO --> REF
    VIDEO --> REF
    
    REF --> MEM[Multimodal Memory]
    MEM --> DB[(Database)]
    
    RETRIEVE[Retrieval Request] --> MEM
    MEM --> RETRIEVE
    RETRIEVE --> FS[Retrieve from Storage]
    FS --> RETRIEVE
    RETRIEVE --> USER
    
    classDef process fill:#3498DB,stroke:#2980B9
    classDef storage fill:#E67E22,stroke:#D68910
    classDef database fill:#2ECC71,stroke:#27AE60
    
    class UPLOAD,VALIDATE,PROCESS,VISION,AUDIO,VIDEO process
    class STORE,FS storage
    class DB database
```

## Database Domain Map

```mermaid
mindmap
    root((NexusAI Database))
        User Domain
            Users
            User Memory
            User Preferences
        Conversation Domain
            Conversations
            Messages
            Short-Term Memory
        Memory Domain
            Long-Term Memory
            Episodic Memory
            Semantic Memory
            Procedural Memory
            Task Memory
            Multimodal Memory
        Knowledge Domain
            Knowledge Repository
            Knowledge Entities
            Knowledge Relationships
        Model Domain
            Model Registry
            Model Versions
            Model Checkpoints
        Agent Domain
            Agent Registry
            Agent Runs
            Skill Registry
        Audit Domain
            Audit Log
            API Requests
            Model Inference
            Agent Execution
```

## Status
- **Database Tables:** 46 designed and migrated
- **Live Verification:** BLOCKED (Neon console access required)
- **API Endpoints:** Implemented
- **Services:** 4/4 running (historically reported)
