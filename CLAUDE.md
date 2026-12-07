# Birch Aquarium Map Heatmaps

Renders per-tank values as a heatmap on the Birch Aquarium map. `README.md` is the user-facing guide; the Usage section below is what an agent working in the repo needs.

## Usage

```sh
uv sync                                              # install
uv run birchmap values.csv -o heatmap.png --title "…" --cmap coolwarm
uv run pytest                                        # test
uv run ruff check . && uv run ruff format --check .  # lint
```

- **Input:** a CSV with `tank,value` columns, one row per tank. Tanks left out stay uncolored. An unknown or duplicate tank name is an error.
- **CLI options:** `-o` output path, `--title`, `--cmap` (any matplotlib colormap), `--vmin`/`--vmax` to fix the color scale, `--no-labels`.
- **Python API** (`src/birchmap/__init__.py`): `load_tanks()`, `build_mask(tanks, MAP.size)` returns a label image (0 = background, i + 1 = the i-th tank in `tanks.json` order), `read_values(csv)`, `plot_heatmap(values, ...)` returns a matplotlib figure.

### Data

- `data/map_blank.png` is the base map every coordinate refers to. `data/map_annotated.png` is the labeled reference with the life-support system legend; its pixel `(x, y)` is `(x - 60, y - 77)` on the blank map.
- `data/tanks.json` holds one entry per tank: `{"name": {"label": [x, y], "outline": [[x, y], ...]}}`. Edit an `outline` to fix a tank's shape and a `label` to move its label. A label point outside its outline gets a leader line to the tank, which is how small tanks (Skinks, 9b, 9c, 29, 30, Boreal Jewels) are labeled.
- Outlines are hand-tidied polygons with straight edges that reach each tank's drawn border. Keep new outlines in that style rather than tracing pixel-level edges. Approximate by design: the 8/9a split and the Boreal Jewel 1–3 thirds.
- `data/examples/` pairs each example CSV with the image it produces. After any change to rendering or `tanks.json`, regenerate them with the commands in `README.md` under Examples, and look at the output.

## Principles

### KISS — Keep It Simple
- Write the smallest code that solves the problem.
- No speculative features, flags, abstractions, or fallbacks.
- Three similar lines beat a premature abstraction.
- Delete unused code; don't preserve it "just in case."

### CRUD — One Job Per Unit
- Each function does one thing: **C**reate, **R**ead, **U**pdate, or **D**elete.
- No mixed read+write side effects in a single path.
- Pure where possible; push I/O to the boundaries.
- State changes are explicit and localized.

### Style
- Code speaks for itself — no comments explaining *what*.
- Comment only non-obvious *why* (constraints, invariants, gotchas).
- Names carry meaning. If a comment is needed, try a better name first.

### Secrets
- **Never** paste auth tokens, API keys, passwords, private keys, session cookies, OAuth/JWT tokens, `.env` contents, or any post-auth credential into the chat.
- If a secret is needed, reference it by name (e.g. `OPENAI_API_KEY`) and load it from the environment, a secrets manager, or a gitignored `.env` file.
- If a secret is accidentally shared, treat it as compromised: rotate immediately, then scrub history.
- Do not commit secrets. Add `.env`, `*.pem`, `*.key`, and credential files to `.gitignore` before first commit.

## Agents

A five-agent pipeline lives in `.claude/agents/` — see [`.claude/agents/README.md`](.claude/agents/README.md) for the roster, flow, and trigger threshold.

Start with `team-lead` for any change broader than a single-line fix. It dispatches Planner ⇄ SWE to reconcile a plan, blocks on your explicit go-ahead, then runs SWE → QA → Deployer.

Grow each agent's `## Memory` section as the project teaches you things.

## Workflow (One Ticket Per PR)

1. **Branch** — `git checkout -b t{N}-short-description`
2. **Plan** — Read ticket, outline types/functions/tests, get approval.
3. **Tests** — Write failing tests first; define expected behavior.
4. **Implement** — Minimum code to pass tests.
5. **Simplify** — Lint, format, all tests green, no warnings.
6. **PR** — `gh pr create --title "T{N}: {Title}" --body '...'` then `gh pr merge --auto --squash --delete-branch`.
7. **Monitor** — `gh pr checks --wait`; rebase if needed. Auto-merge fires on green.

## Formats

### Commit
```
T{N}: {verb} {what changed}
```

### PR Title
```
T{N}: {Ticket title}
```

### PR Body
Use **single quotes** around `gh pr create --body` content to avoid shell interpolation.
