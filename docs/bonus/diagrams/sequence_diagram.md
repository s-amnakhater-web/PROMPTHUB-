# Fork Prompt - Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant UI as Workbench
    participant C as Prompt Controller
    participant R as Prompt Repository
    participant DB as SQLite

    User->>UI: Click Fork Prompt
    UI->>C: POST /fork/prompt_id

    alt Authenticated user
        C->>R: find_by_id(prompt_id)
        R->>DB: Retrieve source prompt
        DB-->>R: Prompt data
        R-->>C: Prompt data

        alt Published and visible prompt owned by another user
            C->>R: copy_prompt()
            R->>DB: Insert private draft
            R->>DB: Copy tags and variables
            DB-->>R: New prompt ID
            R-->>C: New prompt ID
            C-->>UI: Redirect to editor
            UI-->>User: Display copied prompt
        else Invalid source prompt
            C-->>UI: Error response
        end

    else Unauthenticated user
        C-->>UI: Redirect to login
    end
```
