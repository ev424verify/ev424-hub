"""Regenerate public_data/{discovery.json,index.html} from the public records."""
import argparse
import hashlib
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from string import Template
from urllib.parse import unquote, urlsplit

SCRIPT_DIR = Path(__file__).resolve().parent
DIGEST = re.compile("[0-9a-f]{64}")
ENTRY_ID = re.compile(r"EV424-ENTRY-\d{6}")


def read_records(source, titles):
    public_data = source / "public_data"
    inputs = {}

    def read(relative):
        data = (public_data / relative).read_bytes()
        inputs[relative] = hashlib.sha256(data).hexdigest()
        return json.loads(data)

    toc = read("toc.json")
    catalog = read("catalog.json")["items"]
    legacy = {item["entry_id"]: item for item in catalog}
    rows = {}
    for month in toc["months"]:
        filename = f"index_{month['month']}.json"
        if month["href"].removeprefix("/public_data/") != filename:
            raise ValueError(f"Unexpected public month URL: {month['href']}")
        index = read(filename)
        for member in index.get("entries", index.get("items", [])):
            entry_id = member["entry_id"]
            if not ENTRY_ID.fullmatch(entry_id) or entry_id in rows:
                raise ValueError(f"Invalid or duplicate ID: {entry_id}")
            json_file = f"entries/{entry_id}.json"
            if member["href"].removeprefix("/public_data/") != json_file:
                raise ValueError(f"Unexpected entry URL: {entry_id}")
            entry = read(json_file)
            ledger_file = f"revalidation/{entry_id}.json"
            ledger = read(ledger_file) if (public_data / ledger_file).is_file() else None
            if entry["entry_id"] != entry_id or (ledger and ledger.get("entry_id") != entry_id):
                raise ValueError(f"Misbound source: {entry_id}")
            rows[entry_id] = project(
                entry, legacy.get(entry_id, {}), ledger, inputs[json_file],
                month["month"], titles.get(entry_id),
            )
    if set(titles) != set(rows):
        raise ValueError("Title registry and public membership disagree")
    if set(legacy) - set(rows) or len(catalog) != len(legacy):
        raise ValueError("Public catalog and monthly membership disagree")
    inputs["titles"] = hashlib.sha256(
        json.dumps(titles, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()
    revision = hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()
    return {
        "schema_version": "EV424_DISCOVERY_V1",
        "input_revision": revision,
        "count": len(rows),
        "source_toc_url": "/public_data/toc.json",
        "source_catalog_url": "/public_data/catalog.json",
        "source_catalog_sha256": inputs["catalog.json"],
        "search_rules": {
            "entry_id": "Exact full ID or a case-insensitive identifier substring in text search.",
            "sha256": "Exactly 64 hexadecimal characters. Return every matching entry and fingerprint role.",
            "text": "NFC-normalize, trim, lowercase. Match a substring of any search_terms field; return all matches in ID order.",
            "empty": "Return all public entries in ID order.",
        },
        "items": [rows[k] for k in sorted(rows)],
    }


def project(entry, legacy, ledger, entry_sha, month, title):
    entry_id = entry["entry_id"]
    identity = entry.get("identity", {})
    source_url = entry.get("url") or identity.get("source_url") or legacy.get("url")
    if source_url and urlsplit(source_url).scheme not in ("http", "https"):
        raise ValueError(f"Non-web source: {entry_id}")
    source_name = entry.get("source") or identity.get("source_name") or legacy.get("filename")
    raw_name = source_name or urlsplit(source_url or "").path
    source_leaf = urlsplit(source_url or "").path.rsplit("/", 1)[-1]
    if re.fullmatch(r"[A-Za-z0-9._~-]+:[A-Za-z0-9._~-]+[.]pdf", source_leaf):
        if source_name != source_leaf:
            raise ValueError(f"Source filename and URL disagree: {entry_id}")
        filename = source_name
    else:
        filename = unquote(urlsplit(raw_name).path.rsplit("/", 1)[-1])
    fingerprint = entry.get("fingerprint_sha256") or identity.get("fingerprint_sha256")
    issued = entry.get("issued_date") or entry.get("issued_at") or identity.get("issued_date")
    receipt_url = f"/?q={entry_id}"
    json_url = f"/public_data/entries/{entry_id}.json"
    ledger_url = f"/public_data/revalidation/{entry_id}.json" if ledger is not None else None
    if not title or title.get("fingerprint") != fingerprint or (title.get("filename") or "") != filename:
        raise ValueError(f"Missing or misbound display title: {entry_id}")
    title_en = title["title_en"]
    if not isinstance(title_en, str) or not title_en.strip() or title_en != " ".join(title_en.split()) or re.search(r"%[0-9A-Fa-f]{2}|\.pdf$", title_en, re.I):
        raise ValueError(f"Invalid display title: {entry_id}")
    if title.get("title_origin") not in {"publisher_title","recorded_pdf_title","archived_publisher_listing","descriptive_label"}:
        raise ValueError(f"Missing title provenance: {entry_id}")
    title_ko = title.get("title_ko")
    fingerprints = []

    def append(role, value, evidence_url, date=None):
        if value is None:
            return
        if not DIGEST.fullmatch(value):
            raise ValueError(f"Invalid {role} SHA-256 for {entry_id}")
        item = {"role": role, "value": value, "evidence_url": evidence_url, "date": date}
        if item not in fingerprints:
            fingerprints.append(item)

    append("issuance_pdf", fingerprint, json_url, issued)
    rep = entry.get("result_rep_sha256") or entry.get("rep_sha256") or entry.get("evidence", {}).get("receipt_rep_sha256")
    append("issuance_result", rep, json_url, issued)
    append("entry_json", entry_sha, json_url)
    catalog_rep = legacy.get("result_rep_sha256")
    if catalog_rep and catalog_rep not in (rep, entry_sha):
        append("legacy_lookup", catalog_rep, "/public_data/catalog.json")
    for event in (ledger or {}).get("events", []):
        observed = event.get("observed_sha256") or event.get("current_sha256")
        append("revalidation_pdf", observed, ledger_url, event.get("observed_at_kst"))
    terms = [entry_id, title_en, title_ko, filename, source_url, month, entry.get("source_label"), legacy.get("display_title")]
    return {
        "entry_id": entry_id, "month": month, "title_en": title_en,
        "title_ko": title_ko, "title_origin": title["title_origin"], "title_language": title.get("language", "en"),
        "title_evidence_url": title["title_evidence_url"] if title else json_url,
        "filename": filename or None, "source_url": source_url, "receipt_url": receipt_url,
        "json_url": json_url, "revalidation_url": ledger_url,
        "summary_url": "/public_data/summaries/EV424-ENTRY-000006.json" if entry_id == "EV424-ENTRY-000006" else None,
        "search_terms": list(dict.fromkeys(term for term in terms if term)),
        "fingerprints": fingerprints,
    }


def row(item):
    esc = html.escape
    entry_id = item["entry_id"]
    title_en = esc(item["title_en"])
    provenance = "Publisher title unconfirmed" if item["title_origin"] == "descriptive_label" else "Document title"
    language = esc(item["title_language"])
    source = ""
    if item["source_url"]:
        source = f'<a class="source" href="{esc(item["source_url"])}" aria-label="Official source of {title_en}">Source</a>'

    return (
        f'<li id="{entry_id}"><div><span class="id">{entry_id}</span>'
        f'<h2><span class="primary-title" lang="{language}">{title_en}</span></h2><small>{item["month"]} · {provenance}</small>'
        '<p class="match" hidden></p></div><nav aria-label="Actions for '
        f'{title_en}"><a href="{item["receipt_url"]}" aria-label="Open receipt for {title_en}">Open</a>'
        f'<a href="{item["json_url"]}" aria-label="View entry JSON for {title_en}">JSON</a>'
        f'{source}</nav></li>'
    )


class WebTitles(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.entry = None
        self.capture = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "li":
            self.entry = attrs.get("id")
        if tag == "span" and attrs.get("class") == "primary-title":
            self.rows.append([self.entry, ""])
            self.capture = True

    def handle_data(self, text):
        if self.capture:
            self.rows[-1][1] += text

    def handle_endtag(self, tag):
        if tag == "span":
            self.capture = False
        if tag == "li":
            self.entry = None


def compare_titles(web, model):
    parser = WebTitles()
    parser.feed(web)
    expected = [[item["entry_id"], item["title_en"]] for item in model["items"]]
    if parser.rows != expected:
        raise ValueError("Web and JSON record IDs or titles differ")


def build(source, destination, check_only=False):
    titles = json.loads((SCRIPT_DIR / "public_titles.json").read_text())
    discovery = read_records(source, titles)
    template = Template((SCRIPT_DIR / "public_discovery_template.html").read_text())
    rendered = template.substitute(
        revision=discovery["input_revision"], unconfirmed=sum(i["title_origin"]=="descriptive_label" for i in discovery["items"]), count=discovery["count"],
        rows="\n".join(row(item) for item in discovery["items"]),
        months=len({item["month"] for item in discovery["items"]}),
    )
    output = destination / "public_data"
    compare_titles(rendered, discovery)
    if not check_only and (output / "index.html").exists() and (output / "discovery.json").exists():
        compare_titles((output / "index.html").read_text(), json.loads((output / "discovery.json").read_text()))
    outputs = {
        output / "discovery.json": json.dumps(discovery, ensure_ascii=False, indent=2) + "\n",
        output / "index.html": rendered,
    }
    if check_only:
        stale = [str(path) for path, content in outputs.items()
                 if not path.is_file() or path.read_bytes() != content.encode("utf-8")]
        if stale:
            raise SystemExit("Public discovery refresh required: " + ", ".join(stale))
    else:
        output.mkdir(parents=True, exist_ok=True)
        for path, content in outputs.items():
            path.write_bytes(content.encode("utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SCRIPT_DIR.parent)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check", action="store_true", help="Check generated outputs without writing files")
    args = parser.parse_args()
    build(args.source, args.output or args.source, args.check)
