#!/usr/bin/env python3
"""Consistency check: the server URL is the same in server.json, .mcp.json, examples and README;
plugin and marketplace versions match; the skill exists and has front matter."""
import json, pathlib, sys, tomllib
root = pathlib.Path(__file__).resolve().parent.parent
err = []
server = json.loads((root / "server.json").read_text())
url = server["remotes"][0]["url"]
mcp = json.loads((root / ".mcp.json").read_text())
name = next(iter(mcp["mcpServers"]))
if mcp["mcpServers"][name]["url"] != url: err.append(".mcp.json URL differs from server.json")
for f in ["cursor-mcp.json", "bearer-token-mcp.json"]:
    if json.loads((root / "examples" / f).read_text())["mcpServers"][name]["url"] != url: err.append(f"examples/{f} URL differs")
if json.loads((root / "examples" / "vscode-mcp.json").read_text())["servers"][name]["url"] != url: err.append("vscode URL differs")
if tomllib.loads((root / "examples" / "codex-config.toml").read_text())["mcp_servers"][name]["url"] != url: err.append("codex URL differs")
if url not in (root / "README.md").read_text(): err.append("README does not contain the server URL")
plugin = json.loads((root / ".claude-plugin" / "plugin.json").read_text())
market = json.loads((root / ".claude-plugin" / "marketplace.json").read_text())
if plugin["version"] != market["plugins"][0]["version"]: err.append("plugin and marketplace versions differ")
skill = root / "skills" / name / "SKILL.md"
if not skill.exists() or not skill.read_text().startswith("---\nname: " + name): err.append("skill missing or front matter wrong")
print("\n".join(err) or "OK")
sys.exit(1 if err else 0)
