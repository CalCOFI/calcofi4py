"""calcofi4py — CalCOFI Python helpers, the thin sibling of calcofi4r.

The client for the public database releases (immutable Parquet on GCS, no credentials):

- ``cc_get_db()`` -> DuckDB connection with every release table as a view;
  ``cc_query(sql)`` for one-shots; ``cc_list_versions()`` / ``cc_catalog()``;
- ``release_sources()`` — a catalog entry's parquet URLs (content-addressed since v2026.09);
- ``qual_ok_sql()`` — the WHERE predicate that drops flagged (suspect/bad) values;
  ``density_sql()``, ``default_stage()``, ``default_denominator()``;
- ``cc_cite()`` — how to cite the datasets of a release; ``cc_datasets()``;
- ``interpolate()`` — a gridded surface from station values;
- ``cc_session_info()`` — what produced a result.

Docs: https://calcofi.io/calcofi4py/ and https://calcofi.io/docs/data-access.html
"""

from datetime import date as _date

from .session import cc_session_info
from .cite import cc_cite
from .catalog import cc_datasets, cc_dataset_page_url
from .interpolate import interpolate, Surface
from .release import (
    QUAL_EXCLUDE,
    RetiredVersionError,
    catalog_views,
    cc_catalog,
    cc_get_db,
    cc_list_versions,
    cc_query,
    cc_resolve_version,
    release_prefix,
    qual_ok_sql,
    density_sql,
    default_stage,
    default_denominator,
    read_parquet_sql,
    release_sources,
    view_sql,
    view_tables,
)

__all__ = [
    "interpolate",
    "Surface",
    "QUAL_EXCLUDE",
    "cc_catalog",
    "cc_cite",
    "cc_datasets",
    "cc_dataset_page_url",
    "cc_get_db",
    "cc_list_versions",
    "cc_query",
    "cc_resolve_version",
    "cc_session_info",
    "qual_ok_sql",
    "density_sql",
    "default_stage",
    "default_denominator",
    "read_parquet_sql",
    "release_sources",
    "catalog_views",
    "view_sql",
    "view_tables",
]
__version__ = "0.10.0"

# software citation (the package, not the data — cc_cite() is for the data; mirrors R's
# `citation("calcofi4r")`, which reads DESCRIPTION's Authors@R)
__citation__ = (
    f"Best, B. ({_date.today().year}). calcofi4py: CalCOFI Python helpers "
    f"(version {__version__}) [Software]. https://github.com/CalCOFI/calcofi4py"
)
