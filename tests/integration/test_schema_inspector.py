from __future__ import annotations

import pytest

from demostackkit.seeder.schema import SchemaInspector


class FakeBench:
    def __init__(self, response: dict) -> None:
        self.response = response
        self.expressions: list[str] = []

    def execute(self, python_expr: str):
        self.expressions.append(python_expr)
        return self.response


@pytest.mark.integration
def test_schema_inspector_maps_required_link_and_child_fields() -> None:
    bench = FakeBench(
        {
            "name": "Sales Order",
            "module": "Selling",
            "istable": False,
            "is_submittable": True,
            "autoname": "naming_series:",
            "fields": [
                {
                    "fieldname": "customer",
                    "label": "Customer",
                    "fieldtype": "Link",
                    "options": "Customer",
                    "required": True,
                },
                {
                    "fieldname": "items",
                    "label": "Items",
                    "fieldtype": "Table",
                    "options": "Sales Order Item",
                },
            ],
        }
    )

    schema = SchemaInspector(bench).inspect("Sales Order")

    assert schema.name == "Sales Order"
    assert schema.module == "Selling"
    assert schema.is_submittable is True
    assert schema.link_dependencies() == {
        "customer": "Customer",
        "items": "Sales Order Item",
    }
    assert schema.fields[0].required is True
    assert schema.fields[1].fieldtype == "Table"
    assert "frappe.get_meta" in bench.expressions[0]


@pytest.mark.integration
def test_schema_inspector_rejects_invalid_frappe_response() -> None:
    with pytest.raises(TypeError, match="invalid metadata"):
        SchemaInspector(FakeBench([])).inspect("Customer")


@pytest.mark.integration
def test_schema_inspector_deduplicates_bulk_requests() -> None:
    bench = FakeBench({"name": "Customer", "fields": []})
    result = SchemaInspector(bench).inspect_many(["Customer", "Customer"])
    assert list(result) == ["Customer"]
    assert len(bench.expressions) == 1
