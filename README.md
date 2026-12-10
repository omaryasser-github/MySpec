# MySpec

[![CI](https://github.com/omaryasser-github/MySpec/actions/workflows/ci.yml/badge.svg)](https://github.com/omaryasser-github/MySpec/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Give your AI useful context about how you work and what you know.**

MySpec is a local MCP server that conducts a structured, bilingual interview, saves your profile on your machine, and makes that context available to MCP-compatible AI hosts. It can also provide project gap-analysis context and time-boxed onboarding plans.

## Quick start: local MCP server

### Requirements

* Python 3.10 or newer.
* An MCP host that supports local stdio servers, such as Cursor, Claude Desktop, or Windsurf.

### Install

From the repository root, create a virtual environment and install the server:

```powershell
cd mcp-server
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
```

On macOS or Linux, activate with `source .venv/bin/activate` instead.

### Connect your MCP host

Add a server entry to your host's MCP configuration. Replace the example paths with absolute paths on your machine:

```json
{
  "mcpServers": {
    "myspec-local": {
      "command": "C:/path/to/MySpec/mcp-server/.venv/Scripts/myspec-mcp-server.exe",
      "args": ["--profile", "C:/Users/your-name/.myspec/profile.json"],
      "env": {
        "MYSPEC_LANG": "en"
      }
    }
  }
}
```

On macOS or Linux, use `.../mcp-server/.venv/bin/myspec-mcp-server` as the command. The `--profile` argument is optional; by default, MySpec uses `~/.myspec/profile.json`. Restart or refresh your MCP host after saving its configuration.

### Run your interview

Ask your AI host to start the MySpec interview. The host uses the server tools to present 50 questions in pairs, collect your answers, and save the resulting profile locally. Choose English or Modern Standard Arabic. The interview tools validate submitted question IDs and answers; the host carries the accumulated answers between tool calls.

The saved profile is available to the host through MySpec's profile resources. You can also ask the host to use it for project gap analysis or an onboarding plan.

## What MySpec provides

The local MCP server exposes:

* **Interview tools:** `start_interview`, `advance_interview`, and `finalize_interview`.
* **Profile resources:** summary, skills, preferences, and full profile views.
* **Project tools:** `get_gap_analysis` and `get_onboarding_plan`.
* **Prompt templates:** `onboarding` and `gap_check`.

MySpec runs over **stdio**. The MCP host starts the server as a local child process. The server does not expose an HTTP endpoint, listen on a port, make runtime network calls, or send profile data to a cloud service. Profile data is stored as canonical JSON at `~/.myspec/profile.json` unless you configure another `.json` path.

For detailed setup, configuration precedence, legacy Markdown migration, and tool reference, see the [MCP server guide](mcp-server/README.md).

## Manual prompt alternative

You can run MySpec without an MCP host by using the prompts in [`prompts/`](prompts/):

1. Open [`prompts/master-interview-standalone.md`](prompts/master-interview-standalone.md) and use it as the system prompt in your preferred AI chat.
2. Complete the interview and save the generated profile locally.
3. Use [`prompts/project_onboarding.md`](prompts/project_onboarding.md) when you want help starting a project.

This standalone workflow is separate from the MCP server, which validates and writes canonical `profile.json` through its interview tools.

## Development

The MCP server package and its tests are in [`mcp-server/`](mcp-server/). To install development dependencies and run its test suite:

```powershell
cd mcp-server
python -m pip install -e ".[dev]"
python -m pytest -v
```

See the [project phase documents](docs/phases/) for the development roadmap and implementation history. MySpec is released under the [MIT License](LICENSE).
