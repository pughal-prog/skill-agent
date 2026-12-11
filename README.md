# Skill agent

Setup (Windows, PowerShell, Python 3.10+):

    pip install -r requirements.txt
    $env:OPENAI_API_KEY = "your key"
    $env:AGENT_MODEL = "a model name from your account"
    python agent.py

Try: grade sum.py. The question was: print the sum of 1 to n.

Add a skill: create skills/<name>/SKILL.md with the same header as code-grader, then restart.

Commands ask for your approval before running. They are not sandboxed, so read them first.
