"""A small agent that gains abilities from the folders in skills/. Add skills, not code."""
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILLS, WORK = ROOT / "skills", ROOT / "workspace"
URL = "http://localhost:11434/v1"  # Ollama on this laptop
MODEL = os.environ.get("AGENT_MODEL", "qwen3.5:4b")


def find_skills():
    """name -> (description, full text), read from each skills/<name>/SKILL.md."""
    found = {}
    for f in sorted(SKILLS.glob("*/SKILL.md")):
        text = f.read_text(encoding="utf-8")
        parts = text.split("---", 2)
        if len(parts) < 3:
            print(f"skipped {f}: no header")
            continue
        meta = dict(line.split(":", 1) for line in parts[1].strip().splitlines() if ":" in line)
        found[f.parent.name] = (meta.get("description", "").strip(), text)
    return found


def safe(path):
    p = (WORK / path).resolve()
    if not p.is_relative_to(WORK):
        raise ValueError("path is outside the workspace")
    return p


def load_skill(name):
    return find_skills()[name][1]


def read_file(path):
    return safe(path).read_text(encoding="utf-8")


def write_file(path, content):
    p = safe(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return "saved"


def run_command(command, stdin=""):
    shown = f"{command}\n(input: {stdin!r})" if stdin else command
    if input(f"\nRun this command? {shown}\n[y/N] ").lower() != "y":
        return "the user refused"
    r = subprocess.run(command, shell=True, cwd=WORK, capture_output=True, text=True, timeout=60,
                       input=stdin)
    out = f"exit {r.returncode}\n{r.stdout}{r.stderr}"[-4000:]
    print(out)
    return out


TOOLS = {f.__name__: f for f in (load_skill, read_file, write_file, run_command)}


def schema(name, description, *args):
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": {a: {"type": "string"} for a in args},
                       "required": list(args)}}}


SCHEMAS = [
    schema("load_skill", "Get the full instructions of a skill", "name"),
    schema("read_file", "Read a file in the workspace", "path"),
    schema("write_file", "Write a file in the workspace", "path", "content"),
    schema("run_command", "Run a shell command in the workspace", "command"),
]
SCHEMAS[-1]["function"]["parameters"]["properties"]["stdin"] = {
    "type": "string", "description": "Text to give the program as keyboard input. Use this, not echo."}


def system_prompt():
    listing = "\n".join(f"- {n}: {d}" for n, (d, _) in find_skills().items())
    return (f"You are a helpful agent on {platform.system()}. When a task matches a skill, load it first and follow it.\n"
            f"Skills:\n{listing}")


def run(client, model, messages, max_steps=15):
    for _ in range(max_steps):
        reply = client.chat.completions.create(model=model, messages=messages, tools=SCHEMAS,
                                               reasoning_effort="none")  # no thinking: faster
        msg = reply.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))
        if not msg.tool_calls:
            return msg.content
        for call in msg.tool_calls:
            try:
                args = json.loads(call.function.arguments)
                print(f"  > {call.function.name} {args.get('name') or args.get('path') or ''}")
                result = TOOLS[call.function.name](**args)
            except Exception as e:
                result = f"error: {e}"
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
    return "Stopped: too many steps."


def main():
    from openai import OpenAI  # only the client library: requests go to Ollama, not OpenAI
    WORK.mkdir(exist_ok=True)
    client = OpenAI(base_url=URL, api_key="ollama")  # a placeholder, Ollama ignores it
    messages = [{"role": "system", "content": system_prompt()}]
    print("Model:", MODEL, "| Skills:", ", ".join(find_skills()) or "none")
    first = " ".join(sys.argv[1:])  # optional first task from the command line
    while True:
        task = first or input("\nyou> ").strip()
        if first:
            print("\nyou>", first)
            first = ""
        if task in ("exit", "quit"):
            break
        messages.append({"role": "user", "content": task})
        print(run(client, MODEL, messages))


if __name__ == "__main__":
    main()
