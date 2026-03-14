# Product Requirements Document (PRD)

## Project Name

ShipFast (working name)

## Vision

Build a **CLI-first developer tool that allows developers to deploy Python web applications with one command**, similar to the simplicity of Vercel for JavaScript apps.

The goal is to make deployment of Python projects (especially FastAPI or Flask apps) extremely simple for beginners and developers who struggle with complex deployment platforms.

The system must rely only on **free infrastructure tiers** for the MVP.

---

# Core Concept

Developers often struggle to deploy Python apps because platforms require configuration, Docker setup, environment configuration, and manual CI/CD setup.

ShipFast solves this by providing:

A CLI tool that automatically:

1. Detects Python framework
2. Packages the project
3. Pushes it to a deployment pipeline
4. Deploys to free infrastructure
5. Returns a public URL

Example developer experience:

```
pip install shipfast
shipfast login
shipfast deploy
```

Expected output:

```
✔ Detecting project type
✔ Installing dependencies
✔ Preparing deployment
✔ Deploying application

🚀 Your app is live:
https://myproject.shipfast.app
```

---

# Product Scope (MVP)

MVP must support:

• Python FastAPI applications
• Python Flask applications

Django support can be added later.

The system must include:

1. CLI Tool
2. Deployment API
3. GitHub-based build pipeline
4. Minimal documentation website

---

# System Architecture

High level architecture:

User CLI
↓
ShipFast API
↓
GitHub Repository / CI Pipeline
↓
Build environment
↓
Free hosting provider
↓
Public deployment URL

---

# CLI Tool Requirements

The CLI tool is the primary interface for developers.

Language:
Python

Recommended libraries:

• typer (CLI framework)
• rich (terminal UI formatting)
• requests (API communication)
• gitpython (Git integration)

---

# CLI Commands

## shipfast login

Purpose:
Authenticate user.

Implementation:

• Opens browser for GitHub OAuth login
• Stores access token locally in config file

Security:

Token must be stored securely using OS keychain if possible.

---

## shipfast deploy

Purpose:
Deploy the current Python project.

Steps:

1. Validate project directory
2. Detect Python framework
3. Locate dependency file
4. Package project
5. Send deployment request to backend
6. Stream deployment logs
7. Print final URL

---

## shipfast logs

Fetch logs for the deployed application.

---

## shipfast status

Show deployment status.

---

# Framework Detection

CLI must automatically detect the framework.

Detection rules:

FastAPI detection:

Search project files for:

```
from fastapi import FastAPI
```

Flask detection:

Search project files for:

```
from flask import Flask
```

---

# Dependency Detection

Detect:

requirements.txt
pyproject.toml

Install dependencies during deployment.

---

# Project Packaging

The CLI should:

• ignore `.git`
• ignore `.venv`
• ignore `.env`
• compress project
• upload to API endpoint

---

# Deployment Backend

Backend API responsibilities:

• receive project package
• start deployment pipeline
• build application container
• install dependencies
• run application server
• expose public URL

Recommended backend stack:

Python FastAPI server.

---

# Deployment Execution

Deployment pipeline should:

1. Extract project archive
2. Install dependencies
3. Start server using uvicorn or gunicorn
4. Expose port
5. attach to reverse proxy

---

# Hosting Strategy (Free Infrastructure Only)

The system should leverage free tiers from existing platforms instead of building a full cloud platform.

Possible integrations:

• GitHub Actions for build pipeline
• free deployment providers
• container hosting services with free tier

The CLI should automate the deployment process so the developer does not need to configure these manually.

---

# Security Requirements

Security is critical.

The system must follow secure practices.

Required protections:

## Input Validation

All user input must be sanitized.

## Authentication

Use OAuth authentication.

## Token Storage

Tokens must not be stored in plaintext.

## Secrets Management

Environment variables must not be exposed in logs.

## Deployment Isolation

Each deployment must run in an isolated container.

## Rate Limiting

API must enforce request rate limits.

## Dependency Security

Check dependencies for known vulnerabilities if possible.

---

# Logging

The system must support:

• deployment logs
• error logs
• runtime logs

Logs must never expose sensitive tokens.

---

# Error Handling

The CLI must display helpful messages.

Example:

```
❌ Could not detect Python framework.
Supported frameworks: FastAPI, Flask.
```

---

# Documentation Website

A minimal documentation website must include:

Landing page
Installation instructions
CLI usage examples
GitHub repository link

Hosting:

Use free static hosting.

---

# Developer Experience Requirements

The tool must be extremely simple.

Design principles:

• zero configuration
• one-command deployment
• clear terminal output
• fast feedback

---

# Folder Structure

CLI structure:

```
shipfast-cli/

shipfast/
 ├ cli.py
 ├ deploy.py
 ├ detect_framework.py
 ├ api_client.py
 ├ config.py
 ├ auth.py
 └ utils.py

setup.py
README.md
```

---

# Quality Requirements

Code must follow:

• clean architecture
• modular design
• type hints
• linting
• clear documentation

---

# Deliverables

The generated project must include:

• working CLI tool
• backend API server
• deployment pipeline scripts
• documentation
• installation instructions
• security best practices

The code must be production-quality and easy to maintain.

---

# Success Criteria

A developer should be able to:

1. Install the CLI
2. Run shipfast deploy
3. Get a public URL for their FastAPI or Flask app

without writing deployment configuration.

This is the core success metric.

---

End of PRD.
