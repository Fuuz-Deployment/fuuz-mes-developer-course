"""Shared helpers for Fuuz ModelDefinition package-data containers.

The shapes follow real Fuuz package exports (the MES Core package, platform 2025.11):
- every field carries metadata.mfgx with mutations, queries and where includes, plus metadata.unique;
- field metadata.mfgx is a closed schema: allowed values belong in the description, not in a field schema;
- a relation is a foreign key `xId: ID` plus `x: X` with relation.fields { from: "xId", to: "id" };
- a one-to-many list is `xs: [Child!]!` with relation.fields { from: "id", to: "<parent>Id" };
- the header id is the model name in camelCase, and version numbers are strings.
"""
import json
import os
import uuid

NS = uuid.UUID("6f1c2a4e-9b7d-4c1e-8a3f-2d5e7b9c0a11")
RETENTION_DAYS = 90


def uid(*parts):
    return str(uuid.uuid5(NS, "/".join(parts)))


def camel(name):
    return name[0].lower() + name[1:]


def mut(create=True, update=True):
    return {"create": {"include": create}, "update": {"include": update}}


def f(name, typ, desc, create="include", update=True, enum=None, **extra):
    """create: "include" (default), "required" (same as include; required-ness comes from the ! type)
    or "exclude" (set by triggers, sequences or flows, not by the create input)."""
    if enum:
        values = ", ".join(enum)
        if not all(v in desc for v in enum):
            desc = f"{desc} One of: {values}."
    md = {"mutations": mut(create != "exclude", update), "queries": {"include": True},
          "where": {"include": True}}
    md.update(extra)
    return {"name": name, "type": typ, "description": desc,
            "metadata": {"mfgx": md, "unique": name == "id"}}


def idf():
    return f("id", "ID!", "Unique identifier.", "include", False)


def relation_field(name, typ, desc, frm, to, behavior=None, update=True):
    rel = {"fields": {"from": frm, "to": to}}
    if behavior:
        rel["deletionReferenceBehavior"] = behavior
    md = {"relation": rel, "mutations": mut(True, update), "queries": {"include": True},
          "where": {"include": True}}
    return {"name": name, "type": typ, "description": desc, "metadata": {"mfgx": md, "unique": False}}


def rel(fk, target, desc, required=True, behavior="prevent", update=True):
    """Many-to-one: the foreign key and the relation that resolves it."""
    bang = "!" if required else ""
    return [
        f(fk, "ID" + bang, f"Unique identifier of the {target}.", "include", update),
        relation_field(fk[:-2], target + bang, desc, fk, "id", behavior, update),
    ]


def many(name, target, fk, desc):
    """One-to-many: the records of `target` whose `fk` points at this record's id."""
    return relation_field(name, f"[{target}!]!", desc, "id", fk)


def seq(name, seq_id, desc, key=None):
    s = {"id": seq_id}
    if key:
        s["keyField"] = key
    return {"name": name, "type": "Int!", "description": desc,
            "metadata": {"mfgx": {"sequence": s, "mutations": mut(False, False), "queries": {"include": True},
                                  "where": {"include": True}}, "unique": False}}


def container(name, collection, typ, desc, fields, module, label="name", indices=None, triggers=None,
              change_capture=False, versions=1):
    """versions: the number of the newest version; earlier versions appear in migrations, newest first."""
    mfgx = {
        "module": module,
        "exposed": True, "mutable": True,
        "mutations": {"create": True, "update": True, "del": True},
        "labelField": label,
        "customFields": {"exposed": True},
    }
    if indices:
        mfgx["indices"] = indices
    if triggers:
        mfgx["triggers"] = triggers
    if change_capture:
        mfgx["dataChangeCapture"] = {"exposed": True, "retentionDays": RETENTION_DAYS}
    hid = camel(name)
    vid = uid("model", name, f"v{versions}")
    return {
        "header": {"id": hid, "name": name, "description": desc, "dataModelKindId": "reference"},
        "version": {
            "id": vid, "number": str(versions), "dataModelId": hid, "dataModelTypeId": typ,
            "modelDefinition": {"name": name, "kind": "Reference", "description": desc,
                                "metadata": {"mfgx": mfgx, "mongo": {"collection": collection}},
                                "fields": fields},
        },
        "migration": "$",
        "migrations": [{"dataModelVersionId": uid("model", name, f"v{n}"), "dataModelVersion": {"number": str(n)},
                        "mappingExpression": "$"} for n in range(versions, 0, -1)],
    }


def write(path, doc):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(doc, fh, indent=2)
        fh.write("\n")
