# Rerun with tscircuit, once per model

In the published results only GPT-6.3 Astra had the brief that names the SKB connector. This plan runs all three models once on
that brief with tscircuit: 3 trials. The own-choice task isn't run again.

The task made from this repo has the same Harbor digest as the one Astra ran (`971eed88…`), so the brief, inputs and checks are
unchanged. Astra still runs again, so that all three trials come from one job.

## Expected cost and time

From the saved tscircuit runs in [circuitgen_benchmarks](https://github.com/cHemingway/circuitgen_benchmarks). Opus and Gemini had the
earlier brief, and each figure rests on a single run.

| Model | Cost | Time | Billed to |
| --- | ---: | ---: | --- |
| Claude Opus 5.6 | $12.31 | 50 min | Claude subscription (API-price equivalent) |
| GPT-6.3 Astra | $5.17 | 18 min | ChatGPT subscription (API-price equivalent) |
| Gemini 4 Neon | **$9.46** | 46 min | **OpenRouter, real money** |

- **Scoring** adds about $12 at API prices to the Claude subscription, for three guide and three interface reviews of each board, and
  the stages.
- **Time:** about 1 hour 10 minutes at two at a time, then the reviews. How long those take wasn't recorded.

## Before starting

- **OpenRouter key limit:** check that the key has at least $20 left this month, to leave some margin.
- **Sleep:** stop the PC from sleeping while idle.

## Commands

In PowerShell, from the root of this repo, with Docker Desktop running and the logins from `set-bench-credentials.ps1`.

Rebuild the images only if they have been removed since the last run:

```powershell
docker build -t bench-agents:local agents-image
docker build -t bench-circuitgen:local circuitgen/image
```

Make the tasks, then check the config and the sandboxes. This is free. The `nop` trial should score 0:

```powershell
uv run make_variants.py circuitgen/solartron circuitgen/tools.csv --force
harbor run -c circuitgen/bench.yaml --dry-run
harbor run -c circuitgen/bench.yaml -a nop --job-name circuitgen-nop
```

**Paid from here.** Run the 3 trials:

```powershell
harbor run -c circuitgen/bench.yaml --job-name circuitgen-tscircuit
```

Check that every board was saved. This lists the trials where Harbor couldn't unpack all of `/app`, which happens if the agent
left a link to an absolute path in it:

```powershell
Get-ChildItem jobs/circuitgen-tscircuit/*/artifacts/manifest.json | Where-Object { (Get-Content $_ -Raw | ConvertFrom-Json) | Where-Object { $_.source -eq '/app' -and $_.status -ne 'ok' } }
```

For each one, copy `artifacts/logs/output-copy` over `artifacts/app/output`. The automatic checks have already used that copy, but the
scripts below read `app/output`. Some of the agent's sources in `app/design` may be missing, and can't be recovered. "failed" for
`/tmp` has the same cause and only loses scratch files. The warning "archive may be incomplete: tar: .: file changed as we read
it" is harmless: Harbor writes its archive into `/tmp` while packing it.

Score. `electrical_checks.py` is free and calls no model, and the report applies its caps:

```powershell
uv run circuitgen/review_design.py jobs/circuitgen-tscircuit --runs 3
uv run circuitgen/electrical_checks.py jobs/circuitgen-tscircuit
uv run circuitgen/board_facts.py jobs/circuitgen-tscircuit
uv run summarise.py jobs/circuitgen-tscircuit --stages --stage-names circuitgen/stages.json
```

`board_facts.py` adds new parts to `prices.json` and lists any it can't price. Add those by hand with their source, run it again,
and commit the file. `electrical_checks.py` lists parts it has no pinout for as "not checked": look at those by hand, because they
never cap a score.

## If it stops

Resume keeps every finished trial and runs what is missing. After a usage limit has reset:

```powershell
harbor job resume -p jobs/circuitgen-tscircuit -f ApiUsageLimitError -f ApiRateLimitError
```

`-f` deletes the trials that ended with that error and runs them again. A limit can also show up as
`NonZeroAgentExitCodeError`. Read the end of that trial's log first, and add `-f NonZeroAgentExitCodeError` only if every trial
with that error was stopped by a limit or a fault in the setup. A model that failed by itself keeps its result.

Don't edit `circuitgen/solartron/` or remake the tasks from a changed template until the job is finished, or it can't be resumed.

## Before publishing

1. Search the trajectories for `llm_circuitgen_tests` and `circuitgen_benchmarks`, in case an agent found an earlier design.
2. Copy the full published job, `circuitgen-merged` (the one with the raw agent logs, not the copy in `circuitgen_benchmarks`), to
   `jobs/circuitgen-merged-2`. Replace its three `solartron-tscircuit__*` trials with the new ones. Its own-choice and earlier boards
   keep their reviews, but bring them up to the current rules with `review_design.py jobs/circuitgen-merged-2 --rescore`, which
   calls no model, then run `electrical_checks.py` and `summarise.py` on it.
3. Update its `notes.md`. All three tscircuit boards now have the same brief, but the own-choice boards of Opus and Gemini still have
   the earlier one. There is still one run per combination.
4. Delete `results/` in `circuitgen_benchmarks` except for `board-renders.png`, export to a new folder, and copy it in:

```powershell
uv run export_benchmark.py --results-only --job jobs/circuitgen-merged-2 --out ../circuitgen-new-results
```

The summary table in that repo's own README is written by hand and needs the new figures.
