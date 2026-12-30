from __future__ import annotations

import pytest

from demostackkit.seeder.dependencies import DependencyAnalyzer, DependencyCycleError
from demostackkit.seeder.schema import DocTypeSchema, FieldSchema


def schema(name: str, *links: tuple[str, str]) -> DocTypeSchema:
    return DocTypeSchema(
        name=name,
        module="Test",
        istable=False,
        is_submittable=False,
        autoname="",
        fields=tuple(
            FieldSchema(fieldname=fieldname, label=fieldname, fieldtype="Link", options=target)
            for fieldname, target in links
        ),
    )


@pytest.mark.integration
def test_dependency_analyzer_orders_link_targets_before_consumers() -> None:
    plan = DependencyAnalyzer().analyze(
        [
            schema("Sales Order", ("customer", "Customer"), ("company", "Company")),
            schema("Customer", ("territory", "Territory")),
            schema("Territory"),
            schema("Company"),
        ]
    )
    assert plan.order.index("Territory") < plan.order.index("Customer")
    assert plan.order.index("Customer") < plan.order.index("Sales Order")
    assert plan.order.index("Company") < plan.order.index("Sales Order")
    assert plan.external_dependencies["Sales Order"] == ()


@pytest.mark.integration
def test_dependency_analyzer_reports_external_dependencies() -> None:
    plan = DependencyAnalyzer().analyze([schema("Customer", ("territory", "Territory"))])
    assert plan.external_dependencies["Customer"] == ("Territory",)


@pytest.mark.integration
def test_dependency_analyzer_rejects_cycles() -> None:
    with pytest.raises(DependencyCycleError, match="cycle"):
        DependencyAnalyzer().analyze(
            [schema("A", ("b", "B")), schema("B", ("a", "A"))]
        )
