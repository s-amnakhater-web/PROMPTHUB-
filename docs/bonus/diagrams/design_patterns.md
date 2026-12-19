# Design Patterns Class Diagram

```mermaid
classDiagram

class SortStrategy {
    <<abstract>>
    +order_by()
}

class NewestStrategy
class OldestStrategy
class TitleStrategy
class HighestRatedStrategy

SortStrategy <|-- NewestStrategy
SortStrategy <|-- OldestStrategy
SortStrategy <|-- TitleStrategy
SortStrategy <|-- HighestRatedStrategy

class SortContext {
    +strategy
    +order_by()
}

SortContext --> SortStrategy

class PromptRepository {
    +search()
    +create()
    +update()
    +delete()
    +copy_prompt()
}

PromptRepository ..> SortContext

class PasswordService {
    <<abstract>>
    +hash_password()
    +verify_password()
}

class WerkzeugPasswordAdapter {
    +hash_password()
    +verify_password()
}

PasswordService <|-- WerkzeugPasswordAdapter

class AuthController
class WerkzeugSecurity
class UserRepository

AuthController --> PasswordService
AuthController --> UserRepository
WerkzeugPasswordAdapter ..> WerkzeugSecurity

class Config
class DevelopmentConfig
class TestingConfig
class ProductionConfig

Config <|-- DevelopmentConfig
Config <|-- TestingConfig
Config <|-- ProductionConfig

class ApplicationFactory {
    +create_app(config_name)
}

ApplicationFactory ..> Config
cat > docs/bonus/diagrams/search_sequence.md <<'EOF'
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
R->>DB: Execute parameterized search
DB-->>R: Matching prompts
R-->>C: Prompts and tags
C-->>UI: Render library
UI-->>User: Display sorted results
```
