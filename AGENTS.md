# Working in this repository

What this is, and the results: [README.md](README.md). How the scripts, viewer and sandboxes work, and the rules for adding a benchmark:
[docs/how-it-works.md](docs/how-it-works.md).

## Rules

- **Share code.** Running a benchmark and checking a board use the code in `pcb_checks/` wherever possible, instead of developing it again each time.
  A benchmark's own folder has only what that benchmark alone needs. If a second benchmark needs something, move it to `pcb_checks/`.
- **Don't run tests unnecessarily.** Skip a test when you are pretty sure that the code it covers hasn't been touched.
- **New work goes to `dev`,** through a pull request. `main` is the version to share, and changes only when Chris asks for a merge.
- **New results go in the root README too.** Whenever new benchmark results are added, update the root README's tables and graphs in the same pull
  request. `uv run docs/overall_chart.py` redraws the overall graph.
- **Chris writes the README's text by hand.** Update its figures and graph, but report wording that has become wrong instead of changing it.
- **This repository is public.** Hidden tests never go in it, nor anything that describes what they measure.

## Merging dev into main

Steps 1 to 5 go to `dev` first.

1. **Open work.** List the pull requests open into `dev`, and ask whether any should go in first.
2. **Graph and tables in the main README.**
   - Run `uv run docs/overall_chart.py`. It redraws the graph and prints the figures for the totals table.
   - Compare every figure in each benchmark's table with its published results: `summary.csv` for time and run cost, and each trial's `total.json`,
     `cost.json` and `angles.json` for the rest. Times leave out pauses, which the job's caveats give. The same figures are also in
     `benchmarks/<name>/README.md`.
   - Every published benchmark is in both the totals table and the graph.
3. **README text.** Leave it alone. Read it against the new results and list what now looks very wrong, such as who won, how many benchmarks there are,
   score weights, or a TODO that is done.
4. **Nothing private.** Look through `git diff origin/main origin/dev` for hidden test content, home folder paths and private designs.
   `tests/test_publish.py` looks for credentials, but can't read PDFs or zips.
5. **Tests pass.** If they passed on this commit already, use that result. Otherwise run all three, which spend no tokens:

   ```powershell
   uv run --python 3.13 --with pytest --with pytest-xdist --with pyyaml --with numpy --with shapely==2.1.2 --with gerbonara==1.6.3 --with cadquery-ocp-novtk --with matplotlib --with pymupdf pytest tests -n 4
   uv run tests/test_stages.py
   node --test tests/*.mjs
   ```

   `tests/test_publish.py` also checks the links between files and into the viewer. Only the test that needs openEMS may be skipped.
6. **Merge** with a pull request from `dev` to `main`, as a merge commit. Don't squash it, or the next merge conflicts. Keep `dev`.
7. **Check what was published.** The "Publish the viewers" workflow passes, `main`'s README links to `/viewer/` and `dev`'s to `/dev/viewer/`, `main` is merged
   back into `dev`, and [both](https://chemingway.github.io/llm_comparison_benchmarks/dev/viewer/)
   [viewers](https://chemingway.github.io/llm_comparison_benchmarks/dev/viewer/) open a board from each benchmark.
