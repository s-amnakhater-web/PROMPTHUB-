# PromptHub - Requirements Evolution

## Introduction

Five additional functional requirements were introduced
to extend PromptHub's prompt management and organization
capabilities.

## FR-21: Fork Published Prompt

Priority: High

Description:
An authenticated user can create a private copy of
another user's published prompt.

Acceptance Criteria:
- The source prompt must be published and visible.
- The user must be authenticated.
- The copied prompt belongs to the current user.
- The new prompt is saved as a draft.
- Tags and variable settings are copied.
- The original prompt remains unchanged.

## FR-22: Export Prompt

Priority: Medium

Description:
A user can download an accessible prompt template
as a plain text file.

Acceptance Criteria:
- The exported file uses the TXT format.
- The original prompt body is included.
- Private prompts are accessible only to their owners.
- Hidden prompts cannot be exported.

## FR-23: Prompt Version History

Priority: High

Description:
The system stores previous prompt versions whenever
an existing prompt is successfully edited.

Acceptance Criteria:
- Previous versions are saved before updates.
- Each version has a unique version number.
- Previous titles, bodies, statuses and categories
  are stored.
- Only the prompt owner can access its history.
- Previous versions can be displayed through
  the version history page.

## FR-24: Rename Collection

Priority: Medium

Description:
An authenticated user can rename a personal collection.

Acceptance Criteria:
- Only the collection owner can rename it.
- Empty names are rejected.
- Duplicate collection names are rejected.
- Collection items remain unchanged.

## FR-25: Duplicate Personal Prompt

Priority: Medium

Description:
An authenticated user can duplicate an existing
personal prompt.

Acceptance Criteria:
- The user must own the original prompt.
- Hidden prompts cannot be duplicated.
- The duplicated prompt is saved as a draft.
- Tags and variable settings are copied.
- The original prompt remains unchanged.

## Requirements Traceability

| Requirement | Controller | Repository | Interface |
|---|---|---|---|
| FR-21 | fork_prompt | PromptRepository | Workbench |
| FR-22 | export_prompt | PromptRepository | Workbench |
| FR-23 | prompt_history | VersionRepository | History |
| FR-24 | rename_collection | CollectionRepository | Bookmarks |
| FR-25 | duplicate_prompt | PromptRepository | Dashboard |

## Verification Status

All five requirements have been implemented.
Acceptance testing is pending final system verification.
