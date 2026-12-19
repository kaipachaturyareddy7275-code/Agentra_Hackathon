
import json
import os
import re

from agents.llm_client import generate_text
from agents.stack_validator import validate_technology_stack

class ReviewerAgent:

    def __init__(self):

        self.name = "Reviewer Agent"
        self.status = "ready"

        self.model = os.getenv(
            "AGENTRA_MODEL",
            "openai/gpt-oss-20b"
        )

        self.required_technologies = [
            "Python",
            "FastAPI",
            "SQLite",
            "SQLAlchemy",
            "Pydantic"
        ]

        self.forbidden_technologies = [
            "Express",
            "PostgreSQL",
            "Sequelize",
            "MongoDB",
            "Mongoose",
            "Joi"
        ]

    def validate_technology_stack(self, solution):

        return validate_technology_stack(solution)

    def execute(self, solution, force_rejection=False):

        try:

            if (
                not isinstance(solution, str)
                or len(solution.strip()) < 20
            ):

                raise ValueError(
                    "Invalid or incomplete development proposal"
                )

            if force_rejection:

                self.status = "revision_required"

                return {
                    "agent": self.name,
                    "review": "Revision required.",
                    "approved": False,
                    "feedback": (
                        "Improve the technical details, explain the "
                        "security approach, and ensure the architecture "
                        "is appropriate for the task."
                    ),
                    "status": "revision_required",
                    "model": self.model
                }

            # FIRST DETERMINISTIC TECHNOLOGY CHECK.
            # Reject incorrect architecture before calling Groq.

            technology_issues = self.validate_technology_stack(
                solution
            )

            if technology_issues:

                self.status = "revision_required"

                return {
                    "agent": self.name,
                    "review": (
                        "Proposal rejected because it does not "
                        "follow the mandatory technology architecture."
                    ),
                    "approved": False,
                    "feedback": " ".join(technology_issues),
                    "status": "revision_required",
                    "model": self.model
                }

            prompt = f"""
You are AGENTRA's independent Reviewer Agent.

Critically evaluate this software development proposal.

PROPOSAL:
{solution[:10000]}

MANDATORY ORIGINAL TASK REQUIREMENTS:

Build a secure REST API for a task management application.

The required architecture is:

- Python
- FastAPI
- SQLite
- SQLAlchemy for database operations
- Pydantic for input validation

The application must include:

1. User authentication.
2. Task CRUD operations.
3. Input validation.
4. Database transactions.
5. Secure password handling.
6. Error handling.
7. Automated tests.
8. A clear implementation plan.
9. A clear test strategy.

STRICT TECHNOLOGY RULES:

- FastAPI must be the backend framework.
- SQLite must be the database.
- SQLAlchemy must handle database operations.
- Pydantic must handle request validation.
- Python must be the implementation language.
- Do not approve substituted backend frameworks,
  databases, ORMs, or validation libraries.
- Do not approve a proposal merely because it describes
  a technically valid alternative architecture.
- Preserve the original task requirements during revisions.

EVALUATE:

1. Technical correctness.
2. Completeness of required features.
3. Security and data protection.
4. Error handling and reliability.
5. Implementation feasibility.
6. Architecture simplicity and suitability.
7. Consistency with the mandatory technology stack.

REVIEW RULES:

- Prefer simple architectures.
- Do not demand unnecessary technologies.
- Do not recommend microservices without a genuine need.
- Check authentication and secure password storage.
- Check input validation and database transactions.
- Check error handling and automated tests.
- Do not invent requirements.
- Do not reject for optional improvements.
- Reject missing or substituted mandatory technologies.
- Rejections must contain specific actionable feedback.

Return ONLY valid JSON:

{{
    "approved": true,
    "review": "Concise technical evaluation",
    "feedback": null
}}

For rejection:
- approved must be false.
- review must explain important shortcomings.
- feedback must explain exactly what Developer should fix.
"""

            response = generate_text(
                prompt=prompt,
                model=self.model,
                temperature=0.1,
                max_tokens=1536,
                timeout=180,
                json_mode=True,
                reasoning_effort="low"
            )

            ai_response = json.loads(response)

            approved = ai_response.get("approved")

            if not isinstance(approved, bool):

                raise ValueError(
                    "Reviewer returned an invalid approval decision"
                )

            review = ai_response.get("review")

            if (
                not isinstance(review, str)
                or not review.strip()
            ):

                raise ValueError(
                    "Reviewer returned an empty review"
                )

            feedback = ai_response.get("feedback")

            # SECOND DETERMINISTIC TECHNOLOGY CHECK.
            # The AI cannot override mandatory stack requirements.

            final_technology_issues = (
                self.validate_technology_stack(solution)
            )

            if final_technology_issues:

                self.status = "revision_required"

                return {
                    "agent": self.name,
                    "review": (
                        "Proposal rejected by mandatory "
                        "technology compliance validation."
                    ),
                    "approved": False,
                    "feedback": " ".join(final_technology_issues),
                    "status": "revision_required",
                    "model": self.model
                }

            if approved:

                self.status = "success"
                feedback = None

            else:

                if (
                    not isinstance(feedback, str)
                    or not feedback.strip()
                ):

                    raise ValueError(
                        "Rejected proposal has no actionable feedback"
                    )

                self.status = "revision_required"

            return {
                "agent": self.name,
                "review": review.strip(),
                "approved": approved,
                "feedback": feedback,
                "status": self.status,
                "model": self.model
            }

        except Exception as error:

            self.status = "error"

            return {
                "agent": self.name,
                "review": "Review could not be completed.",
                "approved": False,
                "feedback": None,
                "error": str(error),
                "status": "error",
                "model": self.model
            }
