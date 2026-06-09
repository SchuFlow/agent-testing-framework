import time


async def run_agent_on_prompt(agent, prompt, tool_index):
    start = time.time()
    result = await agent.run(prompt, max_steps=300)
    elapsed = time.time() - start

    tool_calls = []
    if len(agent.tool_call_information) > tool_index:
        tool_calls = agent.tool_call_information[tool_index:]
        tool_index = len(agent.tool_call_information)

    formatted = [
        {"tool_name": c[1], "args": c[2]} for c in tool_calls
    ]

    return formatted, elapsed, tool_index, result
