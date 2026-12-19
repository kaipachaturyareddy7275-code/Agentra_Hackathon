
import json
import os
from agents.llm_client import generate_text


class ResearcherAgent:

    def __init__(self):
        self.name = "Researcher Agent"
        self.status = "ready"

        self.model = os.getenv(
            "AGENTRA_MODEL",
            "openai/gpt-oss-20b"
        )

    def execute(
        self,
        task,
        simulate_failure=False,
        simulate_transient_failure=False,
        attempt=1
    ):

        try:
            print(f"\n{self.name} - Attempt {attempt}")

            if not isinstance(task, str) or not task.strip():
                raise ValueError("Invalid research task")

            if simulate_failure:
                raise RuntimeError("Research service unavailable")

            if simulate_transient_failure and attempt == 1:
                raise RuntimeError("Temporary connection failure")

            prompt = f"""
You are AGENTRA's Researcher Agent.

Analyze this software development task and prepare
a concise technical research report for the Developer Agent.

TASK:
{task[:3000]}

Use exactly these seven sections:

1. Problem Understanding
2. Important Requirements
3. Relevant Technical Concepts
4. Possible Approaches
5. Recommended Approach
6. Potential Challenges
7. Expected Outcome

RULES:
- Be technically accurate and practical.
- Recommend the simplest suitable architecture.
- Respect all requirements in the task.
- Avoid unnecessary technologies.
- Identify assumptions and uncertainties.
- Do not claim internet research.
- Give useful information for implementation.
- Keep the report concise.
"""

            result = {
                "response": generate_text(
                    prompt=prompt,
                    model=self.model,
                    temperature=0.2,
                    max_tokens=2048,
                    timeout=180,
                    json_mode=False,
                    reasoning_effort="low"
                )
            }

            findings = result.get("response", "").strip()

            if not findings:
                raise RuntimeError(
                    "AI returned an empty research report"
                )

            self.status = "success"

            print("Research completed successfully.")

            return {
                "agent": self.name,
                "task": task,
                "findings": findings,
                "status": "success",
                "error": None,
                "attempt": attempt,
                "model": self.model
            }

        except Exception as error:

            self.status = "failed"

            print(f"Research failed: {error}")

            return {
                "agent": self.name,
                "task": task,
                "findings": None,
                "status": "failed",
                "error": str(error),
                "attempt": attempt,
                "model": self.model
            }
