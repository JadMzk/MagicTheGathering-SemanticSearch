```mermaid
flowchart TD
    subgraph UI[User Interface]
        UA([User Input Box])
        UB[Display Results]
    end

    UA -->|Send Query| A([User Query])
    A -->|Call| API[(Embedding API)]
    API -->|Return Vector| B((Query Vector))
    B -->|Ask| C[(Embedded Cards Database)]
    C -->|Cosine Similarity Search| D((Top Matching Cards))
    D -->|Return| UB