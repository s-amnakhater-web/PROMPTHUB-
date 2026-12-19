# PromptHub - Refactored Software Architecture

## 1. Layered Architecture

PromptHub separates presentation, application logic,
data access and database responsibilities.

- Presentation: HTML, CSS, JavaScript and Jinja templates.
- Application: Flask controllers and authentication.
- Data access: Dedicated repository classes.
- Database: SQLite.

## 2. Flask Blueprints

Authentication and prompt-related routes are organized
using separate Flask Blueprints.

This improves modularity and maintainability.

## 3. Application Factory Pattern

The create_app(config_name) function creates configurable
Flask application instances.

Three environments are supported:

- Development
- Testing
- Production

Testing uses a separate database to protect application data.

Trade-off: Additional configuration files are required,
but application initialization becomes more flexible.

## 4. Repository Pattern

Database operations are organized into dedicated repositories:

- UserRepository
- PromptRepository
- CommunityRepository
- CollectionRepository
- VersionRepository

This reduces coupling between controllers and SQL operations.

Trade-off: More classes are introduced, but database
operations become easier to maintain and test.

## 5. Strategy Pattern

PromptHub supports interchangeable sorting strategies:

- NewestStrategy
- OldestStrategy
- TitleStrategy
- HighestRatedStrategy

SortContext delegates sorting behavior to the selected strategy.

Trade-off: Additional classes are required, but new sorting
options can be introduced without rewriting the search logic.

## 6. Adapter Pattern

WerkzeugPasswordAdapter implements the PasswordService interface.

The authentication controller uses this interface for
password hashing and verification.

Trade-off: An additional abstraction layer is introduced,
but authentication is less dependent on a specific library.

## 7. Automated Verification

The project includes 16 unit tests and 9 integration tests.

GitHub Actions is configured to execute pytest with pytest-cov
and enforce a minimum coverage threshold of 80% across
controllers and repositories.

Actual test results and coverage are pending final verification.
