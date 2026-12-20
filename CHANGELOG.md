# Changelog

User-facing changes per version, newest first — new, changed or removed functions,
arguments, defaults, behavior, fixes, and docs a user reads. Dates are the commit dates
on `main`. From 0.3.5 on every version is also a git tag, so it can be pinned:
`pip install "calcofi4py[viz] @ git+https://github.com/CalCOFI/calcofi4py@vX.Y.Z"`
(earlier versions only by commit SHA). `calcofi4py.__version__` tells you which one
you have. The R sibling's history is at https://calcofi.io/calcofi4r/news/.

## 0.10.0 (2026-12-19)

- **Breaking: the PostgreSQL helpers and the CTD QA/QC module are removed.** The CTD team's
  multi-user PostgreSQL working database was retired on 2026-12-19 (the team said on 2026-12-17 it
  is not needed, and it never held an accepted flag), so nothing is left for these to talk to. The
  package is now only the client for the public database releases (DuckDB over Parquet), and
  `calcofi4r` drops `cc_pg_connect()`, `cc_pg_tunnel()` and `cc_pg_attach()` in step.
  Removed (`calcofi4py/postgres.py`): `cc_pg_connect()`, `cc_pg_tunnel()`, `cc_pg_tunnel_close()`,
  `cc_pg_attach()`, `cc_pgpass_user()`, `cc_on_server()`.
  Removed (`calcofi4py/ctd.py`): `cc_ctd_casts()`, `cc_ctd_scans()`, `cc_qc_spike()`,
  `cc_qc_sensor_pair()`, `cc_qc_range()`, `cc_propose_flags()`, `cc_flags()`, `cc_withdraw_flags()`,
  `cc_bin_1m()`, `cc_station_map()`, `cc_profile_plot()`, `cc_profile_explorer()`,
  `cc_section_plot()`, `cc_flag_summary()`. Every one read or wrote the PostgreSQL `ctd` schema
  (the plot helpers took the DataFrames those functions returned), so none had a release-data use.
- Unchanged: `cc_get_db()`, `cc_query()`, `cc_list_versions()`, `cc_catalog()`, `cc_resolve_version()`,
  `release_sources()`, `catalog_views()`, `view_sql()`, `view_tables()`, `read_parquet_sql()`,
  `release_prefix()`, `qual_ok_sql()`, `QUAL_EXCLUDE`, `density_sql()`, `default_stage()`,
  `default_denominator()`, `cc_cite()`, `cc_datasets()`, `cc_dataset_page_url()`, `interpolate()`,
  `Surface`, `cc_session_info()`. The README examples run as before.
- The `psycopg` dependency is gone: `pip install calcofi4py` now needs only `duckdb`. The README's
  PostgreSQL sections, the *CTD QA/QC walkthrough* article and the PostgreSQL entries of the API
  reference are gone with the code. `cc_session_info()` no longer lists `psycopg` by default.

## 0.9.6 (2026-11-13)

- `release_sources()` reads an object path once however often a catalog lists it. Releases
  v2026.11.04 to v2026.11.09 list 24 `obs_ctd_full` paths two or three times, so a reader of that
  table got those cruises' rows two or three times. New fixture `catalog_repeated_path.json`,
  shared byte for byte with calcofi4r.

## 0.9.5 (2026-10-31)

- Works on DuckDB 2.0, which removed `fetchone()` from a relation (`con.sql(...)` / `cc_query(...)`). The
  README's one-shot example now ends in `.fetchall()`; the docstring examples of `cc_get_db()` and
  `cc_pg_attach()` use `con.execute(...).fetchone()`, which works on DuckDB 1.x and 2.0 alike. No function
  changed; code of yours that calls `.fetchone()` on a relation needs the same change.

## 0.9.4 (2026-10-02)

- New article *From a dataset page to a data frame* (`articles/find-see-pull.qmd`): from a calcofi.io dataset page to a
  DataFrame, with the bottle database (to 2021) and the CTD casts (to the present) side by side, flags and data stages
  applied, per-cast mixed-layer depth and chlorophyll, and an eight-variable wide pull; it runs on the public release
  with no account.
- `scripts/render_articles.sh` takes article paths, so one article can be re-rendered alone.

## 0.9.3 (2026-09-10)

- `cc_catalog()`: under a `CALCOFI_RELEASE_PREFIX` override a version that is not there (a pinned
  historical release, e.g. the README's `cc_get_db("v2026.08.14")`) is read from the promoted
  `ducklake/releases` prefix instead of raising 404 — the first staging run with the README gate
  failed on exactly that block.

## 0.9.2 (2026-09-09)

- `release_prefix()` is exported from the package, as 0.9.1's notes already said it was.

## 0.9.1 (2026-09-09)

- **The README's examples are tests.** The opening release example queried `s.datetime_utc`; the
  column is `sample.datetime` (UTC), and a researcher was the first to run it. `tests/test_readme.py`
  now executes every `python` block of the README — the release blocks on every push, the PostgreSQL
  blocks under `CALCOFI_PG_TEST=1` — and the database release pipeline (`CalCOFI/workflows`
  `test_release.qmd`) runs the same test against each new release before promoting it.
- `CALCOFI_RELEASE_VERSION` and `CALCOFI_RELEASE_PREFIX` environment variables redirect `"latest"`
  and the releases prefix; they exist for that pipeline (a not-yet-promoted release, a staging bucket)
  and users never set them. `release_prefix()` reports the prefix in force.
- The docs Home page is the README (`hooks/readme.py`), not a hand-kept `docs/index.md` that had
  already dropped the quality-flag example.
- `__version__` said `0.7.0` through 0.8.0 and 0.9.0 (`pyproject.toml` disagreed, and the check that
  catches it had not been run); the two headings below now carry their dates.

## 0.9.0 (2026-09-07)

- `interpolate(nmax=0)` — `nmax > 0` (the Explorer's *every site* grain uses 24) fits the `nmax` nearest points
  within `3 * mask_km` per cell instead of one global system: one small solve each, which returns the value and
  its error together; the variogram then fits on at most 2,000 points and the leave-one-out error runs on at most
  500, both drawn by `lcg_sample()`, a seeded generator shared byte-for-byte with the browser and `calcofi4r`.
  `Fit` carries `nmax`, `n_loo` and `n_fit`. Not for `"tps"`. The shared fixture gained the two local cases.

## 0.8.0 (2026-09-07)

- New `interpolate(points, method="ok", cell_deg=0.06, mask_km=60, se=True)` — the **same algorithm as
  `calcofi.io/explore`'s Contours lens** (and `calcofi4r::cc_interpolate()`), so a surface made in Python
  matches the map cell for cell: ordinary kriging with a fitted exponential variogram and the kriging SD
  as its error, inverse-distance weighting (the superseded Contour Explorer's parameters, no error), or a
  thin-plate spline with GCV smoothing and its standard error; a grid whose rows are evenly spaced in
  Web-Mercator y (`Surface.extent_3857` frames it as a raster), blank beyond `mask_km` of every point; the
  leave-one-out RMSE and the fit in `.fit`. Needs numpy (`pip install "calcofi4py[interp]"`). Pinned by the
  shared fixture `tests/fixtures/contour_fixture.json`, written by the browser's own code.

## 0.7.0 (2026-09-05)

- New `cc_datasets(version="latest", what="datasets", base_https=...)` reads a release's
  `datasets.json` (`calcofi4db::build_dataset_catalog()`, calcofi4db >= 4.1.0) into a list of
  dicts, one per record — `what="datasets"` (default, the integrated datasets), `"holdings"`
  (known but not yet in the database) or `"reference"` (cruises, stations, spatial layers).
  Raises `LookupError` naming the version when a release predates the catalog, rather than
  returning an empty list.
- New `cc_dataset_page_url(dataset_key)` — the one place a `https://calcofi.io/datasets/{key}/`
  URL is built from a key; every consumer that names a dataset should call this instead of
  hard-coding the pattern.
- `cc_cite(format="text")` gains a `Page:` line on every entry — the dataset's own catalog page,
  or `https://calcofi.io/datasets/release/` for the release citation. `format="bibtex"` /
  `"csl"` are unchanged.
- Mirrors `calcofi4r::cc_datasets()` / `cc_dataset_page_url()` (calcofi4r 1.19.0) byte-for-byte
  over the shared fixture `tests/fixtures/datasets_sample.json`.

## 0.6.0 (2026-09-03)

- `cc_get_db()` creates every **view** a release's `catalog.json` carries (`views`: name → SQL over
  `{{table}}` tokens; calcofi4db 3.31.0, pre-release plan D-S1) after the tables it reads. `obs` is
  the first: the UNION ALL over `obs_bio` + `obs_env` that reconstructs its 18 columns under their
  original names, so `FROM obs` keeps working while the observation rows ship once, as the pair. A
  deprecated table's own objects (`obs` still ships them this release) are read only when the view's
  sources are not loaded; naming a view in `tables=` pulls in the tables it reads.
- `catalog_views(catalog)`, `view_tables(sql)`, `view_sql(catalog, name, rp=None)` — the view map, a
  view's source tables, and its SQL with every token replaced by `rp(table)` (a quoted identifier by
  default, or `read_parquet(...)` for a connection without the tables).
- `release_sources()` raises a clear `KeyError` for a view (`'obs' is a view … not a table with parquet
  objects`) and returns `deprecated` / `replaced_by` / `removed_in` for a table the catalog deprecates.
- Consumers: `SELECT * FROM obs` returns the columns in `obs`'s table order (`dataset_key` third), where a
  view over the hive partitions returned it last; an ichthyoplankton row's `depth_min_m` / `depth_max_m`
  is its tow's span (482,250 rows that were NULL); `obs_bio` / `obs_env` are default tables. Fixture
  catalogs (`tests/fixtures/catalog_canonical.json`, new `catalog_view_only.json`) stay byte-identical with
  calcofi4r's and db-query's.
- **`cc_cite(x=None, version="latest", format="text", con=None, resolve=False)`** — the attribution
  contract's read side (plan 2026-09-03, WS-A2). Reads a release's `dataset` table (`citation_main`,
  `license`, `doi`, `acknowledgement` — calcofi4db ≥ 3.30.0) and its `catalog.json` `citation`, and
  formats them for a paper, a DMP or a `.bib` file: the release citation first, then one entry per
  dataset — every dataset in the release (`x=None`, alphabetical `dataset_key`), a `dataset_key`
  string, a list of them, or anything carrying a `dataset_key` column (a pandas/polars DataFrame, so
  `cc_cite(query_result)` cites exactly what a query touched). An unknown `dataset_key` raises
  `KeyError` naming it.
- `format="text"` appends a `License:` line (+ URL for a `custom` license), `DOI:` and
  `Acknowledgement:` lines to each dataset's `citation_main`; `format="bibtex"` builds one
  `@misc{...}` per entry **offline**, from the same fields — `resolve=True` is the only network
  path, fetching a DOI's own BibTeX from `doi.org` (falling back to the offline entry on failure);
  `format="csl"` returns one CSL-JSON `"dataset"` item per entry.
- A release frozen before the attribution contract carries no `catalog.json` `citation`; `cc_cite()`
  computes the same wording `calcofi4db.release_citation()` would have written, and says so on the
  result's `.source` attribute (`"release"` vs `"computed"`).
- `calcofi4py.__citation__` — the software citation (mirrors R's `citation("calcofi4r")`);
  `cc_cite()` is for the data. Mirrors `calcofi4r::cc_cite()` byte-for-byte (`tests/fixtures/cite_text.txt`
  / `cite_bibtex.txt` / `cite_csl.json`, byte-identical with `calcofi4r/tests/testthat/fixtures/cite_*`).
  New docs page: [Citing CalCOFI data](https://calcofi.io/calcofi4py/citing/).
- **A release frozen before the attribution contract cites without erroring.** `_rows()` selected
  `license_url`, `doi` and `acknowledgement` by name, so on v2026.08.25's 18-column `dataset` table
  (calcofi4db < 3.30.0) every `cc_cite()` call was a DuckDB binder error instead of a citation. It now
  reads the columns the table has (`DESCRIBE dataset`) and treats an absent one as empty — the entry
  simply has no `DOI:` / `Acknowledgement:` line (found by WS-A4; tested against a legacy-shaped
  `dataset` table, byte-identical fixtures with calcofi4r).

## 0.5.0 (2026-08-28)

- `density_sql()` — the one SQL expression deriving `density_per_10m2`, `density_per_1000m3` and
  `effort_class` from a count, its units, gear and effort (plan D8 rule 2); byte-identical to
  `calcofi4r::cc_density_sql()` (`tests/fixtures/density_sql.txt` pins it). `DENSITY_UNITS`,
  `AREAL_GEARS` are the vocabularies.
- `default_stage()` / `default_denominator()` — the picker's rule-4 defaults (most rows with effort;
  most datasets with effort, never largest-n; `per_10m2` on a tie; `raw` only when nothing has effort).

## 0.4.0 (2026-08-25)

Content-addressed releases (mirrors calcofi4r 1.11.0).

- New `release_sources(catalog, table)` and `read_parquet_sql(src)`: the one place a
  release table becomes parquet URLs. From the v2026.09 releases each table/partition is
  an immutable object under `gs://calcofi-db/ducklake/tables/{table}/{content_hash}/…`
  listed in the catalog's `objects[]`; earlier catalogs still resolve to their
  per-release `releases/{version}/parquet/…` paths, which from now on are only
  guaranteed for the promoted and consolidated versions — never build one by hand.
- `cc_get_db()` resolves tables through `release_sources()`; partitioned tables on a
  canonical release are read as an explicit https file list with
  `hive_partitioning = true` (no anonymous-S3 glob).
- Tests share `tests/fixtures/catalog_*.json` byte-for-byte with calcofi4r.
- `cc_resolve_version()` raises `RetiredVersionError` (with `.to`, the replacement) for a
  version whose parquet was removed by archive thinning (`retired` in `versions.json`).

## 0.3.7 (2026-08-24)

- New `qual_ok_sql(alias=None)` and `QUAL_EXCLUDE`: the `WHERE` predicate that drops
  suspect/bad/missing `measurement_qual` codes per dataset (bottle 8/9, CTD 8/9, DIC
  3/4/9), mirroring `calcofi4r::cc_qual_ok_sql()`.

## 0.3.6 (2026-08-21)

Docs and tooling — no API change.

- Article [CTD QA/QC, end to end](https://calcofi.io/calcofi4py/articles/ctd-qaqc/) —
  the R-vignette equivalent: casts → map → QC rules → triage → ledger → clean 1 m bins →
  a cross-store query → session info, on one cruise × one variable, read-only.
  Pre-rendered locally by someone with an account (`scripts/render_articles.sh`), so the
  site build holds no database credentials.
- This changelog, published at https://calcofi.io/calcofi4py/changelog/ straight from the
  repo-root `CHANGELOG.md` (`hooks/changelog.py`); `tests/test_docs.py` fails when the
  newest entry is not the installed version or a version heading has no date. Every
  change on `main` gets a version and a date — there is no "unreleased" section.
- The site header, page titles and every example show the documented version
  (`hooks/version.py`; `tests/test_docs.py` fails if README/docs quote a stale one).
- Install line is `calcofi4py[viz]` — every example needs pandas + plotly. How to upgrade
  (`pip install --upgrade` with the git URL; a bare `pip install 'calcofi4py[viz]'` is a
  no-op on an existing install) and how to pin (`@vX.Y.Z`).
- README *Both at once*: what the two stores are, why `cruise_key` joins them, how DuckDB
  bridges them; the broken example query (`ctd.flag` has no `study`/`cruise_key`) replaced
  by a verified flag-ledger ⋈ release-sample join.
- `scripts/deploy_server.sh` — upgrades the copy baked into rstudio.calcofi.io after a
  release (the examples are run there through reticulate).

## 0.3.5 (2026-08-21)

- New `cc_withdraw_flags(con, flag_ids, note=None, commit=True)` — the undo. The ledger
  (`ctd.flag`) is append-only: a withdrawn proposal stays in the ledger and in
  `ctd.flag_audit`. Only your own still-`proposed` flags are affected (curators may
  withdraw anyone's); accepted or rejected flags are a curator decision, left untouched
  and not counted in the returned number.
- README / docs flag example fixed. It now looks first (`assert len(hit) == 1` — an
  `INSERT … SELECT` whose `WHERE` matches nothing inserts nothing and says nothing; the
  old example flagged a depth its cast never reached), keeps the `RETURNING flag_id`
  handle, shows the ledger with `cc_flags(…, status="proposed")`, and withdraws the flag.
  Executed verbatim against the live database before publishing.
- First git tag, `v0.3.5`; `tests/test_pg_live.py` covers propose → withdraw inside a
  rolled-back transaction.

## 0.3.4 (2026-08-20)

- Flagged scans in `cc_profile_plot()` and `cc_profile_explorer()` are drawn violet
  (`#9467bd`) instead of crimson — flags should stand out, not alarm.

## 0.3.3 (2026-08-20)

- Fix `cc_station_map()`: the `cast_seq` labels are back. 0.3.2 had split markers and
  labels into two traces, and plotly 3.7 never creates the symbol layer for a text-only
  scattermap trace, so the numbers silently vanished. Back to **one** `markers+text`
  trace with **string** labels — the one configuration that renders.
- Docs site: dark by default (light one toggle away), calcofi4py logo (calcofi4r's
  navy + yellow palette), API reference grouped under section headings with short names.

## 0.3.2 (2026-08-20)

- New `cc_session_info(packages=…, repos=None, extra=None)` — the Python
  `devtools::session_info()`, as printable text for the tail of a QA/QC notebook whose
  rendered HTML is the archive of a cleaning run: Python, platform, package versions
  (`calcofi4py` first), and the last git commit touching each data-rule path you name
  (`repos={"qc_rules": (repo, "metadata/qc_rules")}`), with a dirty-tree warning so an
  uncommitted rule change cannot masquerade as a committed one.
- `cc_station_map()` gains `zoom=` (default 4.7 — the CalCOFI grid fits) and centers on
  the casts. It also moved markers and labels into separate traces, which dropped the
  labels; reverted in 0.3.3.

## 0.3.1 (2026-08-20)

- Fix `cc_station_map()` rendering an **empty map**: integer `text` serialized as
  plotly's binary typed array, which plotly.js drops for `text`; labels are now strings.
- `cc_profile_explorer()`: the cast dropdown moved top-left, out from under the modebar
  that appears on hover at the top-right (it was unclickable there); title centered.

## 0.3.0 (2026-08-20)

`cast_seq` everywhere — the cast number shared by a down/up pair (`"2607_001d"` → 1) is
now the key that cross-references every table and figure.

- `cc_ctd_casts()` and `cc_ctd_scans()` return a `cast_seq` column.
- `cc_flags()` exposes `scan_id`, so the ledger joins back to scans.
- `cc_station_map()`: one labeled marker per station occupation (the down + up pair
  collapsed to one point, downcast position preferred) labeled with its `cast_seq`;
  hover carries station, time, directions, scan counts and max depth. **Removed** the
  `color=` argument (was `"cast_dir"`).
- `cc_section_plot()`: the x axis is `cast_seq` (was a time-ordered cast index).
- New `cc_profile_explorer(scans, column="tempave", flags=None, units="", title=None,
  default="all")` — depth profiles with a dropdown per `cast_seq` ("all casts" + each
  occupation), flagged scans overlaid on the selected cast.
- New `cc_flag_summary(ledger, scans, column)` — flags rolled up per `cast_seq`, the
  triage table: `n_flags`, per-`rule_key` counts, depth and value spans,
  `pct_scans_flagged`; sorted so the casts that most need a human are on top.

## 0.2.0 (2026-08-20)

CTD QA/QC module (`calcofi4py.ctd`) against the `ctd` schema of the PostgreSQL working
database, and a new `[viz]` extra (pandas + plotly).

- Readers: `cc_ctd_casts(con, study, best_only=True)` — one row per physical cast;
  `cc_ctd_scans(con, study, columns=("tempave", "salt1", "ox1"), cast_id=None, qc=True)`
  — scan-level data from `ctd.v_scan_qc`, each column with its accepted `_qc` flag and
  `_fix` value.
- Portable QC rules returning candidate scans: `cc_qc_spike()` (deviation from the
  neighbours' midpoint *while* the neighbours agree — otherwise every thermocline
  gradient fires), `cc_qc_sensor_pair()` (primary vs secondary sensor disagreement),
  `cc_qc_range()` (outside declared physical bounds).
- The flag ledger: `cc_propose_flags()` — idempotent, a scan already carrying a
  proposed/accepted flag for that variable is skipped, so re-running a notebook does not
  stack duplicates; `cc_flags()` — the ledger joined to its scans (who proposed what,
  where, and its fate).
- Clean products: `cc_bin_1m()` — 1 m binned averages per cast from `ctd.v_scan_clean`
  (accepted fixes substituted, accepted-bad values NULLed); `write_table=` also writes
  `work.<name>` so colleagues can query it by name.
- Plotly viz: `cc_station_map()`, `cc_profile_plot()` (with `flags=` overlay),
  `cc_section_plot()`.
- Docs site at https://calcofi.io/calcofi4py/ — mkdocs-material + mkdocstrings (the
  Python pkgdown), deployed to gh-pages on every push to `main`.

## 0.1.0 (2026-08-20)

First release: the thin Python sibling of [calcofi4r](https://calcofi.io/calcofi4r) —
same verbs, same defaults, same conventions (`cc_*` names, secrets only in `~/.pgpass`,
`PGHOST`/`PGPORT`/`PGUSER` override).

- Public database releases (DuckDB over Parquet on GCS, no credentials):
  `cc_get_db(version="latest", tables=None, supplemental=False, con=None)` — a DuckDB
  connection with every release table as a view, following `catalog.json` exactly;
  `cc_query(sql, version="latest")` for one-shots; `cc_list_versions()`,
  `cc_catalog()`, `cc_resolve_version()`.
- The CTD team's PostgreSQL working database (private, over SSH):
  `cc_pg_connect(dbname="calcofi", host=None, port=None, user=None, tunnel=False)` —
  psycopg with every default resolved (`postgis` on the server, `localhost` elsewhere;
  role from `~/.pgpass`; password never passed, libpq reads it);
  `cc_pg_tunnel()` / `cc_pg_tunnel_close()` — background `ssh -N` via your
  `~/.ssh/config` alias, reused while alive, an already-occupied port is left alone
  (use `local_port=15432`); `cc_pg_attach()` — the PostgreSQL database inside a DuckDB
  connection so release Parquet and `pg.ctd.*` join in one query; `cc_pgpass_user()`,
  `cc_on_server()`.
