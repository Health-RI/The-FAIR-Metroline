# Registering catalogue tools in bio.tools

Generated with `_review/scripts/export_biotools.py` from `_data/tools_v2.yml`. Re-run it after a workbook import.

```
.venv/bin/python _review/scripts/export_biotools.py            # files + live diff of existing entries
.venv/bin/python _review/scripts/export_biotools.py --offline  # files only
```

On 2026-12-17, 11 catalogue tools were already in bio.tools. None of the other 27 were found there.

## What is in this folder

- `clear-fit/` holds 11 tools that are clearly life-science or clinical software. Register these first.
- `borderline/` holds 6 generic tools that are widely used in the life sciences. bio.tools has similar entries (Protégé, ROBOT, FAIR-Checker, AARNet FileSender), but curators may question them.
- `export-notes.md` lists, per file, what was dropped or needs a check before registration.
- `existing-entries-diff.md` lists what our catalogue could add to the 11 entries that already exist.

The files were validated against the official biotoolsSchema (`jsonschema/biotoolsj.json` in github.com/bio-tools/biotoolsSchema), and every EDAM term was checked against the current EDAM release.

## Not exported

| Tool | Reason |
|---|---|
| CSV on the Web | a W3C standard, not software. Belongs in FAIRsharing |
| FAIR Data Maturity Model | an RDA specification, not software. Belongs in FAIRsharing |
| GraphDB | generic commercial triple store |
| Blazegraph | generic triple store, development stopped |
| Virtuoso query editor | generic database server and query editor |
| Ontotext Refine | generic commercial data-cleaning tool, licence unconfirmed |
| Wikidata Query Builder | a query form for Wikidata only |
| Aspera, Globus | generic file transfer |
| SURF FileSender | a SURF instance of FileSender. AARNet FileSender already represents the software in bio.tools |
| ARDC FAIR Data Self-Assessment Tool | It assesses how FAIR a dataset is, but is mainly an assessment questionnaire |
| FAIR Aware | It is an awareness questionnaire, not a data-processing tool |

## How to register a tool

1. Log in at https://bio.tools and choose "Add tool". Switch to the JSON tab, paste the file content and press Validate.
2. Go through the form view.
   - `biotoolsID` is only a suggestion. bio.tools assigns the final id.
   - EDAM topics and the `function` operations are first suggestions from our domains and tool types. Add inputs, outputs and formats where you know them.
   - `collectionID` is `Tools4FAIR` on every file. The first registration creates the collection.
   - You may also want to add the ELIXIR community "Research Data Management". It is left out of the files.
3. Save. You become the owner of the entry.
4. Put the new bio.tools URL in the "new bio.tools id" column of the excel.

## Mapping notes

- Tool types "Registry / catalogue" become "Database portal". "Self-assessment / checklist" and "Standard / specification" have no bio.tools equivalent and are dropped.
- Licences go out as one SPDX value (`-only` suffixes removed). "unconfirmed" is left out.
- Cost "Institutional licence" becomes "Commercial", and "Free and paid" becomes "Free of charge (with restrictions)". Commercial tools get accessibility "Restricted access", free hosted tools "Open access".
- Sentences that mention the FAIR Metroline are removed from descriptions. Links to health-ri.nl are left out.
- `pending.institutes` is not exported, because it lists institutions that use a tool, not the ones that make it. Credits name only the developer or provider stated in our own description.
- A Zenodo DOI in the publication column is exported as a software DOI (`otherID`).
