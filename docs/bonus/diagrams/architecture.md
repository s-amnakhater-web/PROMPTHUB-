# Layered Architecture Diagram

```mermaid
flowchart TD
    U[User]
    UI[Presentation Layer]
    APP[Flask Application Factory]
    AUTH[Authentication Controller]
    PROMPTS[Prompt Controller]

    UR[User Repository]
    PR[Prompt Repository]
    CR[Community Repository]
    COR[Collection Repository]
    VR[Version Repository]

    DB[(SQLite Database)]

    U --> UI
    UI --> APP

    APP --> AUTH
    APP --> PROMPTS

    AUTH --> UR

    PROMPTS --> UR
    PROMPTS --> PR
    PROMPTS --> CR
    PROMPTS --> COR
    PROMPTS --> VR

    UR --> DB
    PR --> DB
    CR --> DB
    COR --> DB
    VR --> DB
```
