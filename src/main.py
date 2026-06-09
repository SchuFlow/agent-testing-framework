import asyncio
from pathlib import Path
import json

from mcp_use import MCPAgent, MCPClient

from config import TEST_SETUPS, TEST_MODES, N_RUNS, TIMEOUT_LIMIT
from models import create_llm
from testing import Tester
from utils import save_json_results


def system_prompt():
    return "Your name is 'The final M-Boss'..."


async def main():
    llm = create_llm()

    config_path = Path("server-config.json")
    config = json.loads(config_path.read_text())

    client = MCPClient.from_dict(config)

    agent = MCPAgent(
        llm=llm,
        client=client,
        system_prompt=system_prompt(),
        max_steps=300,
        use_server_manager=False
    )

    tester = Tester(agent, TIMEOUT_LIMIT)

    for setup in TEST_SETUPS:
        for mode in TEST_MODES:
            print(f"\nRunning {setup['name']} | {mode['id']}")

            all_metrics = []

            for _ in range(N_RUNS):
                metrics = await tester.run(setup["file"], mode["delay"])
                all_metrics.append(metrics)

            avg = {
                k: sum(d[k] for d in all_metrics) / len(all_metrics)
                for k in all_metrics[0]
            }

            result_entry = {
                "model": str(llm),
                "test_setup": setup["name"],
                "test_mode": mode["id"],
                "runs": all_metrics,
                "average": avg,
            }

            save_json_results("results.json", result_entry)

            print("Saved results:", result_entry)


if __name__ == "__main__":
    asyncio.run(main())
