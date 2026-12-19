# AGENTRA

### Multi-Agent Intelligence • Workflow Coordination • Reliability Monitoring

AGENTRA is a multi-agent AI workflow system designed to coordinate specialized AI agents to research tasks, generate technical solution proposals, review their quality, and validate the results.

When a proposal does not meet the required quality standards, AGENTRA sends structured feedback to the Developer Agent, which revises the proposal before it is reviewed and tested again.

The goal is to demonstrate intelligent collaboration between AI agents through coordinated workflows, automated evaluation, feedback-driven revisions, and reliability monitoring.

Demonstration : https://drive.google.com/file/d/1JGuPw_pA9m_D4iIdV51vNuaqwf6aggvb/view?usp=sharing 
---

## Live Deployment

AGENTRA is publicly deployed and accessible through the following links:

| Service              | Link                                                                                                                             |
| -------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Live Dashboard       | [https://agentrahackathon-lzbntyqcvspvuqvcckai9r.streamlit.app/](https://agentrahackathon-lzbntyqcvspvuqvcckai9r.streamlit.app/) |
| Backend API          | [https://agentra-backend-948u.onrender.com/](https://agentra-backend-948u.onrender.com/)                                         |
| Backend Health Check | [https://agentra-backend-948u.onrender.com/health](https://agentra-backend-948u.onrender.com/health)                             |

The Streamlit dashboard provides the user interface for interacting with AGENTRA workflows, while the Render service hosts the FastAPI backend.

---

## Team TrioStack

**Team Name:** TrioStack
**Team Size:** 3

| Team Member                      | Role        |
| -------------------------------- | ----------- |
| Venkata Raja Vardhan Reddy Kaipa | Team Leader |
| Chaturya Reddy Kaipa             | Team Member |
| Venkata Narayana Atmakuri        | Team Member |

---

## Key Features

- **Multi-Agent Collaboration:** Coordinates specialized Researcher, Developer, Reviewer, and Tester agents.
- **Automated Research:** Analyzes user tasks and identifies requirements, technologies, and possible approaches.
- **AI-Powered Development:** Generates structured technical solution proposals.
- **Intelligent Review:** Reviews proposals and provides improvement feedback.
- **Automatic Revision:** Sends proposals that fail validation back to the Developer Agent for improvement.
- **Quality Evaluation:** Evaluates proposals against seven quality criteria.
- **Workflow Tracking:** Tracks agent executions, revisions, retries, and execution time.
- **Database Management:** Stores workflow history and execution results using SQLite.
- **Monitoring Dashboard:** Provides a visual interface for monitoring workflow execution and analytics.
- **Failure Handling:** Manages workflow failures and controlled revision cycles.

---

## System Architecture

AGENTRA follows a coordinated multi-agent architecture in which each agent performs a specialized responsibility.

<img width="1536" height="1024" alt="AGENTRA Multi-Agent Workflow Architecture" src="https://github.com/user-attachments/assets/35fbbda6-0d7a-41e4-8093-2d51678be216" />


<img width="2300" height="1504" alt="mermaid-diagram" src="https://github.com/user-attachments/assets/62bc457f-d0a7-46f4-b63f-f7e9693490a4" />



### Agents and Components

1. **Researcher Agent**

   - Understands the user's task.
   - Identifies functional and technical requirements.
   - Researches suitable technologies and approaches.
   - Produces structured research findings.

2. **Developer Agent**

   - Uses research findings to generate a technical solution proposal.
   - Follows mandatory technology requirements.
   - Incorporates feedback from the Reviewer and Tester.
   - Revises proposals when necessary.

3. **Reviewer Agent**

   - Reviews the generated proposal.
   - Checks technical alignment and completeness.
   - Approves the proposal or provides feedback.

4. **Tester Agent**

   - Evaluates the proposal against seven quality criteria.
   - Identifies missing or insufficient details.
   - Passes or rejects the proposal based on evaluation results.

5. **Coordinator**

   - Manages communication between agents.
   - Controls workflow execution.
   - Sends validation feedback to the Developer Agent.
   - Manages retries and revision limits.

6. **Database**

   - Stores workflow execution records.
   - Maintains workflow status and agent execution metrics.
   - Supports workflow history and analytics.

7. **Dashboard**

   - Displays workflow execution results.
   - Provides workflow history and analytics.
   - Supports monitoring and database management.

### Workflow Execution

**Normal Workflow:**

User Task → Researcher → Developer → Reviewer → Tester

**Feedback and Revision Workflow:**

Tester → Coordinator → Developer (Revision) → Reviewer → Tester

If the proposal fails evaluation, the Coordinator sends feedback to the Developer Agent. The revised proposal is then reviewed and tested again.

The process continues until the proposal passes validation or the configured workflow limits are reached.

---

## Technology Stack

| Component                | Technology                |
| ------------------------ | ------------------------- |
| Programming Language     | Python                    |
| Backend Framework        | FastAPI                   |
| AI Model Provider        | Groq API                  |
| Language Model           | openai/gpt-oss-20b        |
| Frontend Dashboard       | Streamlit                 |
| Database                 | SQLite                    |
| API Server               | Uvicorn                   |
| Configuration Management | Python dotenv             |
| Version Control          | Git                       |
| Code Hosting             | GitHub                    |
| Backend Deployment       | Render                    |
| Dashboard Deployment     | Streamlit Community Cloud |

---

## Project Structure

```text
AGENTRA/
│
├── agents/
│   ├── researcher.py
│   ├── developer.py
│   ├── reviewer.py
│   ├── tester.py
│   ├── llm_client.py
│   └── stack_validator.py
│
├── backend/
│
├── config/
│
├── coordination/
│   └── orchestrator.py
│
├── database/
│   └── db.py
│
├── evaluation/
│   └── metrics.py
│
├── frontend/
│   └── dashboard.py
│
├── logs/
│
├── tests/
│
├── main.py
├── requirements.txt
├── README.md
├── test_failure.py
├── test_workflow.py
└── .gitignore
```

---

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/kaipachaturyareddy7275-code/Agentra_Hackathon.git
cd Agentra_Hackathon
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory:

```env
GROQ_API_KEY=your_groq_api_key
AGENTRA_MODEL=openai/gpt-oss-20b
```

Replace `your_groq_api_key` with your actual Groq API key.

**Important:** Never upload `.env` or expose API credentials in a public repository.

---

## Running AGENTRA Locally

AGENTRA uses a FastAPI backend and a Streamlit dashboard.

### 1. Start the Backend

Open a terminal and execute:

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Backend API:

```text
http://127.0.0.1:8000/
```

Health check:

```text
http://127.0.0.1:8000/health
```

### 2. Start the Dashboard

Open another terminal, activate the virtual environment, and execute:

```powershell
$env:AGENTRA_API_URL="http://127.0.0.1:8000"
python -m streamlit run frontend/dashboard.py
```

Open the local dashboard URL displayed in the terminal.

---

## Quality Evaluation

The Tester Agent evaluates every generated proposal against seven quality criteria:

| Evaluation Criteria        | Purpose                                                            |
| -------------------------- | ------------------------------------------------------------------ |
| Functional Completeness    | Checks whether the required functionality is covered.              |
| Technical Consistency      | Checks technology and architectural consistency.                   |
| Security                   | Evaluates security considerations and protections.                 |
| Error Handling             | Checks handling of failures and unexpected exceptions.             |
| Reliability                | Evaluates reliability and failure-management strategies.           |
| Testability                | Checks testing approaches and validation strategies.               |
| Implementation Feasibility | Evaluates whether the proposed solution is practical to implement. |

A proposal must pass all seven evaluation checks to successfully complete the validation stage.

---

## Workflow Monitoring and Analytics

The AGENTRA Command Center provides a dashboard for monitoring workflow execution.

Key capabilities include:

- **Overview:** Displays workflow status and latest execution results.
- **Workflow History:** Tracks previously executed workflows.
- **Analytics:** Displays workflow execution metrics and performance information.
- **Database Management:** Provides access to stored workflow records.
- **Agent Execution Tracking:** Displays agent activity, revisions, and retries.

Workflow metrics include execution time, total agent executions, retries, revisions, and final workflow status.

---

## Example Workflow Result

AGENTRA successfully completed a student task-management REST API proposal evaluation.

**Task:** Design a simple student task management REST API using Python, FastAPI and SQLite. Include CRUD operations, input validation, authentication, security and error handling.

| Metric                |         Result |
| --------------------- | -------------: |
| Workflow Status       |      Completed |
| Execution Time        | 137.04 seconds |
| Agent Executions      |              7 |
| Revisions             |              1 |
| Retries               |              0 |
| Tester Quality Checks |     7/7 Passed |

The initial proposal received feedback from the Tester Agent. The Developer Agent generated a revised proposal, which was subsequently approved by the Reviewer and passed all seven Tester evaluation checks.

This demonstrates AGENTRA's feedback-driven revision and validation workflow.

---

## Security and Reliability

AGENTRA incorporates several application-level practices:

- API credentials are configured through environment variables.
- Secrets are excluded from version control.
- Workflow failures are handled through application-level error handling.
- Agent execution and revision limits help control workflow cycles.
- The Tester Agent evaluates security and reliability considerations in generated proposals.
- Workflow execution metrics are stored for monitoring and analysis.

---

## Current Scope and Limitations

AGENTRA currently focuses on automated technical research, solution proposal generation, review, feedback-driven revision, and quality evaluation.

It evaluates generated technical proposals; it does not independently generate, execute, or deploy the complete application described in every proposal.

---

## Future Enhancements

- Automated code generation.
- Execution and testing of generated applications.
- Expanded multi-agent capabilities.
- Advanced workflow monitoring and analytics.
- Improved persistent database support.
- More comprehensive automated testing.

---

## GitHub Repository

**Source Code:**
[https://github.com/kaipachaturyareddy7275-code/Agentra_Hackathon](https://github.com/kaipachaturyareddy7275-code/Agentra_Hackathon)

---

**AGENTRA — Intelligent Collaboration Through Multi-Agent AI.**

Built by Team TrioStack for the Infriqa Design. Build. Operate. Challenge.
