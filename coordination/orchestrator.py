
from agents.researcher import ResearcherAgent
from agents.developer import DeveloperAgent
from agents.reviewer import ReviewerAgent
from agents.tester import TesterAgent

from evaluation.metrics import WorkflowMetrics
from database.db import save_workflow


class MultiAgentCoordinator:

    def __init__(self):

        self.researcher = ResearcherAgent()
        self.developer = DeveloperAgent()
        self.reviewer = ReviewerAgent()
        self.tester = TesterAgent()

        self.max_research_attempts = 3
        self.max_revision_attempts = 3
        self.max_evaluation_attempts = 2

        self.required_technologies = [
            "Python",
            "FastAPI",
            "SQLite",
            "SQLAlchemy",
            "Pydantic"
        ]

    def run_workflow(
        self,
        task,
        simulate_research_failure=False,
        simulate_transient_failure=False,
        simulate_review_disagreement=False
    ):

        print("\n========== AGENTRA WORKFLOW ==========\n")

        metrics = WorkflowMetrics()
        trace = []

        def log(agent, event, details=None):

            entry = {
                "agent": agent,
                "event": event,
                "details": details
            }

            trace.append(entry)

            print(f"\n[{agent}] {event}")

            if details:
                print("Details:", details)

        def finish(result):

            report = metrics.generate_report(
                result["status"]
            )

            result["metrics"] = report
            result["trace"] = trace

            print("\n========== EVALUATION REPORT ==========")
            print(report)

            try:

                workflow_id = save_workflow(result)

                result["workflow_id"] = workflow_id

                print("\n========== FINAL STATUS ==========")
                print(result["status"].upper())
                print("WORKFLOW ID:", workflow_id)

            except Exception as error:

                result["workflow_id"] = None
                result["workflow_save_error"] = str(error)

                print("\n========== DATABASE SAVE ERROR ==========")
                print(str(error))

                print("\n========== FINAL STATUS ==========")
                print(result["status"].upper())

            return result

        def failed_result(
            research=None,
            development=None,
            review=None,
            testing=None,
            failed_agent="Coordinator"
        ):

            return finish({
                "task": task,
                "research": research,
                "development": development,
                "review": review,
                "testing": testing,
                "status": "failed",
                "failed_agent": failed_agent
            })

        # 1. RESET WORKFLOW-SPECIFIC STATE

        if hasattr(self.developer, "reset"):
            self.developer.reset()

        # 2. VALIDATE TASK

        if not isinstance(task, str) or not task.strip():

            log(
                "Coordinator",
                "Invalid task provided"
            )

            return failed_result()

        task = task.strip()

        # 3. RESEARCH PHASE

        research = None

        for attempt in range(
            1,
            self.max_research_attempts + 1
        ):

            metrics.record_execution("Researcher")

            log(
                "Researcher",
                f"Starting research attempt {attempt}"
            )

            try:

                research = self.researcher.execute(
                    task,
                    simulate_failure=simulate_research_failure,
                    simulate_transient_failure=simulate_transient_failure,
                    attempt=attempt
                )

            except Exception as error:

                research = {
                    "status": "error",
                    "error": str(error),
                    "attempt": attempt
                }

            if (
                isinstance(research, dict)
                and research.get("status") == "success"
            ):

                findings = research.get("findings")

                if isinstance(findings, str) and findings.strip():

                    log(
                        "Researcher",
                        "Research completed successfully"
                    )

                    break

                research["status"] = "error"
                research["error"] = "Research findings are empty"

            log(
                "Researcher",
                "Research attempt failed",
                research.get("error")
                if isinstance(research, dict)
                else "Invalid research response"
            )

            if attempt < self.max_research_attempts:

                metrics.record_retry()

                log(
                    "Coordinator",
                    "Retrying research"
                )

        if (
            not isinstance(research, dict)
            or research.get("status") != "success"
            or not research.get("findings")
        ):

            return failed_result(
                research=research,
                failed_agent="Researcher Agent"
            )

        # 4. PRESERVE ORIGINAL TASK AND ARCHITECTURE REQUIREMENTS

        development_context = dict(research)

        original_findings = research["findings"]

        development_context["findings"] = f"""
ORIGINAL USER TASK:
{task}

MANDATORY TECHNOLOGY REQUIREMENTS:

The implementation MUST use:
- Python
- FastAPI
- SQLite
- SQLAlchemy
- Pydantic

Do not replace these technologies with:
- Express
- PostgreSQL
- Sequelize
- MongoDB
- Mongoose
- Joi

The original user task takes priority over assumptions
or alternative technologies suggested during research.

RESEARCH FINDINGS:

{original_findings}

DEVELOPMENT INSTRUCTIONS:

1. Follow the original task completely.
2. Preserve all mandatory technologies.
3. Use the research findings to guide implementation.
4. Include functional requirements and architecture.
5. Explain security and input validation.
6. Explain database transactions and rollback.
7. Include concrete error-handling strategies.
8. Include reliability and testing strategies.
9. Do not silently substitute the required architecture.
"""

        # 5. INITIAL DEVELOPMENT

        metrics.record_execution("Developer")

        log(
            "Developer",
            "Generating initial development proposal"
        )

        try:

            development = self.developer.execute(
                development_context
            )

        except Exception as error:

            development = {
                "status": "error",
                "error": str(error),
                "solution": None
            }

        if (
            not isinstance(development, dict)
            or development.get("status") != "success"
        ):

            log(
                "Developer",
                "Initial development failed",
                development.get("error")
                if isinstance(development, dict)
                else "Invalid response"
            )

            return failed_result(
                research=research,
                development=development,
                failed_agent="Developer Agent"
            )

        solution = development.get("solution")

        if not isinstance(solution, str) or not solution.strip():

            development["status"] = "error"
            development["error"] = "Developer returned an empty solution"

            return failed_result(
                research=research,
                development=development,
                failed_agent="Developer Agent"
            )

        # 6. REVIEW AND TEST FEEDBACK LOOP

        review = None
        testing = None

        failed_agent = None
        final_status = "failed"

        feedback = None

        # Initial proposal + maximum three revisions.

        for cycle in range(
            1,
            self.max_revision_attempts + 2
        ):

            print(
                f"\n========== VALIDATION CYCLE {cycle} =========="
            )

            feedback = None
            testing = None

            # 6A. REVIEW PHASE

            review = None

            for attempt in range(
                1,
                self.max_evaluation_attempts + 1
            ):

                metrics.record_execution("Reviewer")

                log(
                    "Reviewer",
                    f"Reviewing proposal - cycle {cycle}, "
                    f"attempt {attempt}"
                )

                try:

                    review = self.reviewer.execute(
                        solution,
                        force_rejection=(
                            simulate_review_disagreement
                            and cycle == 1
                        )
                    )

                except Exception as error:

                    review = {
                        "status": "error",
                        "approved": False,
                        "feedback": None,
                        "error": str(error)
                    }

                if (
                    isinstance(review, dict)
                    and review.get("status") != "error"
                ):
                    break

                log(
                    "Reviewer",
                    "Technical evaluation failure",
                    review.get("error")
                    if isinstance(review, dict)
                    else "Invalid reviewer response"
                )

                if attempt < self.max_evaluation_attempts:

                    metrics.record_retry()

                    log(
                        "Coordinator",
                        "Retrying Reviewer Agent"
                    )

            if (
                not isinstance(review, dict)
                or review.get("status") == "error"
            ):

                failed_agent = "Reviewer Agent"
                break

            if review.get("status") == "revision_required":

                if review.get("approved") is not False:

                    log(
                        "Coordinator",
                        "Inconsistent reviewer response"
                    )

                    failed_agent = "Reviewer Agent"
                    break

                feedback = review.get("feedback")
                failed_agent = "Reviewer Agent"

                log(
                    "Reviewer",
                    "Proposal rejected; revision required",
                    feedback
                )

            elif review.get("status") == "success":

                if review.get("approved") is not True:

                    log(
                        "Coordinator",
                        "Invalid reviewer approval response"
                    )

                    failed_agent = "Reviewer Agent"
                    break

                log(
                    "Reviewer",
                    "Proposal approved"
                )

                # 6B. TESTING PHASE

                testing = None

                for attempt in range(
                    1,
                    self.max_evaluation_attempts + 1
                ):

                    metrics.record_execution("Tester")

                    log(
                        "Tester",
                        f"Evaluating proposal - cycle {cycle}, "
                        f"attempt {attempt}"
                    )

                    try:

                        testing = self.tester.execute(solution)

                    except Exception as error:

                        testing = {
                            "status": "error",
                            "passed": False,
                            "issues": [],
                            "error": str(error)
                        }

                    if (
                        isinstance(testing, dict)
                        and testing.get("status") != "error"
                    ):
                        break

                    log(
                        "Tester",
                        "Technical evaluation failure",
                        testing.get("error")
                        if isinstance(testing, dict)
                        else "Invalid tester response"
                    )

                    if attempt < self.max_evaluation_attempts:

                        metrics.record_retry()

                        log(
                            "Coordinator",
                            "Retrying Tester Agent"
                        )

                if (
                    not isinstance(testing, dict)
                    or testing.get("status") == "error"
                ):

                    failed_agent = "Tester Agent"
                    break

                if testing.get("status") == "success":

                    checks = testing.get("checks")

                    valid_checks = (
                        isinstance(checks, dict)
                        and set(checks.keys())
                        == self.tester.required_checks
                        and all(
                            checks[key] is True
                            for key in self.tester.required_checks
                        )
                    )

                    if (
                        testing.get("passed") is not True
                        or not valid_checks
                    ):

                        log(
                            "Coordinator",
                            "Inconsistent tester approval: "
                            "not all required checks passed"
                        )

                        failed_agent = "Tester Agent"
                        break

                    log(
                        "Tester",
                        "All evaluation checks passed"
                    )

                    final_status = "completed"
                    failed_agent = None

                    break

                elif testing.get("status") == "revision_required":

                    if testing.get("passed") is not False:

                        log(
                            "Coordinator",
                            "Inconsistent tester rejection"
                        )

                        failed_agent = "Tester Agent"
                        break

                    issues = testing.get("issues", [])

                    if not isinstance(issues, list) or not issues:

                        log(
                            "Tester",
                            "Rejected proposal without actionable issues"
                        )

                        failed_agent = "Tester Agent"
                        break

                    feedback = (
                        "Tester evaluation summary:\n"
                        + str(testing.get("test_result", ""))
                        + "\n\nSpecific issues:\n"
                        + "\n".join(str(issue) for issue in issues)
                    )

                    failed_agent = "Tester Agent"

                    log(
                        "Tester",
                        "Proposal rejected; revision required",
                        issues
                    )

                else:

                    log(
                        "Coordinator",
                        "Unexpected Tester response",
                        testing
                    )

                    failed_agent = "Tester Agent"
                    break

            else:

                log(
                    "Coordinator",
                    "Unexpected Reviewer response",
                    review
                )

                failed_agent = "Reviewer Agent"
                break

            # 6C. CHECK REVISION LIMIT

            if cycle > self.max_revision_attempts:

                log(
                    "Coordinator",
                    "Maximum revision attempts reached"
                )

                break

            if not feedback or not str(feedback).strip():

                log(
                    "Coordinator",
                    "No actionable feedback available"
                )

                break

            # 6D. DEVELOPER REVISION

            metrics.record_revision()
            metrics.record_execution("Developer")

            log(
                "Coordinator",
                "Sending validation feedback to Developer"
            )

            try:

                development = self.developer.execute(
                    development_context,
                    feedback=str(feedback)
                )

            except Exception as error:

                development = {
                    "status": "error",
                    "error": str(error),
                    "solution": None
                }

            if (
                not isinstance(development, dict)
                or development.get("status") != "success"
            ):

                log(
                    "Developer",
                    "Revision failed",
                    development.get("error")
                    if isinstance(development, dict)
                    else "Invalid developer response"
                )

                failed_agent = "Developer Agent"
                break

            revised_solution = development.get("solution")

            if (
                not isinstance(revised_solution, str)
                or not revised_solution.strip()
            ):

                development["status"] = "error"
                development["error"] = (
                    "Developer returned an empty revised solution"
                )

                failed_agent = "Developer Agent"
                break

            solution = revised_solution
            failed_agent = None

            log(
                "Developer",
                "Revised proposal generated successfully"
            )

        # 7. FINAL WORKFLOW RESULT

        result = {
            "task": task,
            "research": research,
            "development": development,
            "review": review,
            "testing": testing,
            "status": final_status,
            "failed_agent": failed_agent
        }

        return finish(result)


if __name__ == "__main__":

    coordinator = MultiAgentCoordinator()

    result = coordinator.run_workflow(
        "Research and develop a reliable student task management application"
    )

    print("\nWorkflow completed.")
