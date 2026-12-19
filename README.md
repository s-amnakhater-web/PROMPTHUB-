# PROMPTHUB-
PromptHub is a web-based AI Prompt Library &amp; Workbench that allows users to create, store, organize, search, rate, and share AI prompt templates, with a sandbox to test prompts using customizable variables.
# PromptHub

## Project Overview

PromptHub is a web application that allows users to create,
manage, customize and share reusable AI prompt templates.

Users can search for prompts, enter variable values,
generate a preview and copy the final prompt.

The application does not require an external AI API.

## Course Information

- Course: CSAI 203
- Introduction to Software Engineering
- Semester: Fall 2026
- Project: PromptHub

## Features

- User registration, login and logout
- Profile management
- Create, edit and delete prompts
- Private drafts and public prompts
- Categories and tags
- Search, filtering and sorting
- Variable detection and validation
- Default and required variable values
- Preview and copy prompts
- Ratings
- Bookmarks and collections
- Content reporting
- Admin moderation

## Technologies

- Python
- Flask
- SQLite
- HTML, CSS and JavaScript
- Jinja2
- Docker
- GitHub Actions
- Python unittest

## Project Structure

| Directory | Description |
|-----------|-------------|
| src/controllers | Application routes and logic |
| src/models | Database and variable management |
| src/templates | HTML pages |
| src/static | CSS and JavaScript |
| tests | Automated tests |
| docs | Project documentation |
| deployment | Deployment instructions |
| .github/workflows | CI configuration |

## Installation

Clone the repository.

```bash
git clone https://github.com/s-amnakhater-web/PROMPTHUB-.git
cd PROMPTHUB-
```

Create a virtual environment.

```bash
python -m venv .venv
```

Activate it on Linux or GitHub Codespaces.

```bash
source .venv/bin/activate
```

Install dependencies.

```bash
python -m pip install -r requirements.txt
```

## Database Setup

The SQLite database is created automatically
when the application starts.

To insert sample data, run:

```bash
python src/seed.py
```

Choose a password for the demo account when prompted.

Demo email: demo@prompthub.example

The sample data contains six published prompts
and one private draft.

## Running the Application

```bash
python src/app.py
```

Open http://127.0.0.1:5000 in a browser.

## Running Tests

```bash
python -m unittest discover -s tests -v
```

The automated test suite contains 12 tests covering
authentication, permissions, prompt management,
variables, tags and ratings.

## Docker

Build the application image.

```bash
docker build -t prompthub .
```

Run the container.

```bash
docker run -d --name prompthub \
  -p 5050:5000 \
  -e SECRET_KEY="$(openssl rand -hex 32)" \
  prompthub
```

Open http://localhost:5050 in a browser.

## User Guide

1. Register and log in.
2. Select Create Prompt.
3. Enter a title, category and tags.
4. Write a prompt template.
5. Define variables and default values.
6. Save as a draft or publish.
7. Open the Workbench.
8. Enter the required values.
9. Generate and copy the final prompt.

## Example

Template:

Explain {{topic}} to a {{level}} student.

Input:

- Topic: MOSFET
- Level: Beginner

Output:

Explain MOSFET to a Beginner student.

## User Roles

### Visitor

Browse, search and customize public prompts.

### Member

Manage personal prompts, bookmarks and collections.
Rate and report public prompts.

### Admin

Review reports, hide inappropriate prompts
and dismiss reports.

## CI/CD

GitHub Actions is configured to run automated tests,
build the Docker image and verify the application
on every push and pull request.

## Documentation

See [Deployment Guide](deployment/README.md)
for detailed deployment instructions.