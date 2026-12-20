# CLAUDE.md — calcofi4py

Thin Python sibling of `calcofi4r` (`../calcofi4r`): the client for the public database
releases (DuckDB over Parquet on GCS, no credentials). **Keep the two packages in step** —
same verbs, same defaults, same conventions (`cc_*` names). Since 0.10.0 (2026-12-19) there is
no PostgreSQL code here: the CTD team's working database was retired, and `postgres.py` /
`ctd.py` (`cc_pg_*`, `cc_ctd_*`, `cc_propose_flags()`, the QC rules and plots) were removed in
step with `calcofi4r`'s `cc_pg_*`. Do not add a database connection back.
Docs are a "Python pkgdown": mkdocs-material + mkdocstrings → gh-pages →
https://calcofi.io/calcofi4py/.

## The README is a test — `tests/test_readme.py`

Every `python` block of `README.md` is executed by pytest against the promoted
release (online); none is skipped. Each block runs in its own
namespace, so a block must stand alone as a reader would paste it. The database release
pipeline (`../workflows/test_release.qmd`) runs this file against the release it is about to
promote, with `CALCOFI_RELEASE_VERSION` (+ `CALCOFI_RELEASE_PREFIX` on a staging run) pointing
`"latest"` there; a README that stops running blocks the release. Before 2026-09-09 nothing ran
the README and its first example named a column (`datetime_utc`) the release never had.

## Commands

```bash
pip install -e ".[dev]"
pytest -q                                        # pure-logic + (online) release tests, incl. every README block
mkdocs serve                                     # docs locally (pip install -e ".[docs]")
PYTHON=.venv/bin/python scripts/render_articles.sh    # re-render docs/articles/*.ipynb (public release, needs the network)
scripts/deploy_server.sh                         # upgrade the SERVER copy (see below)
```

## Releasing — the server copy is part of the release

1. Bump the version in `pyproject.toml`, `src/calcofi4py/__init__.py`, **the
   `cc.__version__  # '<ver>'` lines that open the README examples, and
   `CHANGELOG.md`** — a new `## X.Y.Z (YYYY-MM-DD)` section at the top, today's date, one
   bullet per user-facing change (see *Changelog* below). `tests/test_docs.py` fails if any
   of the four disagree — **run `pytest -q` before committing the bump**: 0.8.0 and 0.9.0
   shipped with `__version__` still `0.7.0` because nobody did. The docs Home page is the
   README itself (`hooks/readme.py`); there is no `docs/index.md` to keep in step. The site header shows the installed version automatically
   (`hooks/version.py` reads the *installed* metadata — `pip install -e .` again after a
   bump or it keeps showing the old one); nothing else is hand-maintained.
2. **Re-render the articles when their numbers should follow a release:**
   `PYTHON=.venv/bin/python scripts/render_articles.sh`. It executes `articles/*.qmd` against
   the public release (no account), so the version each article prints is the one being
   released. Commit `docs/articles/*.ipynb` together with the bump. If it fails part-way,
   `git checkout -- docs/articles`: jupytext overwrites the committed notebook before
   nbconvert executes it.
3. Push to `main` → `.github/workflows/docs.yml` redeploys the docs; `test.yml` runs. Then
   **tag it**: `git tag -a vX.Y.Z -m "calcofi4py X.Y.Z — …" && git push origin vX.Y.Z` — users pin
   with `@vX.Y.Z`, and `scripts/deploy_server.sh vX.Y.Z` takes a tag. (Tags start at v0.3.5;
   earlier versions are reachable only by commit SHA.)
4. **Deploy to the server, every time: `scripts/deploy_server.sh vX.Y.Z`.** Not optional,
   not "only if code changed", and not something to ask about or leave as a follow-up — a
   bump is not finished until the script has printed `server calcofi4py X.Y.Z`. People run the
   examples in RStudio's Python console on rstudio.calcofi.io, whose
   reticulate interpreter is the rstudio container's `/opt/venv`. That copy is baked into
   the image only at build time (`CalCOFI/server` `rstudio/Dockerfile`), so after a bump it
   is stale until this script runs, and the `cc.__version__` the examples quote is wrong
   there (2026-08-21: a README example called a function the server's older copy lacked).
   Docs-only bumps deploy too — the version the site quotes and the version on the server must agree.
5. Tell whoever is mid-session to *Session → Restart R*: reticulate embeds Python once per
   R session, so `exit` + re-`import` still returns the already-loaded module.

**Run the whole checklist yourself, without asking.** `.claude/settings.json` allowlists every
command in it (`scripts/deploy_server.sh`, `scripts/render_articles.sh`, `ssh calcofi`, git
add/commit/tag/push, pytest, `mkdocs build`, `pip install -e`) so nothing prompts; when a script
or command is added to the flow, add its rule there in the same change.

**Upgrading a git install**: `pip install 'calcofi4py[viz]'` on an existing install is a no-op
("Requirement already satisfied" — not on PyPI). Re-running the git URL with `--upgrade` is what
moves people forward; verified 0.3.4 → 0.3.5 in a scratch venv on 2026-08-21.

## Changelog (CHANGELOG.md is not optional) — the NEWS.md of this package

- **Every user-facing change bumps the version and gets a bullet in `CHANGELOG.md`, in
  the same commit**: new, changed or removed functions, arguments, defaults, behavior, bug
  fixes, and docs a user reads (articles, README examples). Patch for fixes/docs, minor
  for new functions. Internal churn stays out. Say what changed *for the user* and, when
  it is not obvious, why (the R `NEWS.md` voice — short narrative, not a commit-subject
  dump).
- **Headings are `## <version> (<YYYY-MM-DD>)`, newest first — the date is never omitted.**
  It is the day the version is committed. **There is no "Unreleased" section**: if it is
  on `main`, it has a version and a date (several commits may keep adding bullets under
  the same version until it is tagged). `tests/test_docs.py` fails if the newest heading
  is not `calcofi4py.__version__`, a heading lacks a date, or entries are out of order.
- The site publishes the root file as https://calcofi.io/calcofi4py/changelog/ through
  `hooks/changelog.py` — never copy it into `docs/`.
- Reconstructing a gap retroactively: `git log --format='%h %ad %s' --date=short -G '^version'
  -- pyproject.toml` lists the bump commits with their dates; summarize the commits between
  each pair (`git diff <prev>..<bump> -- src`) and keep the dates from git.

## Session notes (`.claude/calcofi4py_notes.md` is not optional either)

- **Every session ends with an entry in `.claude/calcofi4py_notes.md`** — the changelog of the
  *work*, where `CHANGELOG.md` is the changelog of the *package*. One
  `## YYYY-MM-DD — <summary title>` section per day — the title is a few words on what the
  day was about (e.g. `## 2026-08-21 — changelog, 0.3.6 release, unattended release flow`) —
  **newest first** (same shape as `CHANGELOG.md`); a session on a day that already has a
  section extends that section (and its title, if the scope grew) rather than adding a new one.
- Under the date: one `### N. "<prompt>"` per user prompt, quoted as written, with mid-turn
  messages listed beneath the prompt they interrupted; then a **Response** paragraph saying
  what was done and why, naming commits, tags, versions, scripts run, tests/builds and their
  results, what failed and how it was resolved (or why it was left), and anything handed back
  to the user. Close the day with a *Gotchas learned* list when something cost time.
- Write it before the session's last commit and commit it with that push, so the notes and
  the code travel together. Never a password, a `~/.pgpass` line, a token, or a server
  hostname that is not already in the README.

## Secrets

- **No secret in code, tests, docs, notebooks, or CI.** The package reads public Parquet over
  HTTPS and needs none; if a credential ever returns, it lives in the environment, never in
  the repo.
- Articles are *pre-rendered locally* (`scripts/render_articles.sh` → committed
  `docs/articles/*.ipynb`, published by mkdocs-jupyter with `execute: false`), so the Pages
  build never runs a query.

## Testing

Pure-logic tests always run; release tests (and every README block) need the network.
`tests/test_docs.py` keeps the PostgreSQL / CTD QA/QC names retired (`RETIRED`).

## Plotly / MapLibre gotchas (cost a full day)

- `cc_station_map()`: **one** `markers+text` scattermap trace with **string** labels.
  Integer `text` serializes as a binary typed array the symbol layer treats as icon names
  ("Image -15 could not be loaded") and drops the trace; a separate `mode="text"` trace
  never gets its symbol layer in plotly 3.7, so the labels silently vanish.
- `kaleido` and `Plotly.toImage` both fail on scattermap ("Map error"). For a static
  export capture the MapLibre canvas in a `render` event (`m.once('render', …);
  m.triggerRepaint()`) in a *fresh* browser tab.
- Screenshots of WebGL maps are unreliable in both directions; verify map rendering with
  `queryRenderedFeatures()` on the symbol layer, not by eye.
- In static docs (mkdocs-jupyter) display figures as self-contained HTML:
  `HTML(fig.to_html(include_plotlyjs="cdn", full_html=False))`.
- Articles are executed by **jupytext + nbconvert**, not `quarto render --to ipynb`: Quarto
  passes outputs through pandoc, which truncates pandas' `<div><style>…<table>` to `</div>`
  (every DataFrame vanished). DuckDB draws an ipywidgets progress bar per query in Jupyter —
  `SET enable_progress_bar = false` in anything rendered to a static page.
