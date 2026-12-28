"""Print a pilot Compozy TOML fragment with pinned ACP commands and reference-only routing."""

import argparse
import json
import os
from pathlib import Path
import re
import sys


def section(provider, executable, route, model, keys):
    path = opts.bin.absolute() / executable
    if not os.access(path, os.X_OK) or not re.fullmatch(r"[/a-zA-Z0-9_.-]+", str(path)):
        sys.exit(f"Choose an installed {executable} in a trusted absolute path without spaces")
    if route != "direct" and not model:
        sys.exit(f"Supply the approved model or deployment ID via --{provider}-model")
    lines = [f"[providers.{provider}]", "command = " + json.dumps(str(path)),
             'auth_mode = "native_cli"', 'env_policy = "isolated"']
    if keys:
        lines.append(f"[providers.{provider}.session_env]")
        for name in keys:
            binding = "vault:providers/codex/azure" if name == "AZURE_OPENAI_API_KEY" else "env:LAB_" + name
            lines.append(f"{name} = " + json.dumps(binding))
    if model:
        lines.extend([f"[providers.{provider}.models]", "default = " + json.dumps(model),
                      f"[[providers.{provider}.models.curated]]", "id = " + json.dumps(model),
                      "display_name = " + json.dumps(model)])
    return "\n".join(lines)


if __name__ == "__main__":
    claude = {
        "direct": [],
        "bedrock": ["CLAUDE_CONFIG_DIR", "CLAUDE_CODE_USE_BEDROCK", "AWS_PROFILE", "AWS_REGION"],
        "vertex": ["CLAUDE_CONFIG_DIR", "CLAUDE_CODE_USE_VERTEX", "ANTHROPIC_VERTEX_PROJECT_ID",
                   "CLOUD_ML_REGION", "GOOGLE_APPLICATION_CREDENTIALS"],
    }
    codex = {
        "direct": [],
        "azure": ["CODEX_HOME", "MODEL_PROVIDER", "AZURE_OPENAI_API_KEY"],
        "ollama": ["CODEX_HOME", "MODEL_PROVIDER"],
        "bedrock": ["CODEX_HOME", "MODEL_PROVIDER", "AWS_PROFILE", "AWS_REGION"],
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin", type=Path, required=True)
    parser.add_argument("--claude", choices=claude, default="direct")
    parser.add_argument("--codex", choices=codex, default="direct")
    parser.add_argument("--claude-model")
    parser.add_argument("--codex-model")
    opts = parser.parse_args()
    print(section("claude", "claude-agent-acp", opts.claude, opts.claude_model, claude[opts.claude]),
          section("codex", "codex-acp", opts.codex, opts.codex_model, codex[opts.codex]), sep="\n\n")
