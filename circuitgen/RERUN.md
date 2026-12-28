# Rerun with three runs per combination

The published results have one run per combination, and only GPT-6.3 Astra had the brief that names the SKB connector.
This plan runs all three models three times on that brief, with tscircuit and with their own choice of tools: 18 trials.

The task made from this repo has the same Harbor digest as the one Astra ran (`971eed88…` for tscircuit, `cc4e194c…` for own
choice), so the brief, inputs and checks are unchanged. Astra still runs three new times, so that every trial comes from one job.

## Expected cost and time

Three times the figures of each saved run in [circuitgen_benchmarks](https://github.com/cHemingway/circuitgen_benchmarks).
Opus and Gemini had the earlier brief, and each figure rests on a single run.

| Model | tscircuit, each | Own choice, each | All six runs | Billed to |
| --- | ---: | ---: | ---: | --- |
| Claude Opus 5.6 | $12.31, 50 min | $10.54, 44 min | $68.55 | Claude subscription (API-price equivalent) |
| GPT-6.3 Astra | $5.17, 18 min | $5.69, 19 min | $32.57 | ChatGPT subscription (API-price equivalent) |
| Gemini 4 Neon | $9.46, 46 min | $8.16, 45 min | **$52.88** | **OpenRouter, real money** |

- **Scoring** adds about $73 at API prices to the Claude subscription: $71 for three guide and three interface reviews of 18
  boards, and $3 for the stages.
- **Time:** 11.3 hours of trials, so about 6 hours at two at a time. Reviews come after that. How long they take wasn't recorded.
- **Limits:** the Claude subscription carries the most, about $142 at API prices with scoring. A usage limit may well interrupt the
  job; see [If it stops](#if-it-stops). Have about $70 of OpenRouter credit, to leave some margin.

## Before starting

- **OpenRouter key limit:** the job needs about $53, so check that the key's monthly limit has at least $70 left.
- **Sleep:** stop the PC from sleeping while idle. The job takes about 6 hours.

## Commands

In PowerShell, from the root of this repo, with Docker Desktop running and the logins from `set-bench-credentials.ps1`.

Rebuild the images only if they have been removed since the last run:

```powershell
docker build -t bench-agents:local agents-image
docker build -t bench-circuitgen:local circuitgen/image
```

Make the tasks, then check the config and the sandboxes. This is free. The `nop` trials should score 0:

```powershell
uv run make_variants.py circuitgen/solartron circuitgen/tools.csv --force
harbor run -c circuitgen/bench.yaml --dry-run
harbor run -c circuitgen/bench.yaml -a nop -k 1 --job-name circuitgen-nop
```

**Paid from here.** Run the 18 trials:

```powershell
harbor run -c circuitgen/bench.yaml --job-name circuitgen-3x
```

Bring in the two earlier boards with their saved reviews, so they aren't paid for again. This expects
`circuitgen_benchmarks` beside this repo:

```powershell
Copy-Item ../circuitgen_benchmarks/results/jobs/circuitgen-merged/earlier-* jobs/circuitgen-3x -Recurse
```

Check that every board was saved. This lists the trials where Harbor couldn't unpack all of `/app`, which happens if the agent
left a link to an absolute path in it:

```powershell
Get-ChildItem jobs/circuitgen-3x/*/artifacts/manifest.json | Where-Object { (Get-Content $_ -Raw | ConvertFrom-Json) | Where-Object { $_.source -eq '/app' -and $_.status -ne 'ok' } }
```

For each one, copy `artifacts/logs/output-copy` over `artifacts/app/output`. The automatic checks have already used that copy, but the
scripts below read `app/output`. Some of the agent's sources in `app/design` may be missing, and can't be recovered. "failed" for
`/tmp` has the same cause and only loses scratch files. The warning "archive may be incomplete: tar: .: file changed as we read
it" is harmless: Harbor writes its archive into `/tmp` while packing it.

Score from a checkout that has both this plan's `report.py`, for the mean and spread, and the `dev` branch's scoring. `dev` has what the
published scores now use: the current review rules, and a `summarise.py` and `report.py` that apply the caps from `electrical_checks.py`.
Without them the report ignores those caps. `electrical_checks.py` is free and calls no model.

```powershell
uv run circuitgen/review_design.py jobs/circuitgen-3x --runs 3
uv run circuitgen/electrical_checks.py jobs/circuitgen-3x
uv run circuitgen/board_facts.py jobs/circuitgen-3x
uv run summarise.py jobs/circuitgen-3x --stages --stage-names circuitgen/stages.json
```

`board_facts.py` adds new parts to `prices.json` and lists any it can't price. Add those by hand with their source, run it again,
and commit the file. `electrical_checks.py` lists parts it has no pinout for as "not checked": look at those by hand, because they
never cap a score.

## If it stops

Resume keeps every finished trial and runs what is missing. After a usage limit has reset:

```powershell
harbor job resume -p jobs/circuitgen-3x -f ApiUsageLimitError -f ApiRateLimitError
```

`-f` deletes the trials that ended with that error and runs them again. A limit can also show up as
`NonZeroAgentExitCodeError`. Read the end of that trial's log first, and add `-f NonZeroAgentExitCodeError` only if every trial
with that error was stopped by a limit or a fault in the setup. A model that failed by itself keeps its result.

Don't edit `circuitgen/solartron/` or remake the tasks from a changed template until the job is finished, or it can't be resumed.

## Before publishing

1. Search the trajectories for `llm_circuitgen_tests` and `circuitgen_benchmarks`, in case an agent found an earlier design.
2. Write `jobs/circuitgen-3x/notes.md` with the caveats. Start from the earlier one, and drop "one run per combination" and
   "Astra had a clearer brief", which no longer apply. Say which trials were run again and why. Then run `summarise.py` again.
3. Delete `results/` in `circuitgen_benchmarks` except for `board-renders.png`, export to a new folder, and copy it in:

```powershell
uv run export_benchmark.py --results-only --job jobs/circuitgen-3x --out ../circuitgen-3x-results
```

The report then has a "Mean and spread" table: the mean of each combination with its lowest and highest run, and how many runs
could be scored. The summary table in that repo's own README is written by hand and needs the new figures.
