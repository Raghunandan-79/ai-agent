import subprocess
import shlex

from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langchain.agents import create_agent


llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0
)


ALLOWED_PREFIXES = [
    "kubectl",
    "docker",
    "git",
    "terraform",
    "helm",
    "minikube",
    "systemctl",
    "ls",
    "pwd",
    "cat",
    "grep",
    "find",
    "df",
    "du",
    "ps",
    "netstat",
    "ss"
]


DANGEROUS_WORDS = [
    "rm",
    "shutdown",
    "reboot",
    "mkfs",
    "kill -9",
    "dd",
    "terraform destroy"
]


@tool
def terminal(command: str):
    """Execute safe DevOps terminal commands."""

    command = command.strip()

    lower_command = command.lower()

    for word in DANGEROUS_WORDS:
        if word in lower_command:
            return f"Blocked dangerous command: {word}"

    allowed = any(
        command.startswith(prefix)
        for prefix in ALLOWED_PREFIXES
    )

    if not allowed:
        return "Command not allowed."

    try:
        result = subprocess.run(
            shlex.split(command),
            capture_output=True,
            text=True,
            timeout=30
        )

        output = ""

        if result.stdout:
            output += result.stdout

        if result.stderr:
            output += "\nERROR:\n" + result.stderr

        return output or "Command executed."

    except Exception as e:
        return str(e)


agent = create_agent(
    model=llm,
    tools=[terminal],
    system_prompt="""
    You are a DevOps AI Agent.

    You have terminal access.

    Always use terminal tool for checking
    Kubernetes, Docker, Terraform, Linux, Git.

    Never guess system state.

    Before destructive operations,
    ask for confirmation.
    """
)


while True:
    q = input("Ask Agent: ")

    response = agent.invoke({
        "messages": [("user", q)]
    })

    print("\nAssistant:")
    print(response["messages"][-1].content)