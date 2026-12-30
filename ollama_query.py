#!/usr/bin/env python3
"""
Send a prompt to a local Ollama model chosen by task type.

Concept by Chris Binnie - chrisbinnie.com

Copyright (C) 2026 Chris Binnie
Licensed under the GNU General Public License v3.0 (see LICENSE).
This program comes with ABSOLUTELY NO WARRANTY. This is free software,
and you are welcome to redistribute it under the terms of the GPLv3.
Additional attribution term under GPLv3 section 7(b): see README.md.
"""
import json, sys, urllib.request

HOST = "http://172.17.0.1:11434"

MODELS = {
    "general":   "gemma4:e4b",
    "code":      "qwen2.5-coder:7b",
    "fast":      "gemma4:e2b",
    "reasoning": "deepseek-r1:7b",
}

# System prompt overrides — suppress verbosity for models that over-explain
SYSTEM = {
    "gemma4:e4b": "You are an expert assistant. Be concise: no preamble, no example usage unless asked, no lengthy explanations. One sentence max before any code block.",
}

if len(sys.argv) < 2 or sys.argv[1] == "--list":
    for task, model in MODELS.items():
        print(f"  {task:<10} {model}")
    sys.exit(0)

task, *words = sys.argv[1:]
if task not in MODELS or not words:
    print(f"Usage: python3 ollama_query.py [{'|'.join(MODELS)}] <prompt>")
    sys.exit(1)

model = MODELS[task]
prompt = " ".join(words)

payload = {"model": model, "prompt": prompt, "stream": True}
if model in SYSTEM:
    payload["system"] = SYSTEM[model]

req = urllib.request.Request(
    f"{HOST}/api/generate",
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json"},
)

with urllib.request.urlopen(req, timeout=120) as resp:
    for raw in resp:
        d = json.loads(raw)
        print(d.get("response", ""), end="", flush=True)
        if d.get("done"):
            print()
            total  = d.get("total_duration", 0) / 1e9
            load   = d.get("load_duration", 0) / 1e9
            p_cnt  = d.get("prompt_eval_count", 0)
            p_dur  = d.get("prompt_eval_duration", 1) / 1e9
            e_cnt  = d.get("eval_count", 0)
            e_dur  = d.get("eval_duration", 1) / 1e9
            print(f"total duration:       {total:.9f}s")
            print(f"load duration:        {load:.9f}s")
            print(f"prompt eval count:    {p_cnt} token(s)")
            print(f"prompt eval duration: {d.get('prompt_eval_duration',0)/1e6:.3f}ms")
            print(f"prompt eval rate:     {p_cnt/p_dur:.2f} tokens/s")
            print(f"eval count:           {e_cnt} token(s)")
            print(f"eval duration:        {e_dur:.11f}s")
            print(f"eval rate:            {e_cnt/e_dur:.2f} tokens/s")
