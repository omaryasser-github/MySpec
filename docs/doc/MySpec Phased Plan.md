# **MySpec: Phased Plan**

Goal: finish MySpec properly, then extend it so it also works with the online (web) versions of ChatGPT and Claude, then promote it. Work through the phases in order. Each step has the reason, the commands and a "done when" check.  
**Important:** this plan is based on the code that is pushed to GitHub (main last commit Sep 29, 2026; dev last commit Oct 16, 2026). If you edited MySpec locally yesterday and did not push, run git status first and commit or stash those changes before step 1\. Commands below are templates: check names (branches, folders) against your local copy before running them.

## **Overview**

| Phase | Steps | Time | Why together |
| :---- | :---- | :---- | :---- |
| 1\. Make the repo presentable | 1 Merge dev into main, 2 Add LICENSE, 6 Clean names and commits | 1 to 2 days | Simple, and it is the first thing any visitor sees |
| 2\. Make it solid | 3 CI, 4 Packaging bug, 5 One interview source | 2 to 4 days | CI protects every later change. 4 and 5 must be done before an online version, which builds on them |
| 3\. Online version | 7 Remote MCP server, 8 Login, 9 Hosting, 10 Connect to ChatGPT and Claude | 1 to 3 weeks | New architecture, needs its own decisions |
| 4\. Marketing | 11 Launch and promotion | ongoing | Only after it works for other people |

# **Phase 1: Make the repo presentable**

## **Step 1: Merge dev into main**

**Why:** main (what visitors see) is from Sep 29\. dev has newer work from Oct 16 (the MCP interview tools and validation). A repo with its newest work stuck on a side branch looks abandoned.  
`cd MySpec`  
`git status                      # must be clean`  
`git fetch --all --prune`  
`git checkout main`  
`git pull`  
`git log --oneline main..origin/dev    # see what will be merged`  
`git checkout -b merge-dev`  
`git merge origin/dev            # fix conflicts if any`  
`# run tests before going further (see step 3 for setup)`  
`cd mcp-server && python -m pytest -q && cd ..`  
`git checkout main`  
`git merge --no-ff merge-dev -m "Merge dev: MCP interview tools and validation"`  
`git push origin main`  
**Then update README.md**: the main README does not mention the interview tools (start, advance, finalize). Add a short section describing them.  
**Done when:** GitHub main shows the Oct 16 work and the README matches the code.

## **Step 2: Add a LICENSE**

**Why:** without a license file nobody is legally allowed to use or copy the code, even though the repo is public.  
`curl -sL https://raw.githubusercontent.com/licenses/license-templates/master/templates/mit.txt -o LICENSE`  
`# or create LICENSE by hand with the standard MIT text`  
`# edit the year and name: "Copyright (c) 2026 Omar Eldeeb"`  
`git add LICENSE`  
`git commit -m "Add MIT license"`  
`git push`  
Also add license \= "MIT" in pyproject.toml (step 4 touches the same file). On GitHub the repo sidebar should then show "MIT license".  
**Done when:** GitHub shows the MIT license badge on the repo page.

## **Step 6: Clean names and commit hygiene**

**Why:** typos in branch names, file names and commit messages are the first thing a recruiter notices. Do this in Phase 1 because it is cheap and visible.

> * Rename the branch called "refactore" and delete merged branches:  
>   `git branch -m refactore refactor        # if you have it locally`  
>   `git push origin refactor :refactore     # push new name, delete old`  
>   `git push origin --delete dev            # only AFTER dev is merged (step 1)`  
>   `git branch -d merge-dev`  
> * Rename the file with "Qusetions" in its name:  
>   `git mv docs/phases/phase-02-Qusetions-Matrix-Arch.md docs/phases/phase-02-questions-matrix-arch.md`  
>   `# then fix every reference to the old name:`  
>   `grep -rn "Qusetions" .`  
> * Do NOT rewrite old commit messages (git rebase plus force push). History rewriting on a public repo is risky and not worth it. From now on, write clear messages like "Fix question bank path lookup". Optional: add a short CONTRIBUTING note on commit style.  
> * Check output/ folder: if it holds generated personal files, add it to .gitignore and remove it from git with git rm \-r \--cached output.  
> * Set the repo About text and topics on GitHub (topics: mcp, ai, llm, python, personal-profile).

**Done when:** grep \-rni "qusetions\\\|refactore" . returns nothing and git branch \-a shows only branches you want.

# **Phase 2: Make it solid**

## **Step 3: Add CI (GitHub Actions)**

**Why:** you already have unit tests, but nothing runs them on each push. CI also backs up the CI/CD line on your CV with a real example.  
Create .github/workflows/ci.yml:  
`name: CI`  
`on:`  
  `push:`  
    `branches: [main]`  
  `pull_request:`  
`jobs:`  
  `test:`  
    `runs-on: ubuntu-latest`  
    `strategy:`  
      `matrix:`  
        `python-version: ["3.11", "3.12"]`  
    `steps:`  
      `- uses: actions/checkout@v4`  
      `- uses: actions/setup-python@v5`  
        `with:`  
          `python-version: ${{ matrix.python-version }}`  
      `- name: Install`  
        `working-directory: mcp-server`  
        `run: pip install -e ".[dev]"`  
      `- name: Test`  
        `working-directory: mcp-server`  
        `run: python -m pytest -q`  
Check that your pyproject has a dev extra that includes pytest. If not, add it under \[project.optional-dependencies\] and match the Python versions to the ones your pyproject supports. Then add a status badge to the README:  
`![CI](https://github.com/omaryasser-github/MySpec/actions/workflows/ci.yml/badge.svg)`  
**Done when:** a green check shows on your latest commit on GitHub. Optional later: add ruff for linting (pip install ruff; ruff check .).

## **Step 4: Fix the packaging bug**

**The bug:** pyproject.toml only packages mcp-server/src, but the interview tools load the question bank from \<repo\_root\>/questions using a relative path. After a normal pip install that folder does not exist, so the interview tools fail. They only work from a source checkout.  
**Fix (recommended):** move the question files inside the Python package and load them with importlib.resources.  
`git mv questions mcp-server/src/<your_package>/questions`  
`# add an __init__.py in that folder if needed`  
In the code that loads questions:  
`from importlib.resources import files`

`def questions_dir():`  
    `return files("<your_package>").joinpath("questions")`  
Keep the MYSPEC\_QUESTIONS\_PATH environment variable as an optional override. Make sure pyproject includes the data files (for setuptools: \[tool.setuptools.package-data\] with "\<your\_package\>" \= \["questions/\*"\]; for hatchling they are included automatically when inside the package).  
**Test it for real** (this is the check that catches the bug):  
`python -m venv /tmp/testenv`  
`/tmp/testenv/bin/pip install ./mcp-server      # NOT editable mode`  
`cd /tmp                                         # leave the repo folder`  
`/tmp/testenv/bin/python -c "from <your_package> import ...; # call the interview start function"`  
Add this as a CI step too: build the wheel (pip install build; python \-m build), install it in a clean venv and run a smoke test.  
**Done when:** the interview tools work from a non-editable install in a different folder.

## **Step 5: One interview source**

**The problem:** there are now two interview engines: the master-interview.md prompt (the LLM runs the interview from text) and the new MCP tools (start, advance, finalize, run by code). They will drift apart. There are also duplicated files.  
**Decision to make first:** which one is the source of truth? Recommendation: the question bank files (the questions/ data) are the single source. Then:

> * The MCP tools read the question bank directly.  
> * The master-interview prompt is generated from the same question bank by a small script (python scripts/build\_prompts.py) instead of being written by hand.  
> * A test fails if the generated prompt differs from the committed one, so drift is caught in CI.

Steps:  
`find . -name "*.md" -o -name "*.json" | sort    # list candidates`  
`diff -r fileA fileB                              # find the duplicate pairs`  
`# delete the duplicate, update references with grep -rn`  
**Done when:** changing a question in one place changes both the prompt and the MCP tools, and CI enforces it.

# **Phase 3: Online version**

Today MySpec is local only: a stdio MCP server on your machine, no network. ChatGPT and Claude on the web cannot reach a program on your laptop. To work with them you need a **remote MCP server**: a web service on the public internet that speaks MCP over HTTPS. This changes the project: it now handles other people's personal data, so security and login become part of the work.

## **What ChatGPT and Claude web support today (researched Nov 29, 2026\)**

|  | Claude (claude.ai, Desktop, mobile) | ChatGPT (web) |
| :---- | :---- | :---- |
| Who can add a custom remote MCP server | All plans: Free (limited to one custom connector), Pro, Max, Ultra, Team, Enterprise. On Team, only Owners add; on Enterprise, Owners and some custom roles. | The official OpenAI page lists Business and Enterprise/Edu on ChatGPT web. On Business only admins and owners. Free, Plus and Go are not listed on the official page. Some third-party guides say Pro can connect with read-only access, but I could not confirm that on the official page. |
| How to add | Customize, Connectors, \+ Add, Add custom connector, enter name and server URL | Plugins, plus button, Add custom MCP server, enter the public HTTPS URL (no Developer Mode needed anymore) |
| Server requirements | Public internet, HTTPS on port 443 only (no custom port like 8443). Claude connects from Anthropic's cloud, not from your device. | Public HTTPS endpoint supporting streamable HTTP (typically at /mcp), or a Secure MCP Tunnel. |
| Auth options | OAuth, or fixed request headers (API key or bearer token), or no sign in. | OAuth or other configured authentication. OAuth provider should issue refresh tokens (offline\_access scope), or users get logged out. |

**What this means for MySpec:**

> * Claude is the realistic first target: it works on every plan, including Free, so normal users can try MySpec.  
> * ChatGPT custom MCP is mostly for paid Business and Enterprise/Edu workspaces. Individual ChatGPT users on Plus or Free likely cannot add your server. So a ChatGPT-first strategy would reach few people. Plan for a fallback that works everywhere: the user pastes their profile.md into ChatGPT Custom Instructions or a Project (already in your README's Pro Tip).  
> * Rules change often. Before building step 10, re-check the two official pages below.

**Sources:**

> * OpenAI Help Center, Connecting custom MCP servers in ChatGPT: [https\://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt)  
> * OpenAI developers, Connect your plugin to ChatGPT: [https\://developers.openai.com/plugins/deploy/connect-chatgpt](https://developers.openai.com/plugins/deploy/connect-chatgpt)  
> * Claude Help Center, Get started with custom connectors using remote MCP: [https\://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp)  
> * Claude connector authentication docs: [https\://claude.com/docs/connectors/building/authentication](https://claude.com/docs/connectors/building/authentication)  
> * MCP spec, transports (Streamable HTTP): [https\://modelcontextprotocol.io/specification/2025-11-25/basic/transports](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)  
> * MCP spec, authorization: [https\://modelcontextprotocol.io/specification/2025-11-25/basic/authorization](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization)  
> * MCP Python SDK, authorization guide: [https\://github.com/modelcontextprotocol/python-sdk/blob/main/docs/run/authorization.md](https://github.com/modelcontextprotocol/python-sdk/blob/main/docs/run/authorization.md)

## **Step 7: Add a remote (Streamable HTTP) transport**

Your server uses stdio. Add a second mode that serves MCP over HTTP at /mcp. With the official Python SDK this is mostly a change in how you run it:  
`mcp.run(transport="streamable-http")   # serves at http://localhost:8000/mcp`  
Keep stdio as the default so the local, no-network promise in your README stays true. Make remote an explicit opt-in (for example myspec-server \--remote), and document the difference clearly. Test locally with the MCP Inspector:  
`npx @modelcontextprotocol/inspector`

## **Step 8: Login and per-user storage**

A profile is personal data. A remote server must know which user is asking and never mix profiles.

> * Use OAuth 2.1 as the MCP authorization spec describes (links above). Do not write your own OAuth server: use an identity provider (for example Auth0, Clerk, Supabase Auth or Keycloak) and let your MCP server only validate tokens.  
> * Store each profile under the user id from the token, in a database (Postgres, Supabase) instead of files in \~/.myspec.  
> * Encrypt at rest, add a "delete my data" tool or endpoint, and write a short privacy page. Claude and ChatGPT both warn users about untrusted connectors, so clarity here matters.  
> * For a first private test you can skip OAuth and use a fixed bearer token in Claude's request headers setting. Do not publish that version.

## **Step 9: Host it**

Needs a public HTTPS URL on port 443\. Cheap options: Fly.io, Railway, Render, or a small VPS with Caddy for automatic HTTPS. Containerise it so any host works:  
`FROM python:3.12-slim`  
`WORKDIR /app`  
`COPY mcp-server/ .`  
`RUN pip install --no-cache-dir .`  
`CMD ["myspec-server", "--remote", "--host", "0.0.0.0", "--port", "8000"]`  
(Adjust the command name to your real entry point.) During development, test without deploying using a tunnel such as cloudflared tunnel \--url http\://localhost:8000.

## **Step 10: Connect and test in Claude, then ChatGPT**

> 1. Claude: Customize, Connectors, \+ Add, Add custom connector, paste your https URL ending in /mcp, choose authentication, then Connect. Start a chat and ask it to run the interview.  
> 2. Check that tools appear with the right names and descriptions, and that a second account cannot see the first account's profile.  
> 3. ChatGPT: if you have access to a Business or Enterprise/Edu workspace, Plugins, plus, Add custom MCP server. If not, document the paste-your-profile fallback and say clearly in the README which plans are supported.  
> 4. Write a "Connect to Claude" and a "Connect to ChatGPT" section in the README with screenshots.

**Honest risk:** the ChatGPT path may not be usable for most individuals. Decide whether the online version is still worth the cost if Claude is the only fully open target. It probably is, but know it going in.

# **Phase 4: Marketing**

## **Step 11: Launch and promotion**

> * Before posting anything: Phases 1 and 2 done, README has a 30-second demo (GIF or short video), install is one command (pip install or uvx), and the license is there.  
> * Write one clear sentence of value: "Stop re-explaining yourself to your AI. Answer 50 questions once."  
> * Places: Show HN, r/ClaudeAI, r/ChatGPT, r/LocalLLaMA, the MCP server lists and directories, LinkedIn and X posts, a dev.to or Medium article about how it works, and Arabic dev communities since you have Arabic support.  
> * Submit to the Claude connectors directory only after the OAuth and privacy parts are solid.  
> * Measure: GitHub stars, installs, and issues. Reply to every issue quickly in the first weeks.