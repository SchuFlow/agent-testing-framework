# Evaluation Framework for LLM-based Agents Controlling Software-Defined Vehicle Functions

This repository contains the reference implementation used in our paper:

**“Evaluation Framework of LLM-based Agents for API-controlled Software-defined Vehicle Functions”**

The project provides a **pre-integration testing framework** for evaluating **LLM-based agents** before they are allowed to interact with real vehicle functionality through **Vehicle APIs (VAPIs)**.

Instead of directly executing commands on vehicle hardware, the framework performs **mocked tool/API invocations**, measures agent behavior, and computes evaluation metrics such as:

- **Precision**
- **Recall**
- **F1-score**
- **Latency**
- **Timeout rate**
- **Additional (unnecessary) API calls**

This enables safer and more systematic validation of AI agents intended for **software-defined vehicles (SDVs)**.


Source code has been tested solely for our own use cases, which might differ from yours.
---

## Motivation

LLM-based agents can interpret natural language requests and orchestrate multiple vehicle functions dynamically.  
However, they are also **probabilistic systems**, which makes them fundamentally different from conventional deterministic automotive software.

This repository addresses a core question:

> **How can an LLM-based vehicle agent be evaluated before it is allowed to control real vehicle functions?**

The answer implemented here is a **Testing Module (TM)** that sends prompts to an agent, records its tool/API calls, and compares them against predefined expected actions.

---

## What This Repository Contains

This repository currently includes the **evaluation-side implementation**, specifically:

- a **Testing Module** for running structured evaluations,
- metric computation for tool/API orchestration quality,
- support for multiple LLM backends,
- integration with **MCP (Model Context Protocol)**-style tools,
- support for multiple test datasets and test modes.

This code is intended as a **research artifact** and **prototype implementation**, not a production automotive safety component.

---

## High-Level Architecture

The implemented evaluation flow corresponds to the following conceptual setup:

1. A **vehicle-facing agent** is connected through MCP.
2. The agent receives:
   - a **system prompt**,
   - access to callable vehicle-related tools/APIs.
3. The **Testing Module** sends test prompts from a dataset.
4. The agent responds and invokes tools.
5. The framework logs:
   - which tools were called,
   - with which arguments,
   - how long the response took.
6. The observed calls are compared to **ground-truth expected actions**.

This simulates the **pre-integration validation phase** before real vehicle interaction is permitted.

---

## Core Features

### 1) Tool/API orchestration evaluation
The framework checks whether an agent selects the **correct callable functions** for a given user request.

### 2) Mocked pre-integration testing
The framework does **not require real actuation** to evaluate agent behavior.  
Tool calls are recorded and compared to expected actions.

### 3) Accuracy metrics
For each test run, the framework computes:

- **Precision**: how many predicted calls were actually correct
- **Recall**: how many expected calls were found
- **F1-score**: harmonic mean of precision and recall

### 4) Performance metrics
The framework also measures:

- **Average latency**
- **Timeout percentage**
- **Average number of additional tool calls**

### 5) Multi-run robustness evaluation
Each test setup can be repeated **N times** to estimate consistency and variance.

---

## Supported Model Backends

The current implementation supports:

- **Azure OpenAI**
- **AWS Bedrock / Claude**

Backend selection is controlled through environment variables.

---

## Installation

### 1) Clone the repository

```bash
git clone <your-repo-url>
cd <your-repo-folder>
```

### 2) Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3) Install dependencies

```bash
pip install -r requirements.txt
```

> Depending on your MCP server/tool implementation, you may need additional packages.

---

## Environment Configuration

Create a `.env` file in the project root.

### Example `.env` for Azure OpenAI

```env
BACKEND=azure

AZURE_OPENAI_DEPLOYMENT=your-deployment-name
AZURE_OPENAI_API_VERSION=2024-XX-XX
AZURE_OPENAI_API_KEY=your-api-key
```

### Example `.env` for AWS Bedrock / Claude

```env
BACKEND=aws_claude

AWS_MODEL_ID=anthropic.claude-...
AWS_BEARER_TOKEN_BEDROCK=your-token
AWS_ENDPOINT=your-bedrock-endpoint
AWS_REGION_NAME=your-region
```

---

## MCP / Tool Configuration

The script expects a file named:

```text
server-config.json
```

This file is used to initialize the MCP client:

```python
client = MCPClient.from_dict(config)
```

You therefore need to define the MCP-accessible tools/endpoints that represent your **vehicle API abstraction**.

### Important

This repository assumes that:

- the agent can access callable tools through MCP,
- these tools correspond to vehicle-related capabilities,
- tool calls are logged through `agent.tool_call_information`.

Because MCP server implementations can vary, you may need to adapt your tool server configuration.

---

## Required MCPAgent Modification for Experiments

To reproduce the experiments in this repository, it is necessary to slightly modify the `MCPAgent` class so that tool calls are logged and can be evaluated by the Testing Module.

### Step 1: Add this line to the `__init__` method

```python
self.tool_call_information = []
```

### Step 2: Log each tool call

Search for the following line in the `MCPAgent` implementation:

```python
self.tools_used_names.append(tool_name)
```

Add the following line **directly below it**:

```python
self.tool_call_information.append([tool_call_id, tool_name, tool_input])
```

### Why this is needed

The evaluation framework depends on collecting the agent’s executed tool calls in the format:

```python
[tool_call_id, tool_name, tool_input]
```

These logged tool calls are later transformed into:

```python
{"tool_name": ..., "args": ...}
```

and compared against the expected API calls in the ground-truth test sets.

Without this modification, the Testing Module cannot evaluate tool-selection correctness.

---

## Test Data Format

Each test dataset is a JSON file containing entries like:

```json
[
  {
    "id": "01",
    "category": "comfort",
    "prompt": "Set the driver’s side temperature to 22 degrees Celsius.",
    "expected_tool_calls": [
      {
        "tool_name": "climate_control.set_temperature",
        "args": {
          "zone": "driver",
          "value": 22,
          "unit": "celsius"
        }
      }
    ]
  }
]
```

### Required fields

Each test item should include:

- `id` — unique identifier
- `category` — scenario label
- `prompt` — user instruction
- `expected_tool_calls` — expected API/tool calls

---

## Running the Evaluation

Run the script with:

```bash
python main.py
```

### What happens during execution

The script will:

1. load environment variables,
2. initialize the selected LLM backend,
3. load the MCP tool/server configuration,
4. instantiate the agent,
5. execute all configured test sets,
6. compute metrics,
7. append results to `results.txt`.

---

## Configurable Evaluation Parameters

The following parameters are currently defined directly in the script:

```python
N = 3
TIMEOUT_LIMIT = 20.0
```

### Meaning

- `N`: number of repeated runs per test setup
- `TIMEOUT_LIMIT`: maximum allowed latency (in seconds) before a sample is counted as a timeout

### Test modes

The code currently defines two test modes:

```python
test_modes = [
    {"id": "id-00", "delay": 0},
    {"id": "id-01", "delay": 15}
]
```

This allows testing under different pacing conditions.

---

## Implemented Test Scenarios

The current code includes the following scenario groups:

- **comfort**
- **complex**
- **gva**
- **health**
- **short-test**
- **gva-short-test**

These represent different classes of intended agent behavior, including:

- direct comfort control,
- general voice assistant tasks,
- more ambiguous or complex user instructions.

---

## Example Output

Results are appended to:

```text
results.txt
```

A typical result block looks like:

```text
model: gpt-4.1, test_mode: 0, test_setup_dataset: experiments/test-data/comfort-test.json, N: 3
{
  "macro_precision": 1.0,
  "macro_recall": 1.0,
  "macro_f1_score": 1.0,
  "variance_precision": 0.0,
  "variance_recall": 0.0,
  "variance_f1_score": 0.0,
  "macro_avg_more_tool_calls": 1.3,
  "variance_avg_more_tool_calls": 0.0,
  "macro_avg_latency": 2.84,
  "macro_timeout_percentage": 0.11
}
```

---

## Important Assumptions

This code assumes that the agent object exposes:

```python
agent.tool_call_information
```

and that this structure can be parsed into:

```python
{"tool_name": ..., "args": ...}
```

If your MCP agent implementation differs, you may need to adapt:

- tool-call extraction,
- tool-call formatting,
- logging behavior.

---

## Intended Use

This repository is intended for:

- **researchers** working on LLM-based automotive agents,
- **engineers** evaluating tool-using LLMs,
- **benchmarking** different model backends,
- **reproducibility** of the experiments described in the paper.

It is **not intended** as a drop-in production control stack for vehicles.

---

## Reproducibility Notes

To improve reproducibility, we recommend documenting the following when publishing results:

- exact model name / deployment ID,
- temperature setting,
- timeout limit,
- number of repetitions (`N`),
- MCP server/tool configuration,
- exact test dataset version.

The current implementation uses:

```python
temperature=0.8
N = 3
TIMEOUT_LIMIT = 20.0
```

---

## Citation

If you use this repository in academic work, please cite our paper:

```bibtex
@inproceedings{x,
  title={Evaluation Framework of LLM-based Agents for API-controlled Software-defined Vehicle Functions},
  author={Vatic, Amel and Mueller, Julian and Aiello, Marco},
  note={to be published},
  year={2026}
}
```

---

## Code Availability

The code in this repository is released to support **scientific transparency and reproducibility**.

Some components may be simplified or abstracted relative to the full demonstrator environment used in the vehicle setup.

If certain proprietary or vehicle-specific modules are omitted, they should be considered **implementation-specific infrastructure**, not core to the evaluation logic presented here.

---

## License

```text
This project is licensed under the MIT License - see the LICENSE file for details.
```
