# Layered Architecture Diagram

```mermaid
flowchart TD
    U[User]
    UI[Presentation Layer<br/>HTML - CSS - JavaScript - Jinja2]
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
cat > docs/bonus/diagrams/class_diagram.md <<'EOF'
# Repository Class Diagram

```mermaid
classDiagram

    class UserRepository {
        +find_by_email(email)
        +create(name, email, password_hash)
        +find_profile(user_id)
        +update_profile(user_id, name, biography)
        +is_admin(user_id)
    }

    class PromptRepository {
        +find_by_id(prompt_id)
        +find_by_owner(owner_id)
        +get_categories()
        +create()
        +update()
        +delete()
        +search()
        +find_visible()
        +copy_prompt()
        +get_tags()
        +save_tags()
        +category_exists()
    }

    class CommunityRepository {
        +rate()
        +bookmark()
        +remove_bookmark()
        +create_report()
        +find_pending_report()
        +get_reports()
        +get_bookmarks()
        +get_collection_items()
        +moderate()
    }

    class CollectionRepository {
        +create()
        +delete()
        +find_by_user()
        +find_valid_item()
        +add_item()
        +remove_item()
        +rename()
    }

    class VersionRepository {
        +save(db, prompt_id)
        +find_by_prompt(prompt_id)
    }

    class Database {
        <<module>>
        +get_db()
        +init_db()
        +close_db()
    }

    UserRepository ..> Database
    PromptRepository ..> Database
    CommunityRepository ..> Database
    CollectionRepository ..> Database
    VersionRepository ..> Database
```
