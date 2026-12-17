
import json
import os
import urllib.request


class DeveloperAgent:

    def __init__(self):

        self.name = "Developer Agent"
        self.status = "ready"

        self.model = os.getenv(
            "AGENTRA_MODEL",
            "qwen2.5:3b"
        )

        self.api_url = os.getenv(
            "OLLAMA_URL",
            "http://localhost:11434/api/generate"
        )

        self.previous_solution = None

    def reset(self):
        """Clear workflow-specific proposal history."""

        self.previous_solution = None
        self.status = "ready"

    def execute(self, research, feedback=None):

        findings = ""

        try:

            # 1. Validate research

            if not isinstance(research, dict):
                raise ValueError(
                    "Research must be a dictionary"
                )

            findings = research.get("findings", "")

            if (
                not isinstance(findings, str)
                or not findings.strip()
            ):
                raise ValueError(
                    "Research findings are missing"
                )

            # 2. Normalize feedback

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

            # 3. Build the appropriate prompt

            if feedback is not None:

                previous_solution = (
                    self.previous_solution
                    or "No previous proposal available."
                )

                prompt = f"""
You are AGENTRA's Software Developer Agent.

Your job is to improve a software development proposal
based on validation feedback.

You must make actual technical improvements.
Do not simply rewrite the same proposal.

ORIGINAL RESEARCH:

{findings[:3500]}

PREVIOUS PROPOSAL:

{previous_solution[:6500]}

VALIDATION FEEDBACK:

{feedback[:2500]}

YOUR REVISION TASK:

For EVERY issue in the feedback:

1. Identify the exact problem.
2. Identify the affected component.
3. Explain the technical correction.
4. Specify the expected application behavior.

IMPORTANT ERROR-HANDLING REQUIREMENTS:

For this student task management application,
provide concrete implementation details for:

A. DATABASE CONNECTION FAILURE

Explain:
- How connection timeouts are detected.
- How a limited retry strategy works.
- What happens when the database remains unavailable.
- How the API responds when data cannot be retrieved.

B. DATABASE TRANSACTION FAILURE

Explain:
- Which operations need transactions.
- How Sequelize transactions are used.
- How rollback prevents partial updates.
- Why unsafe operations must not be blindly retried.

C. AUTHENTICATION FAILURE

Explain:
- How invalid credentials are rejected.
- How JWT signatures and expiration are checked.
- What happens when a token is missing or expired.
- Use HTTP 401 for unauthenticated requests.

D. AUTHORIZATION FAILURE

Explain:
- How the authenticated user's identity is checked.
- How task ownership is verified before updates or deletion.
- Use HTTP 403 for authenticated users without permission.

E. INPUT VALIDATION FAILURE

Explain:
- How Joi validates required fields and data types.
- How invalid input is rejected before database operations.
- Use HTTP 400 with a safe validation error response.

F. API AND SERVICE FAILURE

Explain:
- How request timeouts are configured.
- Which temporary failures can be retried.
- How duplicate task creation is prevented where relevant.
- What response is returned when a dependency is unavailable.

API AND SERVICE FAILURE HANDLING:
- Detect API request timeouts using a defined timeout configuration (for example, 5 seconds).
- Use a limited retry strategy (maximum 2 retries) with a short delay for retryable failures.
- Retry only safe or idempotent requests. Do not blindly retry operations that could create duplicate tasks.
- If the external service remains unavailable, return HTTP 503 with a safe error response.
- Handle gateway timeouts with HTTP 504 where appropriate.

G. UNEXPECTED EXCEPTIONS

Explain:
- How Express centralized error middleware works.
- How unexpected exceptions are logged.
- How HTTP 500 responses avoid exposing internal details.
- How database connections and other resources are released.

H. LOGGING

Explain:
- What information is logged.
- How sensitive information such as passwords and tokens
  is excluded from logs.

TECHNICAL RULES:

- Use the existing technology stack unless a change is necessary.
- Prefer a modular monolithic architecture for this application.
- Do not introduce unnecessary microservices.
- Use concrete actions rather than vague promises.
- Do not invent successful test results.
- Do not claim that code has been implemented or executed.

REVISION QUALITY CHECK:

Before returning your answer, verify internally:

1. Every feedback issue has a corresponding correction.
2. The corrections contain implementation details.
3. Appropriate HTTP responses are specified.
4. Error handling is consistent with the architecture.
5. The revised proposal does not repeat generic explanations.

OUTPUT FORMAT:

1. Solution Overview
2. Architecture
3. Technology Stack
4. Core Components
5. Implementation Steps
6. Reliability and Error Handling
7. Security
8. Feedback Resolution
9. Expected Output

FEEDBACK RESOLUTION:

For each issue, state:
- Original issue.
- Technical correction.
- Affected component.
- Expected behavior after correction.

Return the COMPLETE revised proposal.
"""

            else:

                prompt = f"""
You are AGENTRA's Software Developer Agent.

Create a complete and practical software development
proposal using the supplied research.

RESEARCH:

{findings[:4000]}

APPLICATION REQUIREMENTS:

Build a reliable student task management application
supporting:

- User registration and login.
- Secure authentication.
- Task creation.
- Task editing.
- Task deletion.
- Task deadlines.
- Persistent database storage.
- Individual user task ownership.

ARCHITECTURE:

Prefer a modular monolithic architecture.

Explain:
- Frontend.
- Backend.
- API communication.
- Database.
- Authentication middleware.
- Validation middleware.
- Centralized error handling.

TECHNOLOGY SELECTION:

Choose an appropriate stack.

A possible stack is:

Frontend:
React.js.

Backend:
Node.js and Express.js.

Database:
PostgreSQL.

ORM:
Sequelize.js.

Validation:
Joi.

Authentication:
JWT.

Explain the purpose of each technology.

RELIABILITY AND ERROR HANDLING:

Explain concrete handling for:

1. Database connection failures.
2. Transaction rollback.
3. Invalid credentials and expired tokens.
4. Unauthorized task access.
5. Invalid and missing inputs.
6. API timeouts and unavailable dependencies.
7. Unexpected application exceptions.
8. Secure logging and safe error responses.
9. Resource cleanup.

For every relevant failure:

- Explain what fails.
- Explain how it is detected.
- Explain the technical action.
- Explain the expected response.

Use appropriate HTTP status codes:

400: Invalid input.
401: Unauthenticated request.
403: Unauthorized access.
404: Resource not found.
500: Unexpected server error.
503: Service temporarily unavailable.

SECURITY:

Explain password hashing, JWT validation,
authorization, input validation and data protection.

IMPLEMENTATION:

Provide realistic development steps.

TESTING:

Describe unit, integration and failure-handling tests.

GENERAL RULES:

- Keep architecture practical.
- Avoid unnecessary infrastructure.
- Explain technical decisions.
- Do not use vague error-handling statements.
- Never claim code was executed or tested.

OUTPUT FORMAT:

1. Solution Overview
2. Architecture
3. Technology Stack
4. Core Components
5. Implementation Steps
6. Reliability and Error Handling
7. Security
8. Expected Output

Return the complete proposal.
"""

            # 4. Send request to Ollama
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "keep_alive": "10m",
                "options": {
                    "temperature": 0.1,
                    "num_ctx": 8192,
                    "num_predict": 5000 if feedback is not None else 1800
                }
            }


            request = urllib.request.Request(
                self.api_url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json"
                },
                method="POST"
            )

            with urllib.request.urlopen(
                request,
                timeout=900
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            solution = result.get(
                "response", ""
            ).strip()

            if not solution:
                raise RuntimeError(
                    "AI returned an empty development proposal"
                )

            if result.get("done") is False:

                raise RuntimeError(
                    "Developer response was truncated"
                )

            # 5. Save successful proposal

            self.previous_solution = solution
            self.status = "success"

            return {
                "agent": self.name,
                "research_input": findings,
                "solution": solution,
                "revision": feedback is not None,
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
