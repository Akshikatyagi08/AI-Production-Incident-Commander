# AI Production Incident Commander 🚨

An AI-powered multi-agent system that investigates production incidents, analyzes application logs, identifies possible root causes, determines incident severity, and maintains historical incident knowledge.

## 📌 Project Overview

AI Production Incident Commander is a multi-agent incident investigation platform designed to help developers understand and investigate production application failures.

When an incident occurs, the system analyzes error logs, generates root-cause hypotheses, evaluates severity, and coordinates the investigation through a supervisor-style workflow.

The project includes a React dashboard connected to a FastAPI backend.

## ✨ Key Features

- **Automated Log Analysis:** Identifies errors and extracts relevant evidence from application logs.
- **Root Cause Analysis:** Generates possible root causes and debugging recommendations.
- **Incident Severity Assessment:** Classifies incidents based on their impact.
- **Multi-Agent Workflow:** Coordinates multiple specialized agents.
- **Retry and Validation:** Handles agent execution failures and validates agent outputs.
- **Incident Memory:** Stores historical incidents and retrieves similar past cases.
- **Investigation Reports:** Generates structured JSON incident reports.
- **Interactive Dashboard:** Displays incidents, agent activity, and historical incident records.
- **REST API:** Connects the React frontend with the Python backend.

## 🤖 Multi-Agent Architecture

The investigation workflow consists of specialized agents:

1. **Log Analyzer Agent**

   - Reads application logs.
   - Identifies errors and relevant evidence.
   - Extracts important incident information.

2. **Root Cause Analysis Agent**

   - Examines the analyzed logs.
   - Generates root-cause hypotheses.
   - Suggests debugging steps.

3. **Incident Severity Agent**

   - Evaluates the incident impact.
   - Assigns an appropriate severity level.

4. **Supervisor / Workflow Coordinator**

   - Coordinates agent execution.
   - Handles retries and validation.
   - Maintains execution and decision history.

5. **Incident Memory**

   - Stores historical incident information.
   - Helps retrieve similar previous incidents.

## 🛠️ Tech Stack

**Backend**

- Python
- FastAPI
- Groq API
- Uvicorn

**Frontend**

- React.js
- JavaScript
- HTML
- CSS
- Vite

**Other Tools**

- Git and GitHub
- VS Code
- JSON
- REST API

## 📁 Project Structure

```text
AI-Production-Incident-Commander/
│
├── agents/
├── api/
├── docs/
├── frontend/
├── logs/
├── memory/
├── reports/
├── simulator/
│
├── test_agent_failure.py
├── test_error_coverage.py
├── test_error_normalization.py
├── test_error_similarity.py
├── test_historical_knowledge.py
├── test_historical_validation.py
├── test_incident_memory.py
├── test_incident_pathway_report.py
├── test_normalized_matching.py
├── test_severity_agent.py
├── test_severity_integration.py
├── test_severity_validator.py
├── test_similarity_memory.py
├── test_similarity_threshold.py
├── test_traceback_extractor.py
├── test_workflow_utils.py
│
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI-Production-Incident-Commander
```

### 2. Set up the Python environment

```bash
python -m venv venv
```

Activate it in Git Bash:

```bash
source venv/Scripts/activate
```

Install the backend dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Replace the placeholder with your own Groq API key.

**Important:** Never upload your actual `.env` file or API key to GitHub.

### 4. Run the backend

```bash
python -m uvicorn api.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Run the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

```text
http://localhost:5173/
```

Make sure both backend and frontend are running.

## 🔗 API Endpoints

| Method | Endpoint            | Description                    |
| ------ | ------------------- | ------------------------------ |
| GET    | `/`                 | API welcome information        |
| GET    | `/health`           | Checks backend health          |
| POST   | `/investigate`      | Runs incident investigation    |
| GET    | `/incidents/memory` | Retrieves historical incidents |

Interactive API documentation is available at `/docs`.

## 🧪 Testing

Run the project tests using:

```bash
pytest
```

The test suite covers agent failures, error normalization, incident memory, similarity matching, severity assessment, validation, and workflow utilities.

## 📊 Dashboard

The React dashboard contains:

- Dashboard overview
- Incidents
- Agent Activity
- Incident Memory

It displays investigation results received from the FastAPI backend.

## 🎯 Project Objective

The main objective is to demonstrate how multiple AI agents can collaborate to investigate production incidents, analyze errors, support debugging decisions, and reuse historical incident knowledge.

## 👩‍💻 Author

**Akshika Tyagi**

AI Production Incident Commander — Multi-Agent AI Project.
