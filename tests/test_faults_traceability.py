import pytest

from traceability.matrix_generator import build_matrix
from traceability.uncovered_report import find_uncovered_requirements


#testam daca eliminarea unui rand de verificare duce la identificarea cerintei ca UNCOVERED
def test_missing_verification_row():
    requirements = [
        {"id": "TMR-RST-01"},
        {"id": "SKB-FUNC-01"}
    ]

    rows = [
        {"id": "TMR-VP-01", "spec_refs": ["TMR-RST-01"]},
        {"id": "SKB-VP-01", "spec_refs": ["SKB-FUNC-01"]}
    ]

    matrix = build_matrix(requirements, rows, {})

    assert find_uncovered_requirements(matrix) == []

    rows.pop() #eliminam intentionat ultimul rand de verificare

    matrix = build_matrix(requirements, rows, {})

    assert matrix["SKB-FUNC-01"]["status"] == "UNCOVERED"
    assert find_uncovered_requirements(matrix) == ["SKB-FUNC-01"]


#testam daca generatorul detecteaza o referinta catre o cerinta inexistenta
def test_unknown_requirement_reference():
    requirements = [
        {"id": "TMR-RST-01"}
    ]

    rows = [
        {"id": "TMR-VP-01", "spec_refs": ["TMR-RST-99"]}
    ]

    with pytest.raises(ValueError, match="Unknown requirement reference"):
        build_matrix(requirements, rows, {})


#testam daca generatorul respinge un waiver asociat unei cerinte inexistente
def test_unknown_waiver_requirement():
    requirements = [
        {"id": "TMR-RST-01"}
    ]

    waivers = {
        "TMR-FUNC-99": "Counter core not delivered"
    }

    with pytest.raises(ValueError, match="Unknown waiver requirement"):
        build_matrix(requirements, [], waivers)


#testam daca generatorul respinge un waiver care nu are un motiv valid
@pytest.mark.parametrize("reason", ["", "   ", None, 123])
def test_invalid_waiver_reason(reason):
    requirements = [
        {"id": "TMR-FUNC-102"}
    ]

    waivers = {
        "TMR-FUNC-102": reason
    }

    with pytest.raises(ValueError, match="Missing waiver reason"):
        build_matrix(requirements, [], waivers)


#testam daca generatorul detecteaza un waiver care nu a fost aprobat
def test_unapproved_waiver():
    requirements = [
        {"id": "TMR-RST-01"}
    ]

    rows = [
        {
            "id": "TMR-VP-01",
            "spec_refs": ["TMR-RST-01"],
            "waiver": "Verification not required"
        }
    ]

    with pytest.raises(ValueError, match="Waiver mismatch"):
        build_matrix(requirements, rows, {})


#testam daca generatorul detecteaza modificarea motivului unui waiver aprobat
def test_modified_waiver_reason():
    requirements = [
        {"id": "TMR-FUNC-102"}
    ]

    waivers = {
        "TMR-FUNC-102": "Counter core not delivered"
    }

    rows = [
        {
            "id": "TMR-VP-01",
            "spec_refs": ["TMR-FUNC-102"],
            "waiver": "Different waiver reason"
        }
    ]

    with pytest.raises(ValueError, match="Waiver mismatch"):
        build_matrix(requirements, rows, waivers)


#testam daca generatorul detecteaza lipsa unui waiver aprobat din randul de verificare
def test_missing_approved_waiver():
    requirements = [
        {"id": "TMR-FUNC-102"}
    ]

    waivers = {
        "TMR-FUNC-102": "Counter core not delivered"
    }

    rows = [
        {
            "id": "TMR-VP-01",
            "spec_refs": ["TMR-FUNC-102"],
            "waiver": None
        }
    ]

    with pytest.raises(ValueError, match="Waiver mismatch"):
        build_matrix(requirements, rows, waivers)

#verificam daca introducerea unui rand duplicat este detectata
def test_fault_duplicate_verification_row():
    requirements = [
        {"id": "REQ-01"},
        {"id": "REQ-02"}
    ]

    verification_rows = [
        {"id": "VP-01", "spec_refs": ["REQ-01"]},
        {"id": "VP-01", "spec_refs": ["REQ-02"]}
    ]

    with pytest.raises(ValueError, match="Duplicate verification row ID"):
        build_matrix(requirements, verification_rows, {})