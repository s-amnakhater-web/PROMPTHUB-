# Additional Functional Requirements - Use Cases

```mermaid
flowchart LR

    Guest((Guest))
    Member((Member))

    subgraph PromptHub
        UC21([FR-21: Fork Published Prompt])
        UC22([FR-22: Export Accessible Prompt])
        UC23([FR-23: View Version History])
        UC24([FR-24: Rename Collection])
        UC25([FR-25: Duplicate Personal Prompt])
    end

    Guest --> UC22

    Member --> UC21
    Member --> UC22
    Member --> UC23
    Member --> UC24
    Member --> UC25
```
