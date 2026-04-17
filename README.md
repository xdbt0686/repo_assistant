# Repo Assistant

A lightweight agent for understanding code repositories through natural language queries.

Built with **LangGraph** + **Anthropic Claude**, it lets you point at any codebase and ask questions in plain English or Chinese — the agent autonomously selects tools, gathers context, and returns structured answers.

## Features

- **File tree overview** — instantly understand a repository's structure
- **Code search** — locate functions, classes, or keywords across files
- **File reading** — read and analyse specific modules
- **Fix plans** — describe a bug, get a structured diagnosis and fix proposal
- **Auto repo discovery** — scans your machine for projects on launch
- **Streaming output** — responses print token by token, no waiting

## Architecture

```
User query
    ↓
LangGraph agent node  (Claude claude-sonnet-4-6)
    ↓
Tool selection
    ├── get_file_tree
    ├── list_files
    ├── read_file
    └── search_code
    ↓
Context assembly → answer
```

The agent runs in a loop: `agent → tools → agent → ... → final answer`. Each iteration is driven by Claude's tool-calling decisions until no further tools are needed.

## Setup

**1. Clone and install dependencies**

```bash
git clone https://github.com/xdbt0686/repo_assistant.git
cd repo_assistant
pip install -r requirements.txt
```

**2. Add your Anthropic API key**

```bash
cp .env.example .env
# edit .env and paste your key
```

```
ANTHROPIC_API_KEY=sk-ant-...
```

Get a key at https://console.anthropic.com/settings/keys

**3. Run**

```bash
python launcher.py
```

Or point directly at a repo:

```bash
python main.py /path/to/your/repo
```

## Example

```
Repo Assistant  |  D:\projects\fundpilot
Type your question, or 'exit' to quit.

You: What does this repo do?

Assistant:
FundPilot is a local AI-powered investment assistant for monitoring ETFs,
stocks, and crypto. It uses a three-layer Agent architecture (Planner ->
Executor -> Critic) backed by a local Ollama LLM.

You: Where is the intent classifier defined?

Assistant:
The intent classifier is defined in core/intent_classifier.py.
It is a PyTorch character-level n-gram MLP trained on 390 samples.
Model weights are saved at data/intent_classifier.pth.
```

## Stack

- [LangGraph](https://github.com/langchain-ai/langgraph) - agent graph framework
- [Anthropic Claude](https://docs.anthropic.com) - LLM with native tool calling
- [python-dotenv](https://github.com/theskumar/python-dotenv) - env management
