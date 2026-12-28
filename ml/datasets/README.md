# Reference Datasets (`ml/datasets/`)

Per Final Integrated Project Plan v3.0 Section 28, public datasets enrich reference information only and never restrict medicine onboarding.

* **Script:** [fetch_member1_datasets.py](fetch_member1_datasets.py) — reproduces Member 1's lightweight reference downloads.
* **Provenance Manifest:** [manifest.json](manifest.json) — records `source_id`, `url`, `retrieval_date`, `licence`, `original_file`, `sha256`, `record_count`, and `transformation_code`.
* **`reference/`:** Compact JSON/XML samples (~435 KB total) from openFDA NDC, openFDA Recalls, DailyMed SPL, PubChem, and FDA GSRS/UNII.
* **`raw/` (git-ignored):** Larger HTML snapshots (WHO Alerts, CDSCO Latest Alerts) and sample CDSCO PDFs, downloaded locally by running `python ml/datasets/fetch_member1_datasets.py`.
