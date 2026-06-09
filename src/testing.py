import json
import time
from metrics import compute_metrics
from agent_runner import run_agent_on_prompt


class Tester:
    def __init__(self, agent, timeout):
        self.agent = agent
        self.timeout = timeout

    async def run(self, dataset_path, delay=0):
        with open(dataset_path) as f:
            data = json.load(f)

        results = []
        tool_index = 0

        for item in data:
            calls, elapsed, tool_index, _ = await run_agent_on_prompt(
                self.agent,
                item["prompt"],
                tool_index
            )

            results.append({
                "id": item["id"],
                "toolcalls": calls,
                "elapsed_time": elapsed
            })

            if delay:
                time.sleep(delay)

        return compute_metrics(results, data, self.timeout)