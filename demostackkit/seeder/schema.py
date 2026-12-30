"""Read DocType metadata from a live Frappe site.

The inspector deliberately returns a serialisable, framework-neutral schema
snapshot. Dependency planning and document generation can consume this without
repeatedly reaching into Frappe's runtime objects.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Protocol


class MetadataClient(Protocol):
    """Minimal interface required from the ERPNext bench client."""

    def execute(self, python_expr: str) -> Any: ...


@dataclass(frozen=True)
class FieldSchema:
    fieldname: str
    label: str
    fieldtype: str
    options: str = ""
    required: bool = False
    read_only: bool = False
    hidden: bool = False
    unique: bool = False
    indexed: bool = False
    default: Any = None
    depends_on: str = ""
    fetch_from: str = ""
    precision: int | None = None

    @property
    def link_doctype(self) -> str | None:
        return self.options if self.fieldtype in {"Link", "Table", "Table MultiSelect"} else None


@dataclass(frozen=True)
class DocTypeSchema:
    name: str
    module: str
    istable: bool
    is_submittable: bool
    autoname: str
    fields: tuple[FieldSchema, ...] = field(default_factory=tuple)

    def fields_by_type(self, *fieldtypes: str) -> tuple[FieldSchema, ...]:
        wanted = set(fieldtypes)
        return tuple(item for item in self.fields if item.fieldtype in wanted)

    def link_dependencies(self) -> dict[str, str]:
        """Return fieldname -> target DocType for Link and child-table fields."""
        return {
            item.fieldname: item.options
            for item in self.fields
            if item.fieldtype in {"Link", "Table", "Table MultiSelect"} and item.options
        }

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class SchemaInspector:
    """Inspect installed DocTypes using Frappe's authoritative metadata API."""

    def __init__(self, client: MetadataClient) -> None:
        self.client = client

    def inspect(self, doctype: str) -> DocTypeSchema:
        if not doctype or not doctype.strip():
            raise ValueError("doctype must be a non-empty string")

        # JSON-encode the name before embedding it in the bench expression.
        import json

        name = json.dumps(doctype)
        expression = (
            "(lambda m: {"
            "'name': m.name, 'module': m.module or '', "
            "'istable': bool(m.istable), 'is_submittable': bool(m.is_submittable), "
            "'autoname': m.autoname or '', "
            "'fields': [{'fieldname': f.fieldname, 'label': f.label or f.fieldname, "
            "'fieldtype': f.fieldtype, 'options': f.options or '', "
            "'required': bool(f.reqd), 'read_only': bool(f.read_only), "
            "'hidden': bool(f.hidden), 'unique': bool(f.unique), "
            "'indexed': bool(f.search_index), 'default': f.default, "
            "'depends_on': f.depends_on or '', 'fetch_from': f.fetch_from or '', "
            "'precision': f.precision} for f in m.fields if f.fieldname]"
            "})(frappe.get_meta(" + name + "))"
        )
        raw = self.client.execute(expression)
        if not isinstance(raw, dict):
            raise TypeError(f"Frappe returned invalid metadata for {doctype!r}: {type(raw).__name__}")

        fields = tuple(
            FieldSchema(
                fieldname=str(item["fieldname"]),
                label=str(item.get("label") or item["fieldname"]),
                fieldtype=str(item.get("fieldtype") or "Data"),
                options=str(item.get("options") or ""),
                required=bool(item.get("required")),
                read_only=bool(item.get("read_only")),
                hidden=bool(item.get("hidden")),
                unique=bool(item.get("unique")),
                indexed=bool(item.get("indexed")),
                default=item.get("default"),
                depends_on=str(item.get("depends_on") or ""),
                fetch_from=str(item.get("fetch_from") or ""),
                precision=item.get("precision"),
            )
            for item in raw.get("fields", [])
        )
        return DocTypeSchema(
            name=str(raw.get("name") or doctype),
            module=str(raw.get("module") or ""),
            istable=bool(raw.get("istable")),
            is_submittable=bool(raw.get("is_submittable")),
            autoname=str(raw.get("autoname") or ""),
            fields=fields,
        )

    def inspect_many(self, doctypes: list[str]) -> dict[str, DocTypeSchema]:
        """Inspect multiple DocTypes, retaining the caller's order."""
        return {name: self.inspect(name) for name in dict.fromkeys(doctypes)}
