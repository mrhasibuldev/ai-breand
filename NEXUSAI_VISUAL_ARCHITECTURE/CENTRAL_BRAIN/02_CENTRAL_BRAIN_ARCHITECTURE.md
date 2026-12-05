# NexusAI Central Brain Architecture

## 17-Module System Map

```mermaid
graph TB
    subgraph LAYER_A[Layer A: Control & Orchestration]
        A1[A-01 Task Understanding<br/>📋 Classify user input<br/>🎯 Determine task type<br/>🔢 Complexity score]
        A2[A-02 Capability Selection<br/>🔍 Match capabilities<br/>📋 Required skills<br/>✅ Permission check]
        A3[A-03 Model Routing<br/>🎯 Select models<br/>🔄 Routing logic<br/>🎲 Model registry]
        A4[A-04 Coordination<br/>🤝 Orchestrate models<br/>📊 Execution plan<br/>⚡ Parallel/Sequential]
        A5[A-05 Aggregation<br/>🔀 Combine outputs<br/>📊 Confidence scores<br/>✅ Self-evaluation]
    end
    
    subgraph LAYER_B[Layer B: Cognitive Intelligence]
        B1[B-01 Perception<br/>👁️ Input understanding<br/>🎨 Modality detection<br/>📐 Feature extraction]
        B2[B-02 Conversational<br/>💬 Dialogue management<br/>🧠 Context tracking<br/>📝 Conversation state]
        B3[B-03 Language<br/>🌍 Bengali/English/Banglish<br/>🔄 Language detection<br/>🌐 Multilingual processing]
        B4[B-04 Reasoning<br/>🧮 Logic & Math<br/>🔬 Scientific reasoning<br/>📚 Evidence chains]
        B5[B-05 Decision<br/>⚖️ Alternatives analysis<br/>🎯 Constraint evaluation<br/>📊 Confidence metrics]
        B6[B-06 Planning<br/>📋 Goal decomposition<br/>🔗 Dependency analysis<br/>📅 Task scheduling]
        B7[B-07 Memory<br/>🧠 Memory management<br/>🔍 Retrieval<br/>💾 Storage]
        B8[B-08 Knowledge<br/>📚 Knowledge base<br/>🕸️ Knowledge graph<br/>🔍 Entity lookup]
        B9[B-09 Learning<br/>📈 Improvement tracking<br/>🎯 Feedback capture<br/>🔄 Model updates]
        B10[B-10 Creative<br/>✨ Writing & generation<br/>🎨 Creative problem-solving<br/>💡 Innovation]
        B11[B-11 Social & Contextual<br/>👤 Context awareness<br/>😊 Tone adaptation<br/>🧑 User profile]
        B12[B-12 Self-Evaluation<br/>✅ Output verification<br/>📊 Quality assessment<br/>🚨 Error detection]
    end
    
    A1 --> B1
    A1 --> B2
    A1 --> B3
    A2 --> B4
    A2 --> B5
    A4 --> B6
    A5 --> B12
    B2 --> B7
    B4 --> B8
    A5 --> B9
    B3 --> B10
    B2 --> B11
    
    classDef control fill:#4A90E2,stroke:#2E5A87,stroke-width:3px
    classDef cognitive fill:#9B59B6,stroke:#6C3483,stroke-width:2px
    classDef existing fill:#2ECC71,stroke:#27AE60
    
    class A1,A2,A3,A4,A5 control
    class B1,B2,B3,B4,B5,B6,B7,B8,B9,B10,B11,B12 cognitive
    class A3 existing
```

## Module Interaction Graph

```mermaid
graph LR
    INPUT[User Input] --> A1
    A1 --> A2
    A2 --> A3
    A3 -->|Simple| RESPONSE[Direct Response]
    A3 -->|Complex| A4
    A4 --> MODELS[Model Execution]
    MODELS --> A5
    A5 --> B12
    B12 --> RESPONSE
    
    A1 -.-> B1
    A1 -.-> B2
    A1 -.-> B3
    A2 -.-> B4
    A2 -.-> B5
    A4 -.-> B6
    A5 -.-> B12
    B2 -.-> B7
    B4 -.-> B8
    A5 -.-> B9
    B3 -.-> B10
    B2 -.-> B11
    
    classDef flow fill:#3498DB,stroke:#2980B9
    classDef cogn fill:#9B59B6,stroke:#6C3483
    
    class INPUT,RESPONSE,MODELS flow
    class A1,A2,A3,A4,A5,B1,B2,B3,B4,B5,B6,B7,B8,B9,B10,B11,B12 cogn
```

## Component Dependency Graph

```mermaid
graph TD
    A1[A-01 Task Understanding]
    A2[A-02 Capability Selection]
    A3[A-03 Model Routing]
    A4[A-04 Coordination]
    A5[A-05 Aggregation]
    
    B1[B-01 Perception]
    B2[B-02 Conversational]
    B3[B-03 Language]
    B4[B-04 Reasoning]
    B5[B-05 Decision]
    B6[B-06 Planning]
    B7[B-07 Memory]
    B8[B-08 Knowledge]
    B9[B-09 Learning]
    B10[B-10 Creative]
    B11[B-11 Social]
    B12[B-12 Self-Evaluation]
    
    EXT[External Systems]
    
    A1 --> B1
    A1 --> B2
    A1 --> B3
    A2 --> A1
    A2 --> B4
    A2 --> B5
    A3 --> A2
    A3 --> EXT
    A4 --> A3
    A4 --> B6
    A5 --> A4
    A5 --> B12
    
    B2 --> B7
    B4 --> B8
    B5 --> B4
    B6 --> B5
    B7 --> EXT
    B8 --> EXT
    B9 --> EXT
    B10 --> B3
    B11 --> B2
    B11 --> EXT
    B12 --> B1
    B12 --> B2
    B12 --> B3
    B12 --> B4
    B12 --> B5
    B12 --> B6
    B12 --> B7
    B12 --> B8
    B12 --> B9
    B12 --> B10
    B12 --> B11
    
    classDef layerA fill:#E74C3C,stroke:#C0392B
    classDef layerB fill:#8E44AD,stroke:#6C3483
    classDef external fill:#95A5A6,stroke:#7F8C8D
    
    class A1,A2,A3,A4,A5 layerA
    class B1,B2,B3,B4,B5,B6,B7,B8,B9,B10,B11,B12 layerB
    class EXT external
```

## Task Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> InputReceived: User Input
    InputReceived --> TaskUnderstanding: A-01 Classify
    TaskUnderstanding --> SimpleTask: Simple Conversation
    TaskUnderstanding --> ComplexTask: Complex Request
    SimpleTask --> DirectRouting: A-03 Route to Core-02
    ComplexTask --> CapabilitySelection: A-02 Select Capabilities
    CapabilitySelection --> ModelRouting: A-03 Route Models
    ModelRouting --> SingleModel: Single Model Selected
    ModelRouting --> MultiModel: Multiple Models Selected
    SingleModel --> ModelExecution: Execute Model
    MultiModel --> Coordination: A-04 Coordinate
    Coordination --> ParallelExecution: Parallel Execution
    Coordination --> SequentialExecution: Sequential Execution
    ParallelExecution --> Aggregation: A-05 Aggregate
    SequentialExecution --> Aggregation: A-05 Aggregate
    ModelExecution --> SelfEvaluation: B-12 Evaluate
    Aggregation --> SelfEvaluation: B-12 Evaluate
    SelfEvaluation --> QualityCheck: Pass/Fail
    QualityCheck --> ResponseGeneration: Pass
    QualityCheck --> ErrorHandling: Fail
    ResponseGeneration --> [*]: Final Response
    ErrorHandling --> [*]: Error Response
```

## Status Legend
- **Layer A (Control):** 5 modules - 1 implemented (A-03 Model Routing)
- **Layer B (Cognitive):** 12 modules - 0 implemented
- **Total:** 17 modules, 1/17 implemented (5.9%)
