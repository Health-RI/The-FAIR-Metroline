"""Export catalogue tools as biotoolsSchema JSON for registration in bio.tools, and report what our
catalogue could add to the tools that are already registered there.

    .venv/bin/python _review/scripts/export_biotools.py            # export + live diff of existing entries
    .venv/bin/python _review/scripts/export_biotools.py --offline  # export only, no bio.tools requests

Writes _review/biotools/{clear-fit,borderline}/<id>.biotools.json (one file per tool, paste it into the
JSON tab of "Add tool" on bio.tools), _review/biotools/export-notes.md (what was dropped or needs a check
per file) and _review/biotools/existing-entries-diff.md. Nothing is sent to bio.tools: the diff only reads
public records. Move a tool between groups by editing CLEAR_FIT / BORDERLINE / NOT_EXPORTED below.
"""
import json, re, sys, urllib.request
from pathlib import Path
import yaml

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "_review/biotools"
TOOLS = yaml.safe_load(open(REPO / "_data/tools_v2.yml"))
COLLECTION = "Tools4FAIR"

CLEAR_FIT = ["castor", "mydre", "leaf", "dmponline", "art-decor", "erdri-mdr", "fair-evaluator",
             "fip-wizard", "fairassist", "sssom-toolkit", "sparnatural"]
BORDERLINE = ["openrefine", "pyshacl", "topbraid-shacl-api", "yasgui", "ardc-fair-self-assessment-tool",
              "fair-aware"]
NOT_EXPORTED = {
    "csv-on-the-web": "a W3C standard, not software. Belongs in FAIRsharing",
    "fair-data-maturity-model": "an RDA specification, not software. Belongs in FAIRsharing",
    "graphdb": "generic commercial triple store, not specific to the life sciences",
    "blazegraph": "generic triple store, development stopped",
    "virtuoso-query-editor": "generic database server and query editor, not specific to the life sciences",
    "ontotext-refine": "generic commercial data-cleaning tool, licence unconfirmed",
    "wikidata-query-builder": "a query form for Wikidata only, not life-science software",
    "aspera": "generic commercial file transfer",
    "globus": "generic research file transfer service",
    "surf-filesender": "a national SURF instance of FileSender, a service rather than software (AARNet FileSender is already in bio.tools)",
}

# ---- EDAM (term labels checked against EDAM.tsv, none obsolete) -----------------------------------
def T(n, term): return {"uri": f"http://edamontology.org/topic_{n}", "term": term}
def O(n, term): return {"uri": f"http://edamontology.org/operation_{n}", "term": term}
CLINICAL, MED_INF, MED_IMG = T("3379", "Preclinical and clinical studies"), T("3063", "Medical informatics"), T("3384", "Medical imaging")
OMICS, ONCO, RARE = T("3391", "Omics"), T("2640", "Oncology"), T("3325", "Rare diseases")
INTEGR, ONTO, DBM = T("3366", "Data integration and warehousing"), T("0089", "Ontology and terminology"), T("3489", "Database management")
GOV, QUAL, MAPPING = T("3571", "Data governance"), T("3572", "Data quality management"), T("3345", "Data identity and mapping")
DOMAIN_TOPIC = {"Clinical research": CLINICAL, "Medical imaging": MED_IMG, "Omics": OMICS, "Oncology": ONCO,
                "Patient registries & rare diseases": RARE}           # Life sciences / Cross-domain: no topic
TOPICS = {   # added to the domain topics
    "castor": [MED_INF], "mydre": [GOV, MED_INF], "leaf": [INTEGR], "dmponline": [GOV],
    "art-decor": [MED_INF, ONTO], "erdri-mdr": [DBM, MAPPING], "fair-evaluator": [QUAL], "fip-wizard": [GOV, QUAL],
    "fairassist": [QUAL], "sssom-toolkit": [ONTO, MAPPING], "sparnatural": [INTEGR, ONTO],
    "openrefine": [INTEGR, QUAL], "pyshacl": [INTEGR, ONTO], "topbraid-shacl-api": [INTEGR, ONTO],
    "yasgui": [INTEGR], "ardc-fair-self-assessment-tool": [QUAL], "fair-aware": [QUAL],
}
# Suggestions only: inputs, outputs and formats are left for the bio.tools editor.
FUNCTIONS = {
    "castor": [O("2409", "Data handling")], "mydre": [O("2409", "Data handling"), O("2945", "Analysis")],
    "leaf": [O("2409", "Data handling"), O("3434", "Conversion")], "dmponline": [O("3096", "Editing")],
    "art-decor": [O("3096", "Editing"), O("2422", "Data retrieval")],
    "erdri-mdr": [O("2421", "Database search"), O("3431", "Deposition")],
    "fair-evaluator": [O("2428", "Validation")], "fip-wizard": [O("0226", "Annotation")],
    "fairassist": [O("2421", "Database search")],
    "sssom-toolkit": [O("3282", "ID mapping"), O("0336", "Format validation"), O("3434", "Conversion"), O("3436", "Aggregation")],
    "sparnatural": [O("0224", "Query and retrieval")],
    "openrefine": [O("3435", "Standardisation and normalisation"), O("3434", "Conversion"), O("3695", "Filtering")],
    "pyshacl": [O("2428", "Validation")], "topbraid-shacl-api": [O("2428", "Validation")],
    "yasgui": [O("0224", "Query and retrieval"), O("0337", "Visualisation")],
    "ardc-fair-self-assessment-tool": [O("2428", "Validation")],
    # fair-aware tests a person's FAIR awareness, it has no data function: none suggested
}
# Developer or provider named in our own description (pending.institutes lists users, not developers)
CREDITS = {
    "castor": ("Castor", "Provider"), "mydre": ("anDREa B.V.", "Provider"),
    "leaf": ("Wageningen University & Research", "Developer"), "dmponline": ("Digital Curation Centre (DCC)", "Provider"),
    "erdri-mdr": ("European Commission Joint Research Centre", "Provider"), "fair-aware": ("DANS", "Developer"),
    "ardc-fair-self-assessment-tool": ("Australian Research Data Commons", "Developer"),
}
# Data questions found while exporting, to settle in the review workbook
CHECKS = {
    "castor": ["Description ends with a garbled sentence (\"is part of EDC tools for build speed, and studies\").",
               "The Source code link is the Castor GitHub organisation, but the product is closed source. Exported as a plain link."],
    "leaf": ["Domain is Clinical research, but LEAF collects data from lab equipment such as bioreactors. Check the domain (it sets the EDAM topic).",
             "Tool types Web application and Database portal look off for a desktop app and Python package. bio.tools would rather have Desktop application and Library."],
    "dmponline": ["The sheet DOI 10.5281/zenodo.7073740 is a Zenodo record, exported as a software DOI (otherID), not as a publication."],
    "ardc-fair-self-assessment-tool": ["Typo in the description (\"maturrity\")."],
}

TYPE_MAP = {"Registry / catalogue": "Database portal"}
TYPE_DROP = {"Self-assessment / checklist", "Standard / specification"}
BIOTOOLS_TYPES = {"Bioinformatics portal", "Command-line tool", "Database portal", "Desktop application",
                  "Mobile application", "Library", "Ontology", "Plug-in", "Script", "SPARQL endpoint", "Suite",
                  "Web application", "Web API", "Web service", "Workbench", "Workflow"}
LICENSE_MAP = {"GPL-3.0-only": "GPL-3.0", "GPL-2.0-only": "GPL-2.0", "LGPL-2.1-only": "LGPL-2.1",
               "LGPL-3.0-only": "LGPL-3.0", "AGPL-3.0-only": "AGPL-3.0"}
COST_MAP = {"Institutional licence": "Commercial", "Free and paid": "Free of charge (with restrictions)"}
DOC_KIND = {"Documentation": "User manual", "Training": "Training material", "Versions": "Release notes",
            "Templates and examples": "Other"}
LINK_KIND = {"Report an issue": "Issue tracker", "Source code": "Repository", "Link": "Other", "Other": "Other"}


def clean_description(text, notes):
    text = re.sub(r"\s+", " ", text).strip()
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text)
    kept = [s for s in sentences if "FAIR Metroline" not in s]
    if len(kept) < len(sentences):
        notes.append("Removed sentences that refer to the FAIR Metroline from the description.")
    text = " ".join(kept)
    if len(text) > 1000:                                  # bio.tools maximum
        while len(" ".join(kept)) > 1000:
            kept.pop()
        text = " ".join(kept)
        notes.append("Description shortened to its first sentences (bio.tools allows 1000 characters).")
    return text


def suggest_id(name):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("_").lower()


def norm(url):
    return url.rstrip("/").replace("http://", "https://").lower()


def to_biotools(t):
    notes = list(CHECKS.get(t["id"], []))
    e = {"name": t["name"], "biotoolsID": suggest_id(t["name"]),
         "description": clean_description(t["description"], notes), "homepage": t["links"]["homepage"]}

    types, dropped = [], []
    for ty in t["tool_type"]:
        ty = TYPE_MAP.get(ty, ty)
        if ty in BIOTOOLS_TYPES:
            types.append(ty) if ty not in types else None
        else:
            dropped.append(ty)
    e["toolType"] = types
    if dropped:
        notes.append(f"Tool types without a bio.tools equivalent left out: {', '.join(dropped)}.")

    topics = [DOMAIN_TOPIC[d] for d in t["domains"] if d in DOMAIN_TOPIC]
    for top in TOPICS.get(t["id"], []):
        if top not in topics:
            topics.append(top)
    e["topic"] = topics
    if t["id"] in FUNCTIONS:
        e["function"] = [{"operation": FUNCTIONS[t["id"]]}]
    else:
        notes.append("No EDAM operation suggested. bio.tools accepts an entry without a function, but curators may ask for one.")

    lic = [LICENSE_MAP.get(l, l) for l in t.get("license") or []]
    ok = [l for l in lic if l == "Proprietary" or re.fullmatch(r"[A-Za-z0-9.+-]+", l) and l != "unconfirmed"]
    if ok:
        e["license"] = ok[0]
    if lic and lic[:1] != ok[:1] or len(lic) > 1:
        notes.append(f"Licence in our data is {' + '.join(t['license'])}. bio.tools takes one SPDX value"
                     + (f", exported {ok[0]}." if ok else ", so none was exported."))

    e["cost"] = COST_MAP.get(t["cost"], t["cost"])
    if e["cost"] == "Commercial":
        e["accessibility"] = "Restricted access"
    elif t.get("hosted") and e["cost"] == "Free of charge":
        e["accessibility"] = "Open access"
    if t.get("maturity"):
        e["maturity"] = t["maturity"]

    docs, links, downloads, seen = [], [], [], {norm(e["homepage"])}
    def add(lst, url, **kw):
        if "health-ri.nl" in url:                         # our own support pages, not about the tool
            return
        if lst is downloads and re.fullmatch(r"https://github\.com/[^/]+/[^/]+(/tree/[^/]+)?/?", url):
            lst, kw = links, {"type": ["Repository"]}     # a bare repository is not a downloads page
            url = re.sub(r"/tree/[^/]+/?$|/$", "", url)
        if norm(url) not in seen:
            seen.add(norm(url)); lst.append({"url": url, **kw})
    if t["links"].get("docs"):
        add(docs, t["links"]["docs"], type=["General"])
    dl = t["links"].get("download")
    for d in ([{"url": dl}] if isinstance(dl, str) else dl or []):
        add(downloads, d["url"], type="Software package" if "pypi.org" in d["url"] else "Downloads page")
    ids = t.get("ids") or {}
    code_open = "Open source" in (t.get("code_availability") or [])
    if ids.get("github"):
        add(links, f"https://github.com/{ids['github']}", type=["Repository"])
    for o in t["links"].get("other", []):
        kind, url = o["kind"], o["url"]
        if kind in DOC_KIND:
            add(docs, url, type=[DOC_KIND[kind]])
        elif kind == "Download":
            add(downloads, url, type="Downloads page")
        elif kind == "Source code" and not code_open:
            add(links, url, type=["Other"])
        else:
            add(links, url, type=[LINK_KIND.get(kind, "Other")])
    if ids.get("rsd"):
        add(links, f"https://research-software-directory.org/software/{ids['rsd']}", type=["Software catalogue"])
    for key, val in (("documentation", docs), ("download", downloads), ("link", links)):
        if val:
            e[key] = val

    pub_doi = ids.get("doi")
    sw_doi = ids.get("software_doi")
    if pub_doi and pub_doi.lower().startswith("10.5281/zenodo"):
        sw_doi, pub_doi = sw_doi or pub_doi, None
    if pub_doi:
        e["publication"] = [{"doi": pub_doi, "type": ["Primary"]}]
    if sw_doi:
        e["otherID"] = [{"type": "doi", "value": sw_doi}]
    if t["id"] in CREDITS:
        name, role = CREDITS[t["id"]]
        e["credit"] = [{"name": name, "typeEntity": "Institute", "typeRole": [role]}]
    e["collectionID"] = [COLLECTION]
    return e, notes


def export():
    by_id = {t["id"]: t for t in TOOLS}
    missing = [i for i in CLEAR_FIT + BORDERLINE + list(NOT_EXPORTED) if i not in by_id]
    if missing:
        sys.exit(f"Not in tools_v2.yml: {missing}")
    lines = ["# Export notes", "", "Generated by `_review/scripts/export_biotools.py`. Check these points before "
             "pasting a file into bio.tools. Fix data questions in the review workbook, then re-run the export.", ""]
    for group, ids in (("clear-fit", CLEAR_FIT), ("borderline", BORDERLINE)):
        folder = OUT / group
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob("*.biotools.json"):
            old.unlink()
        lines += [f"## {group}", ""]
        for i in ids:
            entry, notes = to_biotools(by_id[i])
            (folder / f"{i}.biotools.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n")
            lines.append(f"### {by_id[i]['name']} (`{group}/{i}.biotools.json`)")
            lines.append("")
            lines += [f"- {n}" for n in notes] or ["- Nothing to check beyond the EDAM curation."]
            lines.append("")
    (OUT / "export-notes.md").write_text("\n".join(lines))
    print(f"Wrote {len(CLEAR_FIT)} clear-fit and {len(BORDERLINE)} borderline files to {OUT}")


# ---- diff against tools already in bio.tools ------------------------------------------------------
KNOWN = {   # data questions raised earlier in the catalogue review
    "cedar-workbench": "The primary publication in bio.tools is an unrelated ClinicalTrials.gov paper.",
    "redcap": "The primary publication in bio.tools is a 2018 editorial, not the 2009 REDCap paper (10.1016/j.jbi.2008.08.010).",
}

def fetch(bid):
    req = urllib.request.Request(f"https://bio.tools/api/tool/{bid}?format=json",
                                 headers={"User-Agent": "tools-catalogue-export"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def diff_existing():
    out = ["# What our catalogue could add to existing bio.tools entries", "",
           "Generated by `_review/scripts/export_biotools.py` from the live bio.tools records. Only the entry's "
           "owner or an editor can change it. Ask for edit rights on the entry page, or contact the owner.", ""]
    for t in TOOLS:
        bid = (t.get("ids") or {}).get("biotools")
        if not bid:
            continue
        live = fetch(bid)
        ours, _ = to_biotools(t)
        rows = []
        lt = set(live.get("toolType") or [])
        if set(ours["toolType"]) - lt:
            rows.append(f"Tool types: add {', '.join(sorted(set(ours['toolType']) - lt))}")
        if ours.get("license") and live.get("license") != ours["license"]:
            rows.append(f"Licence: bio.tools has {live.get('license') or 'none'}, we have {ours['license']}")
        if live.get("cost") != ours.get("cost"):
            rows.append(f"Cost: bio.tools has {live.get('cost') or 'none'}, we have {ours.get('cost')}")
        if ours.get("accessibility") and not live.get("accessibility"):
            rows.append(f"Accessibility: add {ours['accessibility']}")
        live_urls = {norm(x["url"]) for k in ("documentation", "link", "download") for x in live.get(k) or []}
        live_urls.add(norm(live.get("homepage") or ""))
        for k, label in (("documentation", "Documentation"), ("link", "Link"), ("download", "Download")):
            for x in ours.get(k, []):
                if norm(x["url"]) not in live_urls:
                    kind = x["type"] if isinstance(x["type"], str) else x["type"][0]
                    rows.append(f"{label} ({kind}): {x['url']}")
        live_dois = {(p.get("doi") or "").lower() for p in live.get("publication") or []}
        for p in ours.get("publication", []):
            if p["doi"].lower() not in live_dois:
                rows.append(f"Publication: add DOI {p['doi']}")
        live_other = {(o.get("value") or "").lower() for o in live.get("otherID") or []}
        for o in ours.get("otherID", []):
            if o["value"].lower() not in live_other:
                rows.append(f"Other ID: add software DOI {o['value']}")
        if not live.get("topic"):
            rows.append("Topics: none in bio.tools")
        if COLLECTION not in (live.get("collectionID") or []):
            rows.append(f"Collection: add {COLLECTION}")
        out += [f"## {t['name']} ([{bid}](https://bio.tools/{bid}))", ""]
        if t["id"] in KNOWN:
            out += [f"**Known issue.** {KNOWN[t['id']]}", ""]
        out += [f"- {r}" for r in rows] or ["- Nothing to add."]
        out.append("")
    (OUT / "existing-entries-diff.md").write_text("\n".join(out))
    print(f"Wrote {OUT / 'existing-entries-diff.md'}")


if __name__ == "__main__":
    export()
    if "--offline" not in sys.argv:
        diff_existing()
