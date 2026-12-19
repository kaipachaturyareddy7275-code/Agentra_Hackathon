
import os
from agents.llm_client import generate_text
from agents.stack_validator import validate_technology_stack
import re


class DeveloperAgent:

    def __init__(self):

        self.name = "Developer Agent"
        self.status = "ready"

        self.model = os.getenv(
            "AGENTRA_MODEL",
            "openai/gpt-oss-20b"
        )

        self.previous_solution = None

    def reset(self):
        self.previous_solution = None
        self.status = "ready"

    def execute(self, research, feedback=None):

        findings = ""

        try:

            # 1. Validate research

            if not isinstance(research, dict):
                raise ValueError("Research must be a dictionary")

            findings = research.get("findings", "")

            if not isinstance(findings, str) or not findings.strip():
                raise ValueError("Research findings are missing")

            # 2. Validate feedback

            if feedback is not None:

                if isinstance(feedback, list):
                    feedback = "\n".join(
                        str(item).strip()
                        for item in feedback
                        if str(item).strip()
                    )

                elif isinstance(feedback, str):
                    feedback = feedback.strip()

                else:
                    raise ValueError(
                        "Feedback must be a string or list"
                    )

                if not feedback:
                    raise ValueError(
                        "Revision feedback cannot be empty"
                    )

            # 3. Prepare compact context

            forbidden_names = (
                r"\b(?:Express|PostgreSQL|Sequelize|MongoDB|Mongoose|Joi)\b"
            )

            original_context = "\n".join(
                line
                for line in findings[:3000].splitlines()
                if not re.search(forbidden_names, line, re.IGNORECASE)
            )

            revision_feedback = (
                feedback[:2000]
                if feedback is not None
                else ""
            )

            is_revision = feedback is not None

            revision_instructions = (
                "THIS IS A REVISION. Resolve every item in the feedback:\n"
                + revision_feedback
                + "\n\nMANDATORY REVISION ACTIONS:\n"
                "1. Explicitly explain how authenticated user identity "
                "and task ownership are verified before accessing data.\n"
                "2. Explain Pydantic validation before database operations "
                "and the resulting HTTP 422 response.\n"
                "3. Explain server-side exception logging with stack traces.\n"
                "4. Explicitly state that stack traces and internal details "
                "are never returned to API users.\n"
                "5. Explain how sessions, connections and open resources "
                "are released even after unexpected exceptions.\n"
                "6. Address every additional issue in the feedback.\n"
                "7. Rewrite the complete proposal, not just the missing "
                "paragraphs. Preserve the mandatory technology stack.\n"
                "8. Do not claim that a heading alone resolves an issue."
                if is_revision
                else "This is the initial proposal."
            )

            # 4. Build development prompt

            prompt = f"""
You are AGENTRA's Software Developer Agent.

Generate a complete, technically accurate development
proposal for the original user task.

ORIGINAL TASK AND RESEARCH:
{original_context}

MANDATORY TECHNOLOGY STACK:

- Python
- FastAPI
- SQLite
- SQLAlchemy
- Pydantic
- JWT authentication
- bcrypt password hashing
- Pytest
- FastAPI TestClient

Do not replace these technologies.

APPLICATION REQUIREMENTS:

Build a secure task management REST API supporting:

- User registration and login.
- JWT authentication.
- Task creation, retrieval, updating and deletion.
- User-specific task ownership.
- Pydantic validation.
- SQLAlchemy database operations.
- SQLite persistence.
- Atomic database transactions and rollback.
- Centralized error handling.
- Automated tests.

REQUIRED ENDPOINTS:

POST /auth/register
POST /auth/login
GET /tasks
POST /tasks
GET /tasks/{{task_id}}
PUT /tasks/{{task_id}}
DELETE /tasks/{{task_id}}
GET /health

ARCHITECTURE:

Use a modular monolithic Python application.

Explain the responsibilities of:
- FastAPI application and routers.
- SQLite configuration.
- SQLAlchemy models and sessions.
- Pydantic schemas.
- Authentication and authorization dependencies.
- Task ownership verification.
- Centralized exception handling.
- Automated tests.

PROJECT STRUCTURE:

Include:
main.py
database.py
models.py
schemas.py
auth.py
dependencies.py
routers/
tests/

IMPLEMENTATION STEPS:

Explain project setup, database configuration,
model and schema creation, authentication,
CRUD implementation, error handling and testing.

RELIABILITY AND ERROR HANDLING:

Section 6 MUST contain all seven headings below,
written exactly as shown.

Do not merely repeat the headings.
Give concrete procedures, mechanisms and outcomes
under every heading.

### DATABASE CONNECTION FAILURE

Explain:
- How SQLAlchemy detects connection failures.
- How connection timeouts are configured and handled.
- Maximum 2 retries for appropriate transient failures.
- Retry delays and when retries must stop.
- How the application fails safely.
- When HTTP 503 is returned.

### DATABASE TRANSACTION FAILURE

Explain:
- How SQLAlchemy transactions are started.
- When session.commit() is performed.
- How session.rollback() handles failures.
- How partial updates are prevented.
- How sessions and connections are closed in finally
  blocks or equivalent context-managed cleanup.

### AUTHENTICATION FAILURE

Explain:
- How invalid credentials are detected.
- How missing and malformed JWTs are rejected.
- How token signatures are verified.
- How token expiration is checked.
- How HTTP 401 responses are returned safely.

### AUTHORIZATION FAILURE

Explain:
- How the authenticated user's identity is obtained.
- How the task owner ID is compared with the authenticated
  user's ID before every read, update or delete.
- How unauthorized access is prevented.
- How HTTP 403 responses are handled.

### INPUT VALIDATION FAILURE

Explain:
- How Pydantic validates request bodies and parameters.
- How required fields, data types and field constraints
  are checked before database operations.
- How invalid input is rejected.
- How HTTP 422 responses are returned.

### API AND SERVICE FAILURE

Explain:
- How request and database operation timeouts are detected.
- How bounded retries are applied only to safe operations.
- How duplicate operations and repeated writes are prevented.
- How HTTP 503 and 504 responses are handled.

### UNEXPECTED EXCEPTIONS

Explain:
- How centralized FastAPI exception handlers catch
  unexpected exceptions.
- How full exception details and stack traces are logged
  on the server using Python logging.
- How API users receive a generic HTTP 500 response
  without internal paths, SQL, secrets or stack traces.
- How database sessions, connections and other open
  resources are released using finally blocks or
  context managers, including when exceptions occur.

SECURITY:

Explain secure bcrypt password hashing, JWT signature
verification, token expiration, authorization,
ownership checks, input validation, environment-based
secret management and safe API responses.

LOGGING:

Explain:
- Python logging configuration.
- Appropriate log levels.
- Exception logging with diagnostic details.
- Exclusion of passwords, JWT tokens and secrets.
- Separation of internal diagnostic logs from API responses.

TEST STRATEGY:

Describe tests using Pytest, FastAPI TestClient and
an isolated SQLite test database.

Cover:
- Registration and login.
- Invalid credentials and expired JWTs.
- All task CRUD operations.
- User ownership and authorization.
- Invalid and missing input.
- Database connection failures.
- Transaction rollback.
- Unexpected exceptions.
- Safe error responses.
- Resource cleanup.

REVISION FEEDBACK:

{revision_instructions}

OUTPUT FORMAT:

1. Solution Overview
2. Architecture
3. Technology Stack
4. Core Components
5. Implementation Steps
6. Reliability and Error Handling
7. Security
8. Feedback Resolution (include only for revisions)
9. Expected Output

FINAL QUALITY CHECK:

Before responding, verify:

1. All mandatory technologies are included.
2. All required endpoints are covered.
3. Authentication and task ownership are explained.
4. All seven error-handling headings are present.
5. Every heading has concrete technical procedures.
6. Transaction rollback is explained.
7. Resource cleanup after exceptions is explained.
8. Internal details are excluded from API responses.
9. Logging is explained.
10. Tests cover normal and failure cases.
11. No alternative technology stack is introduced.

Do not claim implementation or successful testing.
Return the complete proposal.
"""

            # 5. Generate proposal

            response = generate_text(
                prompt=prompt,
                model=self.model,
                temperature=0.1,
                max_tokens=6144,
                timeout=900,
                json_mode=False,
                reasoning_effort="low"
            )

            solution = (
                response.strip()
                if isinstance(response, str)
                else ""
            )

            if not solution:
                raise RuntimeError(
                    "AI returned an empty development proposal"
                )
            stack_issues = validate_technology_stack(solution)

            if stack_issues:
                raise RuntimeError(
                    "Developer generated an invalid technology stack: "
                    + " ".join(stack_issues)
                )

            # 6. Save successful proposal

            self.previous_solution = solution
            self.status = "success"

            return {
                "agent": self.name,
                "research_input": findings,
                "solution": solution,
                "revision": is_revision,
                "status": "success",
                "error": None,
                "model": self.model
            }

        except Exception as error:

            self.status = "error"

            return {
                "agent": self.name,
                "research_input": findings,
                "solution": None,
                "revision": feedback is not None,
                "status": "error",
                "error": str(error),
                "model": self.model
            }
