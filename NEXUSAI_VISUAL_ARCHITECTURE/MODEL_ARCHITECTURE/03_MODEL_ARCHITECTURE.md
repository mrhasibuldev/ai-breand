# NexusAI Model Architecture

## Complete Model Ecosystem

```mermaid
graph TB
    subgraph MODEL_REGISTRY[Model Registry]
        MR[Model Registry Service]
        M1[Core-01<br/>🧠 General Intelligence<br/>📊 34M parameters<br/>🎯 Default fallback]
        M2[Core-02<br/>💬 Language & Conversational<br/>🌍 Trilingual<br/>🎯 Conversation routing]
        M3[Core-03<br/>🧮 Reasoning Specialist<br/>🔢 Math expert<br/>🎯 Logical tasks]
        M4[Core-04<br/>📚 Knowledge Intelligence<br/>🔍 Knowledge retrieval<br/>🎯 Factual queries]
        M5[MediumTransformer<br/>⚡ Lightweight<br/>📉 Low latency<br/>🎯 Edge deployment]
        M6[Core-01-34M<br/>🔬 Experimental<br/>📊 34M parameters<br/>🎯 Research candidate]
    end
    
    subgraph ROUTING[Model Routing System]
        ROUTER[Model Router A-03]
        SIMPLE[Simple Task Path]
        COMPLEX[Complex Task Path]
        MATH[Math Task Path]
        KNOWLEDGE[Knowledge Task Path]
    end
    
    subgraph COLLABORATION[Model Collaboration]
        COORD[Coordination A-04]
        AGGREG[Aggregation A-05]
        EVAL[Self-Evaluation B-12]
    end
    
    subgraph FUTURE[Future Models]
        VISION[Vision Models]
        AUDIO[Audio Models]
        VIDEO[Video Models]
        SPATIAL[Spatial Models]
    end
    
    ROUTER --> MR
    MR --> M1
    MR --> M2
    MR --> M3
    MR --> M4
    MR --> M5
    MR --> M6
    
    ROUTER --> SIMPLE
    ROUTER --> COMPLEX
    ROUTER --> MATH
    ROUTER --> KNOWLEDGE
    
    SIMPLE --> M2
    MATH --> M3
    KNOWLEDGE --> M4
    COMPLEX --> COORD
    
    COORD --> M2
    COORD --> M3
    COORD --> M4
    
    AGGREG --> COORD
    EVAL --> AGGREG
    
    ROUTER -.-> FUTURE
    
    classDef existing fill:#2ECC71,stroke:#27AE60
    classDef partial fill:#F39C12,stroke:#D68910
    classDef future fill:#E74C3C,stroke:#C0392B
    classDef system fill:#3498DB,stroke:#2980B9
    
    class M1,M2,M3,M4,M5,M6 existing
    class ROUTER,COORD,AGGREG,EVAL system
    class VISION,AUDIO,VIDEO,SPATIAL future
```

## Model-to-Brain Connection Graph

```mermaid
graph LR
    CB[Central Brain]
    A1[A-01 Task Understanding]
    A2[A-02 Capability Selection]
    A3[A-03 Model Routing]
    B2[B-02 Conversational]
    B3[B-03 Language]
    B4[B-04 Reasoning]
    B7[B-07 Memory]
    B8[B-08 Knowledge]
    
    M1[Core-01]
    M2[Core-02]
    M3[Core-03]
    M4[Core-04]
    M5[MediumTransformer]
    
    CB --> A3
    A3 --> M1
    A3 --> M2
    A3 --> M3
    A3 --> M4
    A3 --> M5
    
    M1 --> CB
    M2 --> B2
    M2 --> B3
    M3 --> B4
    M4 --> B8
    M2 --> B7
    M4 --> B7
    
    classDef brain fill:#9B59B6,stroke:#6C3483
    classDef models fill:#2ECC71,stroke:#27AE60
    
    class CB,A1,A2,A3,B2,B3,B4,B7,B8 brain
    class M1,M2,M3,M4,M5 models
```

## Multi-Model Collaboration Sequence

```mermaid
sequenceDiagram
    participant User
    participant A1 as A-01 Task Understanding
    participant A2 as A-02 Capability Selection
    participant A3 as A-03 Model Routing
    participant M2 as Core-02
    participant M3 as Core-03
    participant M4 as Core-04
    participant A4 as A-04 Coordination
    participant A5 as A-05 Aggregation
    participant B12 as B-12 Self-Evaluation
    participant User as User Response
    
    User->>A1: Complex multi-domain query
    A1->>A2: Identify required capabilities
    A2->>A3: Select models
    A3->>A4: Coordinate execution
    
    par Parallel Execution
        A4->>M2: Language processing
        A4->>M3: Reasoning
        A4->>M4: Knowledge retrieval
    end
    
    M2-->>A4: Language output
    M3-->>A4: Reasoning output
    M4-->>A4: Knowledge output
    
    A4->>A5: Aggregate outputs
    A5->>B12: Evaluate quality
    B12->>B12: Confidence scoring
    B12-->>A5: Quality verified
    A5-->>User: Final response
```

## Model Routing Flowchart

```mermaid
flowchart TD
    START[User Input] --> TASK_CLASSIFY{Task Type?}
    
    TASK_CLASSIFY -->|Simple Conversation| ROUTE_SIMPLE
    TASK_CLASSIFY -->|Math/Reasoning| ROUTE_MATH
    TASK_CLASSIFY -->|Knowledge Query| ROUTE_KNOWLEDGE
    TASK_CLASSIFY -->|Complex Multi-Domain| ROUTE_COMPLEX
    
    ROUTE_SIMPLE --> CORE02[Core-02<br/>Language & Conversational]
    ROUTE_MATH --> CORE03[Core-03<br/>Reasoning Specialist]
    ROUTE_KNOWLEDGE --> CORE04[Core-04<br/>Knowledge Intelligence]
    
    ROUTE_COMPLEX --> COORD[Coordination Required]
    COORD --> PARALLEL{Parallel Possible?}
    
    PARALLEL -->|Yes| MULTI_PARALLEL[Core-02 + Core-03 + Core-04<br/>Parallel Execution]
    PARALLEL -->|No| MULTI_SEQ[Core-02 → Core-03 → Core-04<br/>Sequential Execution]
    
    MULTI_PARALLEL --> AGGREGATE[Aggregation A-05]
    MULTI_SEQ --> AGGREGATE
    
    AGGREGATE --> EVAL[Self-Evaluation B-12]
    EVAL --> QUALITY{Quality Pass?}
    
    QUALITY -->|Yes| RESPONSE[Return Response]
    QUALITY -->|No| FALLBACK[Fallback to Core-01]
    FALLBACK --> RESPONSE
    
    CORE02 --> RESPONSE
    CORE03 --> RESPONSE
    CORE04 --> RESPONSE
    
    RESPONSE --> END[Output to User]
    
    classDef decision fill:#F39C12,stroke:#D68910
    classDef model fill:#2ECC71,stroke:#27AE60
    classDef process fill:#3498DB,stroke:#2980B9
    
    class TASK_CLASSIFY,PARALLEL,QUALITY decision
    class CORE02,CORE03,CORE04,FALLBACK model
    class COORD,AGGREGATE,EVAL process
```

## Model Responsibility Matrix

| Model | Primary Responsibility | Secondary | Languages | Memory Access | Collaboration | Status |
|-------|---------------------|-----------|-----------|--------------|--------------|--------|
| Core-01 | General Intelligence | Basic knowledge | All | Full | Any | ✅ Existing |
| Core-02 | Language & Conversational | Translation | BN/EN/BL | Conversation | Core-03, Core-04 | ✅ Existing |
| Core-03 | Reasoning/Math | Scientific reasoning | BN/EN | Procedural | Core-04 | ✅ Existing |
| Core-04 | Knowledge | Semantic search | BN/EN | Knowledge | Any | ✅ Existing |
| MediumTransformer | Lightweight inference | Edge deployment | BN/EN | Limited | Standalone | ✅ Existing |
| Core-01-34M | Research candidate | Efficiency research | BN/EN | Limited | Research | 🔬 Experimental |

## Model Lifecycle

```mermaid
graph LR
    DEV[Development] --> TRAIN[Training]
    TRAIN --> EVALUATE[Evaluation]
    EVALUATE -->|Pass| STAGING[Staging]
    EVALUATE -->|Fail| DEV
    STAGING -->|Approved| PRODUCTION[Production]
    STAGING -->|Rejected| DEV
    PRODUCTION --> MONITOR[Monitoring]
    MONITOR -->|Issues| STAGING
    MONITOR -->|Stable| DEPRECATED[Deprecated]
    
    classDef flow fill:#E67E22,stroke:#D35400
    classDef decision fill:#27AE60,stroke:#1E8449
    
    class DEV,TRAIN,EVALUATE,STAGING,PRODUCTION,MONITOR,DEPRECATED flow
    class EVALUATE,MONITOR decision
```

## Future Model Expansion

```mermaid
graph TB
    CURRENT[Current Models<br/>6 models] --> FUTURE[Future Expansion]
    
    FUTURE --> VISION[Vision Models<br/>Image Understanding<br/>Image Generation]
    FUTURE --> AUDIO[Audio Models<br/>Speech Recognition<br/>Speech Generation]
    FUTURE --> VIDEO[Video Models<br/>Video Understanding<br/>Video Processing]
    FUTURE --> SPATIAL[Spatial Models<br/>3D Understanding<br/>Spatial Reasoning]
    FUTURE --> SPECIALIZED[Specialized Models<br/>Coding<br/>Scientific<br/>Legal]
    
    classDef current fill:#2ECC71,stroke:#27AE60
    classDef future fill:#E74C3C,stroke:#C0392B
    
    class CURRENT current
    class VISION,AUDIO,VIDEO,SPATIAL,SPECIALIZED future
```

## Status
- **Existing Models:** 6 (Core-01, Core-02, Core-03, Core-04, MediumTransformer, Core-01-34M)
- **Runtime Verification:** Source identified, not independently inspected
- **Future Models:** Vision, Audio, Video, Spatial, Specialized (planned)
