from backend.prolog_engine import run_query


def test_aunt_relationship():
    """Verify that Nadia is Ahsan's aunt."""
    result = run_query("aunt", "Ahsan", 1)

    assert "nadia" in result


def test_father_relationship():
    """Verify that Ali is Usman's father in Khan Family."""
    result = run_query("father", "Usman", 1)

    assert "ali" in result