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
```
