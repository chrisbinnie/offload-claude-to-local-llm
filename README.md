# Local LLM Delegation

Ollama is running and reachable at `http://172.17.0.1:11434` (Docker bridge).

## Goal
Minimise Claude token usage by delegating appropriate tasks to local LLMs via Ollama and llama.cpp with a few tweaks.   

Written May 2026, published December 2026.

## Preferred Models by Task
| Task | Model | Reason |
|------|-------|--------|
| General knowledge / research | `gemma4:e4b` | ~33s with concise system prompt override (was 54s verbose) |
| Python / security scripting | `qwen2.5-coder:7b` | Benchmarked: cleaner code, proper library usage, faster than gemma4:e4b on coding tasks |
| Quick / fast utility queries | `gemma4:e2b` | 34 tok/s; faster and more accurate than llama3.2:3b for utility tasks |
| Step-by-step reasoning / math | `deepseek-r1:7b` | Strong reasoning/chain-of-thought; ~4.7GB, fits in 8GB VRAM; replaces phi4-mini-reasoning |

Speeds involving `gemma4` were measured on customised versions of those models, so the stock versions may differ.

## All Available Models
- `qwen2.5-coder:7b` — coding, tool use, code review
- `phi4:latest` — strong general purpose, good knowledge
- `phi4-mini:latest` — lighter general tasks
- `deepseek-r1:7b` — step-by-step reasoning/chain-of-thought; ~4.7GB, fits in 8GB VRAM
- `gemma3:12b` — strong general purpose
- `gemma3:4b` — lightweight general tasks
- `gemma4:e4b` / `gemma4:e2b` — general knowledge (e4b) and quick utility tasks (e2b)
- `llama3.1:8b-instruct-q5_K_M` / `llama3.1:8b-instruct-q4_K_M` — instruction following
- `llama3.2:3b` / `llama3.2:1b` — very fast, simple tasks only
- `mistral:7b-instruct-q5_K_M` / `mistral:7b-instruct-q4_K_M` / `mistral:7b-instruct` — instruction tasks
- `mistral-nemo:latest` — instruction following
- `mistral-small:22b` — avoid: runs mostly in CPU RAM on 8GB GPU, slow
- `gemma2:9b` — general purpose
- `falcon3:7b` — general purpose

## When to Delegate
Delegate to a local model using `curl http://172.17.0.1:11434/api/generate` when the task is:
- Summarisation or reformatting of text
- Boilerplate code generation
- Simple Q&A or lookups
- Drafting content for review
- Any task where a wrong answer is easily caught and corrected

Keep in Claude when the task requires:
- Complex multi-step reasoning across the full codebase
- Final decisions on architecture or security
- Tasks where errors are costly or hard to detect

## Quick Start
```bash
python3 ollama_query.py --list
python3 ollama_query.py code "Write a port scanner in Python"
```
Change `HOST` in the script if your Ollama isn't at `172.17.0.1:11434`.

## How to Call
```bash
curl -s http://172.17.0.1:11434/api/generate -d '{
  "model": "gemma4:e4b",
  "prompt": "YOUR PROMPT",
  "system": "You are an expert assistant. Be concise: no preamble, no example usage unless asked, no lengthy explanations. One sentence max before any code block.",
  "stream": true
}' | python3 -c "
import sys, json
for line in sys.stdin:
    d = json.loads(line)
    print(d.get('response', ''), end='', flush=True)
    if d.get('done'):
        print()
        print(f'total duration:       {d.get(\"total_duration\",0)/1e9:.9f}s')
        print(f'load duration:        {d.get(\"load_duration\",0)/1e9:.9f}s')
        print(f'prompt eval count:    {d.get(\"prompt_eval_count\",0)} token(s)')
        print(f'prompt eval duration: {d.get(\"prompt_eval_duration\",0)/1e6:.3f}ms')
        prate = d.get('prompt_eval_count',0) / (d.get('prompt_eval_duration',1) / 1e9)
        print(f'prompt eval rate:     {prate:.2f} tokens/s')
        print(f'eval count:           {d.get(\"eval_count\",0)} token(s)')
        print(f'eval duration:        {d.get(\"eval_duration\",0)/1e9:.11f}s')
        tps = d.get('eval_count', 0) / (d.get('eval_duration', 1) / 1e9)
        print(f'eval rate:            {tps:.2f} tokens/s')
"
```

**Never run two Ollama calls in parallel** — only 8GB VRAM, one model loaded at a time. When benchmarking multiple models, run each sequentially. When running multiple prompts against the same model, batch them together before switching models.

Pick the smallest model capable of the task to minimise latency.

## Output Labelling
Always append tok/s at the end of every response, for both local and Claude (Anthropic) models.

**Local models** — compute from Ollama response fields (`eval_count / (eval_duration / 1e9)`) and include in the label:

`[gemma4:e4b | 20.3 tok/s]` The answer is...

**Claude models** — estimate tok/s from output token count divided by wall-clock generation time and append as a suffix on the final line of the response:

`[claude-sonnet-4-6 | 68.1 tok/s]`

If tok/s cannot be measured (e.g. streamed output with no timing metadata available), omit the metric rather than guessing.

## Attribution

Provided "as is", without warranty. Check local LLM output before relying on it.

Copyright (C) 2026 Chris Binnie. Licensed under the GNU GPL v3 (see `LICENSE`).

Additional term under section 7(b): copies and modified versions must preserve this author attribution:
"Concept by Chris Binnie - chrisbinnie.com"
