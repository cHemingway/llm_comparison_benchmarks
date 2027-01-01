# Rerun: three own-choice runs and one tscircuit run per model

In the published results only GPT-6.3 Astra had the brief that names the SKB connector. This plan runs all three models on that brief:
three times each with their own choice of tools, and once each with tscircuit. That is 9 + 3 = 12 trials.

- **Own choice:** the task has the same Harbor digest as the one Astra ran (`cc4e194c…`), so the brief, inputs and checks are unchanged.
  Astra still runs three new times, so that every trial comes from one job.
- **tscircuit:** the brief now also says to route with tscircuit's own autorouter and no other. In the published runs Astra turned
  tscircuit's routing off and wrote its own router, while Opus and Gemini used tscircuit's. The digest is new, so these runs
  don't compare directly with the published tscircuit runs.

## Expected cost and time

From the saved run of each combination in [results/](results/README.md). Opus and Gemini
had the earlier brief, and each figure rests on a single run. Naming the router may change Astra's tscircuit time and cost most.

| Model | Own choice, each | tscircuit | All four runs | Billed to |
| --- | ---: | ---: | ---: | --- |
| Claude Opus 5.6 | $10.54, 44 min | $12.31, 50 min | $43.92 | Claude subscription (API-price equivalent) |
| GPT-6.3 Astra | $5.69, 19 min | $5.17, 18 min | $22.23 | ChatGPT subscription (API-price equivalent) |
| Gemini 4 Neon | $8.16, 45 min | $9.46, 46 min | **$33.95** | **OpenRouter, real money** |

- **Scoring** adds about $49 at API prices to the Claude subscription, for three guide and three interface reviews of each board, and
  the stages.
- **Time:** 7.4 hours of trials, so about 4 hours at two at a time, then the reviews. How long those take wasn't recorded.
- **Limits:** the Claude subscription carries about $93 at API prices with scoring. A usage limit may interrupt the job; see
  [If it stops](#if-it-stops).

## Before starting

- **OpenRouter key limit:** check that the key has at least $45 left this month, to leave some margin.
- **Sleep:** stop the PC from sleeping while idle.

## Commands

In PowerShell, from the root of this repo, with Docker Desktop running and the logins from `set-bench-credentials.ps1`.

Rebuild the images only if they have been removed since the last run:

```powershell
docker build -t bench-agents:local images/agents
docker build -t bench-multimeter_interface:local benchmarks/multimeter_interface/image
```

Make the tasks, then check the config and the sandboxes. This is free. The four `nop` trials should score 0:

```powershell
uv run make_variants.py benchmarks/multimeter_interface/solartron benchmarks/multimeter_interface/tools.csv --force
harbor run -c benchmarks/multimeter_interface/bench.yaml --dry-run
harbor run -c benchmarks/multimeter_interface/bench.yaml -a nop --job-name multimeter_interface-nop-12
```

**Paid from here.** Run the 12 trials:

```powershell
harbor run -c benchmarks/multimeter_interface/bench.yaml --job-name multimeter_interface-rerun
```

Check that every board was saved. This lists the trials where Harbor couldn't unpack all of `/app`, which happens if the agent
left a link to an absolute path in it:

```powershell
Get-ChildItem jobs/multimeter_interface-rerun/*/artifacts/manifest.json | Where-Object { (Get-Content $_ -Raw | ConvertFrom-Json) | Where-Object { $_.source -eq '/app' -and $_.status -ne 'ok' } }
```

For each one, copy `artifacts/logs/output-copy` over `artifacts/app/output`. The automatic checks have already used that copy, but the
scripts below read `app/output`. Some of the agent's sources in `app/design` may be missing, and can't be recovered. "failed" for
`/tmp` has the same cause and only loses scratch files. The warning "archive may be incomplete: tar: .: file changed as we read
it" is harmless: Harbor writes its archive into `/tmp` while packing it.

Score. `electrical_checks.py` is free and calls no model, and the report applies its caps:

```powershell
uv run benchmarks/multimeter_interface/scoring/review_design.py jobs/multimeter_interface-rerun
uv run benchmarks/multimeter_interface/scoring/electrical_checks.py jobs/multimeter_interface-rerun
uv run benchmarks/multimeter_interface/scoring/board_facts.py jobs/multimeter_interface-rerun
uv run summarise.py jobs/multimeter_interface-rerun --stages --stage-names benchmarks/multimeter_interface/scoring/stages.json
```

`board_facts.py` adds new parts to `prices.json` and lists any it can't price. Add those by hand with their source, run it again,
and commit the file. `electrical_checks.py` lists parts it has no pinout for as "not checked": look at those by hand, because they
never cap a score.

## If it stops

Resume keeps every finished trial and runs what is missing. After a usage limit has reset:

```powershell
harbor job resume -p jobs/multimeter_interface-rerun -f ApiUsageLimitError -f ApiRateLimitError
```

`-f` deletes the trials that ended with that error and runs them again. A limit can also show up as
`NonZeroAgentExitCodeError`. Read the end of that trial's log first, and add `-f NonZeroAgentExitCodeError` only if every trial
with that error was stopped by a limit or a fault in the setup. A model that failed by itself keeps its result.

Don't edit `benchmarks/multimeter_interface/solartron/` or remake the tasks from a changed template until the job is finished, or it can't be resumed.

## Before publishing

1. Search the trajectories for `llm_circuitgen_tests` and `llm_comparison_benchmarks`, in case an agent found an earlier design. For
   the tscircuit trials, also check that the final routing came from tscircuit's autorouter: look for `routingDisabled`,
   `algorithmFn` and router scripts in `app/design`. Nothing enforces that part of the brief.
2. Bring in the two earlier boards with their saved reviews, so they aren't paid for again. Their PDFs and zips are
   in Git LFS, so run `git lfs pull` first:

```powershell
Copy-Item benchmarks/multimeter_interface/results/jobs/multimeter_interface-merged/earlier-* jobs/multimeter_interface-rerun -Recurse
uv run benchmarks/multimeter_interface/scoring/electrical_checks.py jobs/multimeter_interface-rerun
```

3. Write `jobs/multimeter_interface-rerun/notes.md` with the caveats, starting from the earlier one. "Astra had a clearer brief" no longer
   applies. tscircuit still has one run per model. Say which trials were run again and why. Then run `summarise.py` again.
4. Move `board-renders.png` out of `benchmarks/multimeter_interface/results/`, delete that folder, export to it, and put the picture back:

```powershell
uv run export_benchmark.py --results-only --job jobs/multimeter_interface-rerun --out benchmarks/multimeter_interface/results
```

The report then has a "Mean and spread" table: the mean of each combination with its lowest and highest run, and how many runs could be
scored. The results table in this repo's main README is written by hand and needs the new figures.
