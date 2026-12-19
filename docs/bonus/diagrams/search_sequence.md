# Library Search Sequence Diagram

```mermaid
sequenceDiagram
actor User
participant UI as Library Interface
participant C as Prompt Controller
participant R as PromptRepository
participant S as SortContext
participant T as SortStrategy
participant DB as SQLite

User->>UI: Enter search and sorting option
UI->>C: GET /library
C->>R: search(query, category, tag, sort)
R->>S: order_by()
S->>T: order_by()
T-->>S: SQL ordering expression
S-->>R: Ordering expression
R->>DB: Execute search
DB-->>R: Matching prompts
R-->>C: Prompts and tags
C-->>UI: Render library
UI-->>User: Display sorted results
```
