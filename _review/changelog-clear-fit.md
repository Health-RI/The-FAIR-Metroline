# Tools4FAIR – JSON update changelog

## category - clearfit

The original bio.tools JSON records were compared with the Tools4FAIR Excel workbook. The JSON metadata was updated to align with the Excel source and bio.tools validator requirements.

1. sssom-py
- Removed the EDAM topic Data management.
- Removed publication metadata not specified in Excel; retained the publication DOI.
- Added the GitHub repository link.
- Added the `doi:` prefix to the Zenodo DOI identifier.

2. ERDRI.mdr
- Removed the EDAM topics Database management and Data identity and mapping.
- Corrected the operation term from Deposition to Data deposition.
- Retained Rare diseases and Preclinical and clinical studies.

3. FAIR Evaluator
- Corrected the description typo (asseåssment → assessment).
- Removed the EDAM topic Data quality management for further discussion.
- Removed the unsupported Open access accessibility value.

4. FAIRassist
- Removed the unsupported Open access accessibility value.
- Retained Data quality management and Database search.

5. FIP Wizard
- Removed the EDAM topics Data governance and Data quality management.
- Removed the unsupported Open access accessibility value.
- Removed the unsupported Database portal tool type.

6. LEAF
- No metadata changes made to the existing JSON.
- Identified that the bio.tools ID `leaf` already exists.
- New registration was not possible because bio.tools IDs must be unique.
- Existing registration needs to be distinguished from the Tools4FAIR record. A possible alternative ID is `leaf-framework`, subject to availability and confirmation that this is a separate registration of the same software.

7. myDRE
- Corrected the operation term from Analysis to Data analysis, retaining its EDAM URI.

8. Sparnatural
- Removed the unsupported Open access accessibility value.
- Retained Data integration and warehousing and Ontology and terminology.

9. ART-DECOR
- Corrected the operation term from Editing to Data editing.
- Removed the unsupported Database portal tool type.
- Restored the EDAM topics Medical informatics and Ontology and terminology.
- Removed the unsupported Open access accessibility value.
- Adjusted the licence to a single string (GPL-3.0) to meet validator requirements.

10. DMPonline
- Removed the unsupported Open access accessibility value.
- Moved the DOI from otherID to publication, reflecting its classification in Excel.

11. Castor EDC
- Removed the unsupported Restricted access accessibility value.
- Removed the provider credit not specified in Excel.
- Changed the GitHub link type from Other to Repository.