
import json
import os
import urllib.request


class ReviewerAgent:

    def __init__(self):

        self.name = "Reviewer Agent"
        self.status = "ready"

        self.model = os.getenv(
            "AGENTRA_MODEL",
            "qwen2.5:3b"
        )

        self.api_url = os.getenv(
            "OLLAMA_URL",
            "http://localhost:11434/api/generate"
        )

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

            prompt = f"""
You are AGENTRA's independent Reviewer Agent.

Critically evaluate this software development proposal.

PROPOSAL:
{solution[:6500]}

Evaluate:

1. Technical correctness
2. Completeness of required features
3. Security and data protection
4. Error handling and reliability
5. Implementation feasibility
6. Architecture simplicity and suitability
7. Consistency of technology choices

REVIEW RULES:

- Prefer simple architectures.
- Do not demand unnecessary technologies.
- Do not recommend microservices without a genuine need.
- Check database suitability.
- Check authentication and password storage.
- Check input validation and error handling.
- Do not invent requirements.
- Do not reject for optional improvements.
- Approve practical proposals with only minor shortcomings.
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

            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "keep_alive": "10m",
                "format": "json",
                "options": {
                    "temperature": 0.1,
                    "num_ctx": 4096,
                    "num_predict": 350
                }
            }

            request = urllib.request.Request(
                self.api_url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            with urllib.request.urlopen(
                request,
                timeout=180
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            ai_response = json.loads(
                result.get("response", "{}")
            )

            approved = ai_response.get("approved")

            if not isinstance(approved, bool):
                raise ValueError(
                    "Reviewer returned an invalid approval decision"
                )

            review = ai_response.get("review")

            if not isinstance(review, str) or not review.strip():
                raise ValueError("Reviewer returned an empty review")

            feedback = ai_response.get("feedback")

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
