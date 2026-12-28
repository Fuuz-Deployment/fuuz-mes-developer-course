"""Write solution/import/: the reference build in the formats Fuuz's designers import.

Run:  python tools/import_files.py           # write the files
      python tools/import_files.py --check   # fail when they don't match solution/

The files under solution/ hold a header, a version and (for a flow) a compiled copy, which tools/install.py and
tools/package.py need and the designers refuse. The designers import what their own File, Export writes:

  flows/<name>.json      the Flow Designer's diagram
  screens/<Name>.json    the Screen Designer's list of components
  models/<Name>.graphql  the Schema Designer imports no model definition, so this is a mutation for the API Explorer

Fuuz makes a new flow's id from its name, so a screen or flow here names other flows by the ids a learner gets, not by the
ids the packages use.
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "solution", "import")
SUBSTITUTES = {"MesCourseControlPanelAndon"}  # made from the original with Create Substitution, never by an import
PARTS = ("solution", "solution/core-extension", "solution/traceability")


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def sources(kind):
    for part in PARTS:
        yield from sorted(glob.glob(os.path.join(ROOT, part, kind, "**", "*.json"), recursive=True))


def id_from_name(name):
    """The id Fuuz gives a new flow: 'Screen 01 - Release Work Orders' becomes screen01ReleaseWorkOrders."""
    words = re.findall(r"[A-Za-z]+|[0-9]+", name)
    return words[0].lower() + "".join(w.capitalize() for w in words[1:])


def learner_ids(text, ids):
    for old, new in ids.items():
        text = re.sub(rf"\b{old}\b", new, text)
    return text


def literal(value):
    """A JSON value as a GraphQL input literal, whose object keys have no quotes."""
    if isinstance(value, dict):
        for key in value:
            if not re.fullmatch(r"[_A-Za-z][_0-9A-Za-z]*", key):
                raise ValueError(f"{key!r} can't be a GraphQL field name")
        return "{ " + ", ".join(f"{k}: {literal(v)}" for k, v in value.items()) + " }"
    if isinstance(value, list):
        return "[" + ", ".join(literal(v) for v in value) + "]"
    return json.dumps(value)


def version_literal(version):
    definition = version["modelDefinition"]
    fields = "\n".join("            " + literal(f) for f in definition["fields"])
    rest = "\n".join(f"          {k}: {literal(v)}" for k, v in definition.items() if k != "fields")
    head = "\n".join(f"      {k}: {literal(v)}" for k, v in version.items() if k != "modelDefinition")
    return (f"  {{\n    create: {{\n{head}\n      modelDefinition: {{\n{rest}\n          fields: [\n{fields}\n          ]\n"
            "      }\n    }\n  }")


def model_file(docs):
    names = " and ".join(", ".join(d["header"]["name"] for d in docs).rsplit(", ", 1))
    it = "model" if len(docs) == 1 else "models"
    creates = ", ".join(f"{{ create: {literal(d['header'])} }}" for d in docs)
    versions = ",\n".join(version_literal(d["version"]) for d in docs)
    deploys = ", ".join(f"{{ dataModelVersionId: {json.dumps(d['version']['id'])} }}" for d in docs)
    return (f"# Creates and deploys the {names} {it}. Run it once in the API Explorer, in place of building\n"
            f"# by hand. If you already made a model with {'this' if len(docs) == 1 else 'one of these'} name{'' if len(docs) == 1 else 's'}, delete that one first.\n"
            "mutation {\n"
            f"  createDataModel(payload: [{creates}]) {{ id }}\n"
            f"  createDataModelVersion(payload: [\n{versions}\n  ]) {{ id }}\n"
            f"  deployDataModelVersion(payload: [{deploys}]) {{ id }}\n"
            "}\n")


def build():
    out, ids = {}, {}
    for path in sources("flows"):
        doc = load(path)
        header = doc["header"]
        ids[header["id"]] = id_from_name(header["name"])
        out[f"flows/{header['id']}.json"] = json.dumps(doc["version"]["diagram"], indent=2) + "\n"
    for name in [n for n in out if n.startswith("flows/")]:
        out[name] = learner_ids(out[name], ids)
    for path in sources("screens"):
        doc = load(path)
        if doc["components"][0]["name"] in SUBSTITUTES:
            continue
        out[f"screens/{doc['components'][0]['name']}.json"] = learner_ids(json.dumps(doc["components"], indent=2) + "\n", ids)
    lots = []
    for path in sources("data-models"):
        doc = load(path)
        if "traceability" in path:
            lots.append(doc)
        else:
            out[f"models/{doc['header']['name']}.graphql"] = model_file([doc])
    out["models/LotTraceability.graphql"] = model_file(lots)  # they relate to each other, so they deploy in one call
    return out


def main():
    files = build()
    have = {os.path.relpath(p, OUT).replace(os.sep, "/"): p
            for p in glob.glob(os.path.join(OUT, "**", "*.*"), recursive=True)}
    have.pop("README.md", None)
    if "--check" in sys.argv:
        stale = [n for n, text in files.items() if n not in have or open(have[n], encoding="utf-8").read() != text]
        stale += [n for n in have if n not in files]
        if stale:
            sys.exit("solution/import/ is out of date, run python tools/import_files.py: " + ", ".join(sorted(stale)))
        print(f"solution/import/: {len(files)} files match solution/")
        return
    for name in set(have) - set(files):
        os.remove(have[name])
    for name, text in files.items():
        path = os.path.join(OUT, *name.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    print(f"solution/import/: wrote {len(files)} files")


if __name__ == "__main__":
    main()
