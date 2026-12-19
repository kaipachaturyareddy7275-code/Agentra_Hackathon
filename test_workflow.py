
from unittest.mock import patch, Mock

from coordination.orchestrator import MultiAgentCoordinator


TASK = (
    "Build a task management REST API using Python, FastAPI, "
    "SQLite, SQLAlchemy, and Pydantic."
)


class WorkflowIntegrationTest:

    def create_coordinator(self):
        coordinator = MultiAgentCoordinator()

        coordinator.researcher.execute = Mock(return_value={
            "agent": "Researcher Agent",
            "status": "success",
            "task": TASK,
            "findings": "Research findings for the task management API."
        })

        coordinator.developer.execute = Mock(side_effect=[
            {
                "agent": "Developer Agent",
                "status": "success",
                "solution": "Initial proposal"
            },
            *[
                {
                    "agent": "Developer Agent",
                    "status": "success",
                    "solution": f"Revised proposal {i}"
                }
                for i in range(1, 5)
            ]
        ])

        return coordinator

    def passing_tester_result(self, coordinator):
        return {
            "agent": "Tester Agent",
            "status": "success",
            "passed": True,
            "test_result": "All checks passed.",
            "checks": {
                check: True
                for check in coordinator.tester.required_checks
            },
            "issues": []
        }

    def test_reviewer_rejection_then_approval(self):

        coordinator = self.create_coordinator()

        coordinator.reviewer.execute = Mock(side_effect=[
            {
                "agent": "Reviewer Agent",
                "status": "revision_required",
                "approved": False,
                "feedback": "Fix the architecture."
            },
            {
                "agent": "Reviewer Agent",
                "status": "success",
                "approved": True,
                "feedback": "Proposal approved."
            }
        ])

        coordinator.tester.execute = Mock(
            return_value=self.passing_tester_result(coordinator)
        )

        with patch(
            "coordination.orchestrator.save_workflow",
            return_value=101
        ):
            result = coordinator.run_workflow(TASK)

        assert result["status"] == "completed"
        assert result["failed_agent"] is None
        assert coordinator.developer.execute.call_count == 2
        assert coordinator.reviewer.execute.call_count == 2
        assert coordinator.tester.execute.call_count == 1

        revision_context = coordinator.developer.execute.call_args_list[1]

        assert revision_context.kwargs["feedback"] is not None

        findings = revision_context.args[0]["findings"]

        for technology in [
            "Python", "FastAPI", "SQLite",
            "SQLAlchemy", "Pydantic"
        ]:
            assert technology in findings

        print("PASS: Reviewer rejection and revision flow")

    def test_tester_rejection_then_approval(self):

        coordinator = self.create_coordinator()

        coordinator.reviewer.execute = Mock(return_value={
            "agent": "Reviewer Agent",
            "status": "success",
            "approved": True,
            "feedback": "Approved."
        })

        rejected_result = {
            "agent": "Tester Agent",
            "status": "revision_required",
            "passed": False,
            "test_result": "One check failed.",
            "checks": {
                check: check != "security"
                for check in coordinator.tester.required_checks
            },
            "issues": ["security: Improve security controls."]
        }

        coordinator.tester.execute = Mock(side_effect=[
            rejected_result,
            self.passing_tester_result(coordinator)
        ])

        with patch(
            "coordination.orchestrator.save_workflow",
            return_value=102
        ):
            result = coordinator.run_workflow(TASK)

        assert result["status"] == "completed"
        assert result["failed_agent"] is None
        assert coordinator.developer.execute.call_count == 2
        assert coordinator.reviewer.execute.call_count == 2
        assert coordinator.tester.execute.call_count == 2

        revision_feedback = (
            coordinator.developer.execute.call_args_list[1]
            .kwargs["feedback"]
        )

        assert "security" in revision_feedback

        print("PASS: Tester rejection and revision flow")

    def test_maximum_revision_limit(self):

        coordinator = self.create_coordinator()

        coordinator.reviewer.execute = Mock(return_value={
            "agent": "Reviewer Agent",
            "status": "revision_required",
            "approved": False,
            "feedback": "Architecture still needs improvement."
        })

        coordinator.tester.execute = Mock()

        with patch(
            "coordination.orchestrator.save_workflow",
            return_value=103
        ):
            result = coordinator.run_workflow(TASK)

        assert result["status"] == "failed"
        assert result["failed_agent"] == "Reviewer Agent"
        assert coordinator.developer.execute.call_count == 4
        assert coordinator.reviewer.execute.call_count == 4
        assert coordinator.tester.execute.call_count == 0

        print("PASS: Maximum revision limit enforced")

    def test_research_failure(self):

        coordinator = self.create_coordinator()
        coordinator.reviewer.execute = Mock()
        coordinator.tester.execute = Mock()

        coordinator.researcher.execute = Mock(return_value={
            "agent": "Researcher Agent",
            "status": "failed",
            "findings": None,
            "error": "Research service unavailable"
        })

        with patch(
            "coordination.orchestrator.save_workflow",
            return_value=104
        ):
            result = coordinator.run_workflow(TASK)

        assert result["status"] == "failed"
        assert result["failed_agent"] == "Researcher Agent"
        assert coordinator.researcher.execute.call_count == 3
        assert coordinator.developer.execute.call_count == 0
        assert coordinator.reviewer.execute.call_count == 0
        assert coordinator.tester.execute.call_count == 0

        print("PASS: Research failure stops workflow correctly")


if __name__ == "__main__":

    tests = WorkflowIntegrationTest()

    tests.test_reviewer_rejection_then_approval()
    tests.test_tester_rejection_then_approval()
    tests.test_maximum_revision_limit()
    tests.test_research_failure()

    print("\nALL 4 INTEGRATION TESTS PASSED")
