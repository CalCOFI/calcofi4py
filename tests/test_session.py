"""cc_session_info() reports what produced a result."""


def test_session_info_reports_packages_and_repo():
    from calcofi4py import cc_session_info

    txt = cc_session_info(repos={"self": (".", None)})
    assert "python" in txt and "calcofi4py" in txt
    assert "self" in txt


def test_session_info_names_no_postgres_driver():
    from calcofi4py import cc_session_info

    assert "psycopg" not in cc_session_info()
