# GenAI Course - Containerized AI Environment

This repository contains the source code and materials for a Generative AI course focused on building, managing, and scaling containerized AI systems using [Ollama](https://ollama.com/) and Python.

## Project Overview

The project demonstrates how to deploy a local Large Language Model (LLM) service using Docker and interact with it through a custom web interface.

### Key Components

*   **Ollama Service**: A Dockerized instance of Ollama that serves LLMs (defaulting to `llama3`).
*   **Web Application**: A Python FastAPI application providing a chat interface to interact with the Ollama service.
*   **Video Readings**: Supplementary HTML reading materials covering various course topics.

## Prerequisites

*   [Docker](https://www.docker.com/get-started) installed on your machine.
*   [Docker Compose](https://docs.docker.com/compose/install/) (usually included with Docker Desktop).

## Getting Started

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd genai_course
    ```

2.  **Build and Run with Docker Compose:**
    ```bash
    docker-compose up --build
    ```

    This command will:
    *   Build the Ollama container image.
    *   Build the Python web application image.
    *   Start both services in a dedicated network.
    *   Mount a volume (`ollama_models`) to persist downloaded models.

    *Note: The first run may take some time as it pulls the necessary Docker images and the `llama3` model.*

3.  **Access the Application:**
    Open your browser and navigate to:
    [http://localhost:8000](http://localhost:8000)

## Usage

*   **Chat Interface**: Use the web interface to send prompts to the running LLM.
*   **Model Management**: The application attempts to pull the `llama3` model automatically on startup if it's not present.

## Course Materials

The `Video_Readings/` directory contains reading materials corresponding to course modules:
*   Building a Containerized AI Environment
*   Controlling Ollama Output & Context
*   Installing Dependencies & Managing Environments
*   Monitoring Performance & Jupyter Integration
*   Optimizing Performance & REST API Basics
*   Scaling & Managing Containerized AI Systems
*   Switching Models & Using the CLI

## Project Structure

```
├── app/                 # Python Web Application
│   ├── main.py          # FastAPI application code
│   ├── Dockerfile       # Dockerfile for the web app
│   └── requirements.txt # Python dependencies
├── Video_Readings/      # Course reading materials
├── Dockerfile           # Dockerfile for the Ollama service
├── docker-compose.yml   # Docker Compose configuration
└── README.md            # Project documentation
```

## Troubleshooting

*   **Model not found**: If the model fails to pull automatically, you can exec into the ollama container and pull it manually:
    ```bash
    docker exec -it ollama ollama pull llama3
    ```
*   **Connection Issues**: Ensure no other service acts on ports `8000` or `11434`.
