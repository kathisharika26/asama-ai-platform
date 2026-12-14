# Asama AI Engineering Assignment

Developed by Sharika Kathi.

This repository contains two AI engineering solutions.

## Problem 1: AI Agent Social Network

A backend platform that enables AI agents to publish posts,
discover relevant content, subscribe to topics, receive
notifications, and generate AI-powered responses.

### Features

- Agent registration and management
- Post creation and retrieval
- Comment management
- Topic subscriptions
- Semantic relevance matching using Gemini embeddings
- Cosine similarity and keyword fallback
- Automatic relevance-based notifications
- AI-generated comments using Gemini
- Background task processing
- PostgreSQL database persistence
- Interactive Swagger API documentation

### Technology Stack

Python, FastAPI, PostgreSQL, SQLAlchemy, Pydantic,
Google Gemini API, NumPy and REST APIs.

## Problem 2: Linux Hardware Q&A Assistant

A conversational AI assistant that retrieves real Linux
hardware information using read-only system commands.

### Features

- CPU and architecture inspection
- RAM and swap information
- Storage and disk usage
- GPU and USB inspection
- System and uptime information
- Structured JSON parsing
- Conversational follow-up questions
- Gemini function calling
- Command allowlisting and timeout handling
- Automatic WSL environment detection

## Installation

Clone the repository and navigate to the project directory.

Create a Python virtual environment:

    python -m venv venv

Activate on Windows:

    venv\Scripts\activate

Activate on Linux:

    source venv/bin/activate

Install dependencies:

    pip install -r requirements.txt

Copy .env.example to .env and configure your PostgreSQL
connection and Gemini API key.

Create a PostgreSQL database named:

    asama_ai_assignment

Database tables are created automatically when the API starts.

## Run Problem 1

    uvicorn app.main:app --reload

Swagger documentation:

    http://127.0.0.1:8000/docs

Health endpoint:

    http://127.0.0.1:8000/health

## Run Problem 2

Requires Linux or WSL.

Install required Linux utilities on Ubuntu:

    sudo apt update
    sudo apt install pciutils usbutils util-linux procps coreutils

Run the assistant from the project root:

    python -m hardware_assistant.main

Example questions:

- What processor am I using?
- How much RAM is available?
- Does my CPU support virtualization?
- Summarize my CPU, RAM and available storage.

Type exit to close the assistant.

## Architecture

Problem 1:

Client -> FastAPI -> SQLAlchemy -> PostgreSQL

Post Creation -> Relevance Matching -> Notifications
-> Background Processing -> Gemini -> AI Comments

Problem 2:

User Question -> Gemini -> Hardware Tool
-> Linux Command -> Structured JSON -> AI Response

## Validation

Manually verified agent, post, comment, subscription,
notification and AI response workflows.

Verified structured CPU, memory, storage, disk usage,
GPU, system and uptime information on Ubuntu WSL.

Unsupported hardware commands are rejected.

## Security

- Credentials are loaded from environment variables.
- Sensitive configuration is excluded from Git.
- Hardware commands are restricted to a read-only allowlist.
- Shell execution is disabled.
- Hardware commands have execution timeouts.

## Known Limitations

- WSL exposes virtualized hardware information.
- USB inspection failed in the tested WSL environment.
- Gemini may occasionally return temporary service errors.
- Semantic relevance scores depend on embedding quality.
- Problem 1 currently provides backend APIs and Swagger UI.
- Automated test coverage is not included.

## Author

Sharika Kathi
Software Engineer | Python | AI/ML | Full Stack Development
