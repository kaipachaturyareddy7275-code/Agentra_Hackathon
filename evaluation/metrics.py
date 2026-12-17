
import time


class WorkflowMetrics:

    def __init__(self):

        self.start_time = time.perf_counter()

        self.agent_executions = {
            "Researcher": 0,
            "Developer": 0,
            "Reviewer": 0,
            "Tester": 0
        }

        self.retries = 0
        self.revisions = 0

    def record_execution(self, agent):

        self.agent_executions[agent] += 1

    def record_retry(self):

        self.retries += 1

    def record_revision(self):

        self.revisions += 1

    def generate_report(self, status):

        execution_time = (
            time.perf_counter() - self.start_time
        )

        return {
            "execution_time_seconds": round(execution_time, 4),
            "agent_executions": self.agent_executions,
            "total_agent_executions": sum(
                self.agent_executions.values()
            ),
            "retries": self.retries,
            "revisions": self.revisions,
            "final_status": status
        }
