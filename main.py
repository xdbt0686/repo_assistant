import sys
import io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessageChunk

from agent import build_agent

load_dotenv()


def main():
    if len(sys.argv) < 2:
        print("Usage:  python main.py <repo_path>")
        print("Example: python main.py D:/LLM\\ study/fundpilot")
        sys.exit(1)

    repo_path = sys.argv[1]
    if not Path(repo_path).exists():
        print(f"Error: '{repo_path}' does not exist.")
        sys.exit(1)

    agent = build_agent()

    print(f"\nRepo Assistant  |  {repo_path}")
    print("Type your question, or 'exit' to quit.\n")

    while True:
        try:
            query = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not query:
            continue
        if query.lower() in ("exit", "quit"):
            break

        print("\nAssistant:", flush=True)

        for chunk, _ in agent.stream(
            {"messages": [HumanMessage(content=query)], "repo_path": repo_path},
            stream_mode="messages",
        ):
            if isinstance(chunk, AIMessageChunk):
                # content 可能是 str 或 list（tool call chunk）
                content = chunk.content
                if isinstance(content, str) and content:
                    print(content, end="", flush=True)
                elif isinstance(content, list):
                    for block in content:
                        if isinstance(block, dict) and block.get("type") == "text":
                            print(block["text"], end="", flush=True)

        print("\n")


if __name__ == "__main__":
    main()
