
from app.rag.vectorstore import build_access_filter


def test_engineering_employee_filter():
    result = build_access_filter("employee", "Engineering")

    assert result["$and"][0] == {"status": {"$eq": "indexed"}}

    visibility = result["$and"][1]["$or"]
    restricted = visibility[1]["$and"]

    assert {"visibility": {"$eq": "restricted"}} in restricted
    assert {"allowed_roles": {"$in": ["employee"]}} in restricted
    assert {"allowed_departments": {"$in": ["Engineering"]}} in restricted


def test_finance_employee_gets_department_specific_filter():
    engineering = build_access_filter("employee", "Engineering")
    finance = build_access_filter("employee", "Finance")

    assert engineering != finance
    assert {"allowed_departments": {"$in": ["Finance"]}} in (
        finance["$and"][1]["$or"][1]["$and"]
    )


def test_hr_admin_can_access_all_indexed_documents():
    result = build_access_filter("hr_admin", "HR")

    assert result == {"status": {"$eq": "indexed"}}


def test_non_indexed_documents_are_excluded():
    result = build_access_filter("employee", "Engineering")

    assert result["$and"][0] == {"status": {"$eq": "indexed"}}


def test_company_documents_are_accessible_to_employees():
    result = build_access_filter("employee", "Engineering")

    visibility = result["$and"][1]["$or"]

    assert {"visibility": {"$eq": "company"}} in visibility


def test_restricted_documents_without_user_permissions_are_denied():
    result = build_access_filter("", None)

    restricted = result["$and"][1]["$or"][1]["$and"]

    assert {"document_id": {"$eq": "__no_access__"}} in restricted
