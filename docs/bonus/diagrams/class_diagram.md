# Repository Class Diagram

```mermaid
classDiagram

    class UserRepository {
        +find_by_email(email)
        +create()
        +find_profile(user_id)
        +update_profile()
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
