
from agents.researcher import ResearcherAgent

researcher = ResearcherAgent()

print("\n--- NORMAL EXECUTION ---")

result1 = researcher.execute(
    "Research multi-agent AI coordination"
)

print(result1)

print("\n--- FAILURE SIMULATION ---")

result2 = researcher.execute(
    "Research multi-agent AI coordination",
    simulate_failure=True
)

print(result2)
