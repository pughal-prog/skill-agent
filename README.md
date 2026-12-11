# Skill agent

A local agent that runs on this laptop's GPU through Ollama. No API key and no cloud calls.

Setup (Windows, PowerShell, Python 3.10+):

1. Install Ollama from https://ollama.com/download
2. In the Ollama app settings, set the context length to 16k.
3. Run:

        ollama pull qwen3.5:4b
        pip install -r requirements.txt
        python agent.py

Try: grade sum.py. The question was: print the sum of 1 to n.

While it runs, `ollama ps` should show the model on the GPU.

Use another model: `$env:AGENT_MODEL = "name"` before starting. It must support tool calling.

Add a skill: create skills/<name>/SKILL.md with the same header as code-grader, then restart.

Commands ask for your approval before running. They are not sandboxed, so read them first.
