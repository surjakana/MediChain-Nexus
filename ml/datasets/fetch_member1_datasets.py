"""Reproducible fetcher for Member 1 (Platform, Manufacturing & Quality) reference datasets.

Downloads compact, lightweight reference samples from official public sources and writes
provenance metadata to ml/datasets/manifest.json per Project Plan v3.0 Section 28.
Skips multi-GB bulk dumps and Member C ML datasets (such as CMU CERT).
"""

from __future__ import annotations

import hashlib
import json
import re
import ssl
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
REF_DIR = BASE_DIR / "reference"
RAW_DIR = BASE_DIR / "raw"
MANIFEST_PATH = BASE_DIR / "manifest.json"

USER_AGENT = "MediChain-Nexus-DatasetFetcher/1.0 (+https://github.com/surjakana/MediChain-Nexus)"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fetch_bytes(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    ctx = ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
        return resp.read()


def save_artifact(rel_dir: Path, filename: str, data: bytes) -> tuple[Path, str]:
    rel_dir.mkdir(parents=True, exist_ok=True)
    path = rel_dir / filename
    path.write_bytes(data)
    return path, sha256_bytes(data)


def record_entry(
    entries: list[dict],
    source_id: str,
    url: str,
    licence: str,
    file_path: Path | None,
    sha256: str | None,
    status: str,
    notes: str,
    record_count: int | None = None,
) -> None:
    entries.append(
        {
            "source_id": source_id,
            "url": url,
            "retrieval_date": datetime.now(timezone.utc).isoformat(),
            "licence": licence,
            "original_file": str(file_path.relative_to(BASE_DIR)).replace("\\", "/") if file_path else None,
            "sha256": sha256,
            "record_count": record_count,
            "status": status,
            "transformation_code": "ml/datasets/fetch_member1_datasets.py",
            "notes": notes,
        }
    )


def main() -> None:
    REF_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    entries: list[dict] = []

    # 1. openFDA NDC Directory (100-record reference sample)
    ndc_url = "https://api.fda.gov/drug/ndc.json?limit=100"
    try:
        raw = fetch_bytes(ndc_url)
        data = json.loads(raw)
        count = len(data.get("results", []))
        path, digest = save_artifact(REF_DIR, "openfda_ndc_sample_100.json", raw)
        record_entry(
            entries,
            "openfda_ndc",
            ndc_url,
            "CC0 / US Public Domain (openFDA)",
            path,
            digest,
            "downloaded",
            "100 sample NDC records for medicine-agnostic reference enrichment; NDC is not GTIN.",
            count,
        )
        print(f"[OK] openFDA NDC: {count} records")
    except Exception as exc:
        record_entry(entries, "openfda_ndc", ndc_url, "CC0 / US Public Domain (openFDA)", None, None, "failed", str(exc))
        print(f"[FAIL] openFDA NDC: {exc}")

    # 2. openFDA Drug Recall Enforcement (50-record historical sample)
    recall_url = "https://api.fda.gov/drug/enforcement.json?limit=50"
    try:
        raw = fetch_bytes(recall_url)
        data = json.loads(raw)
        count = len(data.get("results", []))
        path, digest = save_artifact(REF_DIR, "openfda_recalls_sample_50.json", raw)
        record_entry(
            entries,
            "openfda_recalls",
            recall_url,
            "CC0 / US Public Domain (openFDA)",
            path,
            digest,
            "downloaded",
            "50 historical US drug recall enforcement records.",
            count,
        )
        print(f"[OK] openFDA Recalls: {count} records")
    except Exception as exc:
        record_entry(entries, "openfda_recalls", recall_url, "CC0 / US Public Domain (openFDA)", None, None, "failed", str(exc))
        print(f"[FAIL] openFDA Recalls: {exc}")

    # 3. DailyMed Web Services (small JSON subset + up to 3 SPL XMLs)
    dm_url = "https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json?pagesize=10&page=1"
    try:
        raw = fetch_bytes(dm_url)
        data = json.loads(raw)
        spl_list = data.get("data", [])
        path, digest = save_artifact(REF_DIR, "dailymed_spl_index_10.json", raw)
        record_entry(
            entries,
            "dailymed_spl_index",
            dm_url,
            "US Public Domain (NLM DailyMed)",
            path,
            digest,
            "downloaded",
            "10 SPL label summaries (small subset instead of multi-GB bulk zip).",
            len(spl_list),
        )
        print(f"[OK] DailyMed SPL index: {len(spl_list)} entries")

        for item in spl_list[:3]:
            setid = item.get("setid")
            if not setid:
                continue
            xml_url = f"https://dailymed.nlm.nih.gov/dailymed/services/v2/spls/{setid}.xml"
            try:
                xml_raw = fetch_bytes(xml_url)
                xml_path, xml_digest = save_artifact(REF_DIR / "dailymed_spls", f"{setid}.xml", xml_raw)
                record_entry(
                    entries,
                    f"dailymed_spl_{setid}",
                    xml_url,
                    "US Public Domain (NLM DailyMed)",
                    xml_path,
                    xml_digest,
                    "downloaded",
                    f"Sample SPL XML label for {item.get('title', setid)[:80]}",
                    1,
                )
            except Exception as inner_exc:
                record_entry(entries, f"dailymed_spl_{setid}", xml_url, "US Public Domain", None, None, "failed", str(inner_exc))
    except Exception as exc:
        record_entry(entries, "dailymed_spl_index", dm_url, "US Public Domain (NLM DailyMed)", None, None, "failed", str(exc))
        print(f"[FAIL] DailyMed: {exc}")

    # 4. PubChem PUG REST properties for the 5 P0 raw materials
    compounds = ["Acetaminophen", "Microcrystalline cellulose", "Magnesium stearate", "Amoxicillin", "Ceftriaxone"]
    pubchem_results: list[dict] = []
    pubchem_ok = 0
    for name in compounds:
        q = urllib.parse.quote(name)
        pc_url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{q}/property/MolecularFormula,MolecularWeight,CanonicalSMILES,InChIKey/JSON"
        try:
            raw = fetch_bytes(pc_url)
            parsed = json.loads(raw)
            pubchem_results.append({"query_name": name, "url": pc_url, "data": parsed})
            pubchem_ok += 1
        except Exception as exc:
            pubchem_results.append({"query_name": name, "url": pc_url, "error": str(exc)})
    if pubchem_ok == 0:
        record_entry(
            entries,
            "pubchem_p0_materials",
            "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/",
            "US Public Domain (NCBI PubChem)",
            None,
            None,
            "failed",
            f"All {len(compounds)} PubChem queries failed.",
            0,
        )
        print("[FAIL] PubChem: all queries failed")
    else:
        pc_status = "downloaded" if pubchem_ok == len(compounds) else "partial"
        pc_bytes = json.dumps(pubchem_results, indent=2).encode("utf-8")
        pc_path, pc_digest = save_artifact(REF_DIR, "pubchem_p0_materials.json", pc_bytes)
        record_entry(
            entries,
            "pubchem_p0_materials",
            "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/",
            "US Public Domain (NCBI PubChem)",
            pc_path,
            pc_digest,
            pc_status,
            f"Chemical reference properties for P0 sample materials ({pubchem_ok}/{len(compounds)} succeeded).",
            pubchem_ok,
        )
        print(f"[{pc_status.upper()}] PubChem: {pubchem_ok}/{len(compounds)} queries succeeded")

    # 5. FDA GSRS / UNII public substance API sample for active ingredients
    gsrs_terms = ["ACETAMINOPHEN", "AMOXICILLIN", "CEFTRIAXONE"]
    gsrs_results: list[dict] = []
    gsrs_ok = 0
    for term in gsrs_terms:
        gsrs_url = f"https://gsrs.ncats.nih.gov/api/v1/substances/search?q={urllib.parse.quote(term)}&top=3"
        try:
            raw = fetch_bytes(gsrs_url)
            parsed = json.loads(raw)
            trimmed = [
                {
                    "uuid": s.get("uuid"),
                    "unii": s.get("approvalID"),
                    "name": s.get("_name"),
                    "substanceClass": s.get("substanceClass"),
                }
                for s in parsed.get("content", [])
            ]
            gsrs_results.append({"query": term, "url": gsrs_url, "matches": trimmed})
            gsrs_ok += 1
        except Exception as exc:
            gsrs_results.append({"query": term, "url": gsrs_url, "error": str(exc)})
    if gsrs_ok == 0:
        record_entry(
            entries,
            "fda_gsrs_unii",
            "https://gsrs.ncats.nih.gov/api/v1/substances/search",
            "US Public Domain (FDA/NCATS GSRS)",
            None,
            None,
            "failed",
            f"All {len(gsrs_terms)} FDA GSRS/UNII queries failed.",
            0,
        )
        print("[FAIL] FDA GSRS/UNII: all queries failed")
    else:
        gsrs_status = "downloaded" if gsrs_ok == len(gsrs_terms) else "partial"
        gsrs_bytes = json.dumps(gsrs_results, indent=2).encode("utf-8")
        gsrs_path, gsrs_digest = save_artifact(REF_DIR, "fda_gsrs_unii_sample.json", gsrs_bytes)
        record_entry(
            entries,
            "fda_gsrs_unii",
            "https://gsrs.ncats.nih.gov/api/v1/substances/search",
            "US Public Domain (FDA/NCATS GSRS)",
            gsrs_path,
            gsrs_digest,
            gsrs_status,
            f"UNII substance identifiers for sample active pharmaceutical ingredients ({gsrs_ok}/{len(gsrs_terms)} succeeded).",
            gsrs_ok,
        )
        print(f"[{gsrs_status.upper()}] FDA GSRS/UNII: {gsrs_ok}/{len(gsrs_terms)} queries succeeded")

    # 6. WHO Medical Product Alerts index snapshot
    who_url = "https://www.who.int/teams/regulation-prequalification/incidents-and-SF/full-list-of-who-medical-product-alerts"
    try:
        who_html = fetch_bytes(who_url)
        who_path, who_digest = save_artifact(RAW_DIR, "who_medical_product_alerts.html", who_html)
        record_entry(
            entries,
            "who_medical_product_alerts",
            who_url,
            "WHO Terms of Use (Public Reference)",
            who_path,
            who_digest,
            "downloaded",
            "HTML snapshot of WHO falsified/substandard medical product alerts list (saved in raw/).",
        )
        print(f"[OK] WHO Alerts HTML ({len(who_html)} bytes)")
    except Exception as exc:
        record_entry(entries, "who_medical_product_alerts", who_url, "WHO Terms of Use", None, None, "failed", str(exc))
        print(f"[FAIL] WHO Alerts: {exc}")

    # 7. CDSCO Latest Alerts index snapshot + up to 2 sample PDFs
    cdsco_url = "https://cdsco.gov.in/opencms/opencms/en/Latest-Alerts"
    try:
        cdsco_html = fetch_bytes(cdsco_url, timeout=45)
        cdsco_path, cdsco_digest = save_artifact(RAW_DIR, "cdsco_latest_alerts.html", cdsco_html)
        record_entry(
            entries,
            "cdsco_latest_alerts",
            cdsco_url,
            "Government of India / CDSCO Public Portal",
            cdsco_path,
            cdsco_digest,
            "downloaded",
            "HTML snapshot of CDSCO Latest Alerts portal (saved in raw/).",
        )
        text = cdsco_html.decode("utf-8", errors="ignore")
        pdf_links = re.findall(r'href=["\']([^"\']+\.pdf)["\']', text, flags=re.IGNORECASE)
        downloaded_pdfs = 0
        for link in pdf_links:
            if downloaded_pdfs >= 2:
                break
            full_pdf_url = urllib.parse.urljoin(cdsco_url, link)
            fname = Path(urllib.parse.urlparse(full_pdf_url).path).name or f"cdsco_alert_{downloaded_pdfs + 1}.pdf"
            try:
                pdf_bytes = fetch_bytes(full_pdf_url, timeout=45)
                if len(pdf_bytes) > 15 * 1024 * 1024:
                    continue
                p_path, p_digest = save_artifact(RAW_DIR / "cdsco_pdfs", fname, pdf_bytes)
                record_entry(
                    entries,
                    f"cdsco_pdf_{downloaded_pdfs + 1}",
                    full_pdf_url,
                    "Government of India / CDSCO Public Portal",
                    p_path,
                    p_digest,
                    "downloaded",
                    "Sample CDSCO NSQ/Drug Alert PDF for document extraction practice.",
                )
                downloaded_pdfs += 1
            except Exception as pdf_exc:
                record_entry(entries, f"cdsco_pdf_err_{downloaded_pdfs + 1}", full_pdf_url, "CDSCO", None, None, "failed", str(pdf_exc))
        print(f"[OK] CDSCO Latest Alerts HTML + {downloaded_pdfs} sample PDFs")
    except Exception as exc:
        record_entry(entries, "cdsco_latest_alerts", cdsco_url, "Government of India / CDSCO", None, None, "failed", str(exc))
        print(f"[FAIL] CDSCO Alerts: {exc}")

    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "scope": "Member 1 (Member A) lightweight reference datasets",
        "sources": entries,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Manifest written to {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
