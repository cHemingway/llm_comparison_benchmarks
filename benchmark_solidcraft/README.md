# Coding-agent benchmark (Harbor)

Runs several coding agents on the same tasks in Docker sandboxes, using
[Harbor](https://docs.harborframework.com) 0.31.0. Run all commands from this folder in PowerShell.

| File | Purpose |
| --- | --- |
| `bench.yaml` | The agents and models to compare, 2 trials at a time |
| `agents-image/` | Base image with the agent CLIs |
| `tasks/example/` | Example task: a bug in interval merging, with hidden tests |
| `make_variants.py` | Make copies of a task from a CSV of substitutions |
| `summarise.py` | Tables, trajectories and stage breakdown for a job (uses `transcripts.py`, `stages.py`) |
| `export_benchmark.py` | Make a standalone repo from one job: report, results and what is needed to rerun it |
| `solidcraft-image/` | Optional image with SolidCraft and PrusaSlicer, for CAD tasks |

## 1. One-time setup

```powershell
winget install Docker.DockerDesktop
```

```powershell
winget install astral-sh.uv
```

```powershell
uv tool install harbor==0.31.0
```

The version is pinned because the two subscription logins rely on settings (`CLAUDE_FORCE_OAUTH`,
`CODEX_FORCE_AUTH_JSON`) that Harbor's docs don't list, so an upgrade could change them.

Docker Desktop must be running with the WSL2 backend. Claude Code and Codex must be installed on
Windows for their logins. No separate Python is needed: `uv run` provides it.

Then set up credentials with the script kept outside this folder:

```powershell
pwsh -ExecutionPolicy Bypass -File ..\set-bench-credentials.ps1
```

The credential script runs `claude setup-token` (saved as `CLAUDE_CODE_OAUTH_TOKEN`), runs `codex login` if there is no
`~/.codex/auth.json`, asks for `OPENROUTER_API_KEY`, and sets `HARBOR_TELEMETRY=0`. Open a new
terminal afterwards.

Build the image with the agent CLIs (once, a few minutes):

```powershell
docker build -t bench-agents:local agents-image
```

## 2. Check without spending tokens

Config and credential presence (needs the credentials above; does not test that they work):

```powershell
harbor run -c bench.yaml --dry-run
```

Docker build and verifier, with no agent. Expected reward: **0**. No credentials needed, because
`-a` replaces the agent list:

```powershell
harbor run -c bench.yaml -a nop
```

Start all four sandboxes with their CLIs, without running them:

```powershell
harbor run -c bench.yaml --install-only
```

How agents authenticate:

```powershell
harbor agent auth claude-code
```

## 3. Run the benchmark (paid / uses subscription quota)

Cheapest first test, one agent on OpenRouter:

```powershell
harbor run -c bench.yaml -a pi -m openrouter/z-ai/glm-5.4 --ak skip_install=true
```

Everything (4 agents x every task in `tasks/`):

```powershell
harbor run -c bench.yaml
```

Add `-k 3` to repeat each combination three times. `-a` drops the settings in `bench.yaml`
(including `env`), so to run a subset involving `claude-code` or `codex`, copy `bench.yaml` and delete
the agents you don't want.

## 4. Summarise

```powershell
uv run summarise.py
```

Reads the most recently started job in `jobs/`. Pass a job folder to pick another. It writes:

- `summary.md` and `summary.csv`: one row per trial. The markdown table links to each trial's
  trajectory, the files the agent created or changed, and its `/tmp` scratch files.
- `trajectory.md` in each trial folder. Reasoning, tool calls and output are collapsed, and each is cut
  to 200 lines (first 100 and last 100; change with `--max-lines`). Token-like strings are masked here,
  but **not** in Harbor's raw files.
- `stages.csv`: see below.

Each run replaces the three summary files.

The `collection` column shows artifacts Harbor failed to save or skipped, and a warning is printed. Such
a trial can still pass or fail normally, so check this before concluding an agent produced nothing.

- `input_tokens` **includes** `cached_tokens`. Agents may count caching differently.
- `wall_s` is the whole trial (sandbox start, agent, verifier); `agent_s` is the agent alone.
- `cost_usd` for `claude-code` and `codex` is an estimate at API prices, not what your subscription is
  charged. It can be blank if a price is unknown.
- `tool_calls` comes from `agent/trajectory.json`, including subagents.

To browse trajectories and logs in a web page instead: `harbor view jobs`.

### Stage breakdown (paid)

```powershell
uv run summarise.py --stages
```

A small model reads a shortened copy of each trajectory, picks up the stages (research, schematic
capture, PCB layout, ...) and says where each starts. Time, tokens, cost and tool calls per stage are
then added up from the trajectory. The result is added to `summary.md` and `stages.csv`.

- Uses `deepseek/deepseek-v4-flash` on OpenRouter with `OPENROUTER_API_KEY`; change with
  `--stage-model`. The cost is printed and is not included in trial costs.
- Results are saved in each trial's `stages.json` and reused; `--redo` analyses again.
- Names found for a task are offered to later trials of it, so agents can be compared. To suggest your
  own: `--stage-names "research,schematic capture,pcb layout"` (with `--redo` if already analysed).
- Times are approximate. A `~` cost means the agent reported only a total, shared out by token count.

## What is kept from a sandbox

The container is deleted after each trial. These are copied to `jobs/<job>/<trial>/artifacts/` first:

- `/app`, listed in the example's `task.toml`.
- `/tmp`, listed in `bench.yaml`, except agent config and credential folders.

Anything written elsewhere (for example the home folder) is lost, unless you add it to `artifacts`.
"Created or changed" means the file differs from everything in the task's `environment/` folder.

## What the container installs

`bench-agents:local`, built from `agents-image/Dockerfile`:

- **Base:** Ubuntu 24.04. Agents run as root.
- **Agents:** Claude Code 2.1.355, Codex 0.179.0, pi 1.11.0, with Node 22 and npm (through nvm).
- **Tools:** Python 3.12 (`python3`), uv 0.11.29, build-essential (gcc, make), git, curl, jq, unzip,
  ripgrep, procps, ca-certificates.

There is no `pip` for the system Python; use `uv` for Python packages. Agents can also install system
packages with `apt-get update` then `apt-get install` (the example task allows public network access).
Put task-specific tools (for example CAD or electronics software) in that task's own Dockerfile.

## Cached sandboxes

`agents-image/Dockerfile` installs pinned CLIs (claude-code 2.1.355, codex 0.179.0, pi 1.11.0) into the
image `bench-agents:local`. Every task starts `FROM` it, and `bench.yaml` sets `skip_install: true`.
In testing, agent setup takes about 1 s (about 250 s for claude-code and codex without it), and a
sandbox with a warm cache starts in about 5 s.

- **Upgrading:** change the `ARG` versions, then rebuild with the command in section 1. To pick up
  Ubuntu updates too, add `--pull --no-cache`.
- **What can remove it:** `docker image prune -a`, `docker system prune -a` or a Docker reset. Trials
  then fail at the build step; rebuild the image. Automatic build-cache trimming does not remove it.
  Anything a task's own Dockerfile adds is still in the build cache and may occasionally be rebuilt.

## Adding tasks and variants

```powershell
harbor init me/mytask -t -o tasks --no-solution
```

Then start its Dockerfile with `FROM bench-agents:local` (install what the task needs after that), and add `instruction.md`, `tests/`, and `artifacts = ["/app"]` in `task.toml`
(the verifier runs in a separate container and only sees what is listed there). Keep `.sh` files with
LF line endings.

For variants, put `{{placeholders}}` in a template task's `instruction.md`. Keep templates **outside**
`tasks/` (for example `templates/mytask`), or the unfilled template gets benchmarked too. CSV header =
placeholder names, plus an optional `name` column:

```csv
name,function,example
nested,total_covered,60-180 90-120
```

```powershell
uv run make_variants.py templates/mytask mytask.csv
```

```powershell
harbor run -c bench.yaml -p variants/mytask
```

`-p` replaces the `./tasks` dataset and keeps the agents. Only `instruction.md` is substituted.

## Safety notes

- Sandboxes have internet access and hold the credential of the agent running in them. Only run tasks you trust.
- Look through `jobs/` for secrets before sharing it or using `harbor upload`.

## Verified

- `-a nop` scores 0; a temporary reference fix run with `-a oracle` scores 1.
- All four agent entries start with the pinned CLIs from `bench-agents:local` (`--install-only`).
- `make_variants.py` on a throwaway template; `summarise.py` on `nop`/`oracle` jobs.
- One real run (before the move to `bench-agents:local`), `pi` with `openrouter/z-ai/glm-5.4`: reward 1, 7699 input (6208 cached) and 540 output
  tokens, $0.0053, 3 tool calls (matches the trajectory). The OpenRouter key was not found in `jobs/`.

## Not verified

- **`--stages` on a complex task.** It has run once with the real model on the short `pi` trial ($0.0001),
  and the stage totals added up to the trial's. The last step of a trajectory always counts as 0 s.
- **Stage and export output for `claude-code` and `codex` trajectories**, and for long, multi-stage
  tasks. Real data so far is one short `pi` run.

- **Claude and Codex logins.** Neither has been used in a sandbox.
- **Model access.** Harbor does not check model names (`--dry-run` says so). Separately: both OpenRouter
  IDs are in OpenRouter's public model list (GLM 5.4 has now run), `claude-opus-5-5` is in Anthropic's docs (listed as legacy;
  Opus 5.6 is newer), and `gpt-6-sol` is in the local Codex model list (6.1 and 6.2 are newer). Whether
  your plans allow them, and whether pi 1.11.0 can run DeepSeek V4 Pro, is untested.
- **Running `claude` and `codex` on a real prompt** with `skip_install`.
- **Tokens, cost and tool counts for `claude-code` and `codex`.** The pi cost is pi's own figure; it
  has not been compared with your OpenRouter billing.
- **Credential script.** The Claude token step has not been confirmed to work.
- **Codex token refresh.** The sandbox gets a copy of `auth.json`; if Codex refreshes the token there,
  you may have to run `codex login` again.
- **Rate limits** when trials share one subscription.

## Publishing one benchmark

`export_benchmark.py` builds a new folder for one job: the report as `README.md`, the job's files, the
config, its tasks and the Dockerfiles they build on. The scripts here are not copied. Home folder paths
are replaced with `~`, and it stops if it finds a credential or email address. Read the output before
publishing it.

```powershell
uv run export_benchmark.py --config bench.yaml --job jobs/<name> --report summary.md --out ../my-benchmark
```
