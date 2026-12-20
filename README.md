# calcofi4py <img src="https://calcofi.io/calcofi4py/assets/logo.svg" align="right" width="130" alt="calcofi4py logo"/>

CalCOFI Python helpers — the thin sibling of [calcofi4r](https://calcofi.io/calcofi4r).
The client for the public database releases: a few verbs, no account, no credentials.

[![version](https://img.shields.io/badge/dynamic/toml?url=https%3A%2F%2Fraw.githubusercontent.com%2FCalCOFI%2Fcalcofi4py%2Fmain%2Fpyproject.toml&query=%24.project.version&label=calcofi4py&color=193E6D)](https://github.com/CalCOFI/calcofi4py/blob/main/pyproject.toml) — the version these examples were run against; `calcofi4py.__version__` tells you yours.

```bash
pip install "calcofi4py[viz] @ git+https://github.com/CalCOFI/calcofi4py"
```

`[viz]` adds pandas + plotly, which the examples below use (query results as DataFrames).
Without it you get release access only (DuckDB). The extras go *inside* the quotes with the git URL — a bare
`pip install 'calcofi4py[viz]'` only works after the package is already installed.

**Updating and pinning.** The package is not on PyPI, so `pip install 'calcofi4py[viz]'`
on an existing install just reports *Requirement already satisfied* and changes nothing.
Re-run the git URL — with `--upgrade` — to move to the latest `main`, or pin a release tag:

```bash
pip install --upgrade "calcofi4py[viz] @ git+https://github.com/CalCOFI/calcofi4py"           # latest main
pip install --upgrade "calcofi4py[viz] @ git+https://github.com/CalCOFI/calcofi4py@v0.3.6"    # a release tag
python -c "import calcofi4py as cc; print(cc.__version__)"                                    # confirm
```

In RStudio's Python console (rstudio.calcofi.io) the interpreter is embedded once per R
session: after an upgrade do *Session → Restart R*, or `import` keeps returning the old module.

**0.10.0 removed the PostgreSQL helpers and the CTD QA/QC module** (`cc_pg_*`, `cc_ctd_*`,
`cc_propose_flags()` and the rest): the CTD team's working database was retired on 2026-12-19.
Everything below is the release client and is unchanged. See the
[changelog](https://calcofi.io/calcofi4py/changelog/).

## The public database releases (no account needed)

Immutable, versioned Parquet on a public bucket; DuckDB reads only what a query
touches, straight over HTTPS.

```python
import calcofi4py as cc
cc.__version__                             # '0.10.0' — confirm before copying the examples below

con = cc.cc_get_db()                       # latest release, every table as a view
con.sql("SHOW TABLES")
df = con.sql("""
  SELECT date_trunc('year', s.datetime) AS year, count(*) AS casts   -- sample.datetime is UTC
  FROM sample s WHERE s.dataset_key = 'calcofi_ctd-cast'
  GROUP BY 1 ORDER BY 1
""").df()

cc.cc_query("SELECT count(*) FROM obs").fetchall()      # one-shot
cc.cc_get_db("v2026.08.14")                             # pin a version (reproducible)
cc.cc_get_db(supplemental=True)                         # + obs_ctd_full (216M rows), obs_mets_full
cc.cc_list_versions()[:3]

# quality flags: obs.measurement_qual is each dataset's OWN code set (bottle/CTD 8 = suspect,
# 9 = missing/bad; DIC WOCE 3/4/9). A flagged value is still a row — filter it:
con.sql(f"SELECT * FROM obs o WHERE o.measurement_type = 'oxygen_ml_l' AND {cc.qual_ok_sql('o')}")

# every bottle record: obs holds the bottle file's observations (RecInd 3 observed, 5 the CTD's
# value in place of the bottle's); obs_bottle_full adds rec_ind and the records left out of obs
# (7 interpolated to a standard depth, 4 not to be used, 6 an extra bottle at a duplicate depth),
# each with the source's own value. A 6 within 1 m of an observed bottle that agrees with it
# (within the variable's 90th percentile of such differences, neither flagged) is averaged into
# that bottle's obs value; obs_attribute marks it (bin_label 'mean_with_duplicate_bottle')
con_full = cc.cc_get_db(tables=["obs_bottle_full"])     # a supplemental table opens when named
con_full.sql("""
  SELECT rec_ind, count(*) AS n_temperatures
  FROM obs_bottle_full WHERE measurement_type = 'temperature'
  GROUP BY 1 ORDER BY 1
""").df()
```

To see what's in each table first: the [Schema explorer](https://calcofi.io/db-schema/).
More: [Data Access](https://calcofi.io/docs/data-access.html).

## Conventions inherited from calcofi4r (do not drift)

- Release access follows `catalog.json` exactly: `partitioned` tables are
  s3-glob views with `hive_partitioning`, `supplemental` tables opt-in.

## Dev

```bash
pip install -e ".[dev]"
pytest -q                       # pure-logic + (if online) release tests, including this README
```

**The examples above are tests.** `tests/test_readme.py` runs every `python` block of this
README, against the promoted release, on every push (`.github/workflows/test.yml`). The CalCOFI database
release pipeline (`CalCOFI/workflows` `test_release.qmd`) runs the same test against each new release
*before* promoting it, pointed there by `CALCOFI_RELEASE_VERSION` (and
`CALCOFI_RELEASE_PREFIX` on a staging run), so a column the release renames fails the
release, not the reader. A block that must not run under a test starts with
`# readme: skip` — none does today.
