"""Send a design brief (text + pictures) to a model on OpenRouter and save the files it writes.

Usage: python -m website.astra brief.md out_dir [--image a.jpg ...] [--file page.html ...] [--effort high]
The model answers with blocks:  <<<FILE: name>>> ... <<<END>>>   Only those files are written, only inside out_dir.
The key is read from .env (OPENROUTER_API_KEY) and is never printed.
"""
import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import urllib.error
import urllib.request

MODEL = "openai/gpt-6.3-astra"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def key():
    with open(os.path.join(ROOT, ".env"), encoding="utf8") as f:
        for line in f:
            if line.startswith("OPENROUTER_API_KEY="):
                return line.split("=", 1)[1].strip().strip("\"'")
    sys.exit("OPENROUTER_API_KEY is not in .env")


def ask(text, images, effort):
    parts = [{"type": "text", "text": text}]
    for p in images:
        with open(p, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        parts.append({"type": "text", "text": f"Picture: {os.path.basename(p)}"})
        parts.append({"type": "image_url", "image_url": {"url": f"data:{mimetypes.guess_type(p)[0]};base64,{data}"}})
    body = {"model": MODEL, "messages": [{"role": "user", "content": parts}], "max_tokens": 90000, "stream": True,
            "reasoning": {"effort": effort}, "usage": {"include": True}}
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + key(), "Content-Type": "application/json"})
    out, usage, why = [], {}, None
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            for raw in r:
                line = raw.decode("utf8", "replace").strip()
                if not line.startswith("data: ") or line == "data: [DONE]":
                    continue
                d = json.loads(line[6:])
                if d.get("error"):
                    sys.exit(f"API error: {d['error'].get('message')}")
                usage = d.get("usage") or usage
                for ch in d.get("choices", []):
                    out.append((ch.get("delta") or {}).get("content") or "")
                    why = ch.get("finish_reason") or why
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode('utf8', 'replace')[:600]}")
    return "".join(out), usage, why


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("brief")
    ap.add_argument("out")
    ap.add_argument("--image", nargs="*", default=[])
    ap.add_argument("--file", nargs="*", default=[])
    ap.add_argument("--effort", default="high")
    a = ap.parse_args()
    text = open(a.brief, encoding="utf8").read()
    for p in a.file:
        text += f"\n\n=== current {os.path.basename(p)} ===\n" + open(p, encoding="utf8").read()
    answer, usage, why = ask(text, a.image, a.effort)
    os.makedirs(a.out, exist_ok=True)
    with open(a.brief + ".answer.txt", "w", encoding="utf8") as f:
        f.write(answer)
    files = re.findall(r"<<<FILE: *([\w.-]+) *>>>\r?\n(.*?)\r?\n<<<END>>>", answer, re.S)
    for name, content in files:
        with open(os.path.join(a.out, os.path.basename(name)), "w", encoding="utf8") as f:
            f.write(content)
        print("wrote", name, len(content))
    print("finish:", why, "| tokens in/out:", usage.get("prompt_tokens"), usage.get("completion_tokens"), "| cost $", usage.get("cost"))
    print("notes:", re.sub(r"<<<FILE:.*?<<<END>>>", "", answer, flags=re.S).strip()[:3000])
