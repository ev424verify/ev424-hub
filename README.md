# EV424 — Reproducible Integrity Verification Infrastructure

> A claim is not evidence.
> Evidence is a reproducible verification result.

**Same bytes → same SHA-256. Reproducible.**
**No upload. No storage. No mirroring.**

EV424 is a non-custodial integrity verification infrastructure for official public-source digital artifacts.

It records whether an official digital artifact can be re-verified as the same bytes — without storing, mirroring, redistributing, or interpreting the original.

EV424 now maintains public evidence rails for both Document Passport and Video Passport v0.1, under the same constitutional boundary:

**Integrity. Reproducibility. Non-custody.**

[Live Verify](https://ev424verify.com) · [Public Evidence Index](https://ev424verify.com/public_data/) · [Video Verify](https://ev424verify.com/video/) · [Whitepaper](https://ev424verify.com/whitepaper.html) · [Legal Notice](LEGAL_NOTICE.md) · [Contact](mailto:ev424.verify@gmail.com)

## EV424 Verification Kernel

EV424 provides a public Linux Verification Kernel for reproducible byte-level verification from official public PDF sources.

### Current Public Linux Release

`EV424_PUBLIC_LINUX_DISTRIBUTION_V3.tar.gz`

**Qualified environment:** Ubuntu 24.04

### One-command Installation

```bash
/usr/bin/bash -c 'set -euo pipefail; p=$(/usr/bin/mktemp -- /tmp/ev424-install-v3.XXXXXXXXXX); trap '\''/usr/bin/rm -f -- "$p"'\'' EXIT; /usr/bin/curl --fail --location --silent --show-error --output "$p" -- https://ev424verify.pages.dev/download/ev424-install-v3; /usr/bin/printf "%s  %s\n" "874b2e03389d439621cafd1ef78d4e5198666b5b8c843dbe67b528d6c46b2f41" "$p" | /usr/bin/sha256sum --check --status; /usr/bin/chmod 0755 -- "$p"; /usr/bin/sudo -- "$p"'
```

Installer SHA-256:

`874b2e03389d439621cafd1ef78d4e5198666b5b8c843dbe67b528d6c46b2f41`

Archive SHA-256:

`0556c6360d0abadb78828101fff5f7eb7f925c1fe0b8331af211c85773d1862c`

Installation and kernel execution are separate.

A successful installation ends with:

```text
NEXT: ev424
```

For the complete qualified installation contract, see [INSTALL.md](INSTALL.md).

### Run

```bash
ev424
```

A successful startup opens the EV424 Verification Kernel:

### Kernel Startup Screen

```text
──────── ● ────────    EV424  Verification Kernel

AVAILABLE KERNEL  DOCUMENT
BUILD IDENTITY    BOUND

[1] Document Verification
[2] Evidence Review
[H] Help
[I] Build Identity
[Q] Exit

─────────────────────────────
Quick Start
Paste official PDF URL
─────────────────────────────

EV424 >
```

### Document Verification

Use the direct official PDF URL. The URL must begin with `http://` or `https://`.

Use the official PDF source, not a search result or a third-party mirror.

Example format:

`https://official-domain.example/path/document.pdf`

### Evidence Review

Review evidence from a completed verification run. The current session Evidence ID is used when available; otherwise, enter the exact Evidence ID.

### Build Identity

`[I] Build Identity` shows the installed public executable identity and the bound request-runner identity.

### Verification Boundary

EV424 verifies reproducible byte-level integrity from an official public source.

PASS does not mean the document is true, safe, legal, authentic, or endorsed.

EV424 does not interpret document meaning.

### Release Boundary

The installer documented above targets V3. Existing installations do not update automatically. Check the installed executable and request-runner identities with `[I] Build Identity`.

---

## What EV424 Is

EV424 is an independent integrity-verification infrastructure.

It records whether an official digital artifact can be re-verified as the same bytes from its official public source.

EV424 does **not** store, mirror, redistribute, or interpret the original file.

---

## Why EV424 Exists

In the AI era, documents can be generated, summarized, cited, copied, and circulated faster than humans can manually inspect them.

Before asking whether a document is true, safe, legal, or meaningful, the first integrity question is:

> Is this the same file?

EV424 closes that first integrity layer.

---

## What SHA-256 Means Here

SHA-256 is a cryptographic hash algorithm from the SHA-2 family.

In EV424, SHA-256 acts as a digital fingerprint:

- the same bytes produce the same SHA-256 hash
- even a one-bit change produces a different hash
- the hash does not prove truth
- the hash makes byte-level change detectable and re-verifiable

EV424 uses SHA-256 to turn official-source bytes into reproducible integrity receipts.

---

## Core Principles

| Principle | Meaning |
|---|---|
| **Non-Custodial** | No upload, no original-file storage, no mirroring. |
| **Deterministic** | Same official bytes produce the same SHA-256 result. |
| **Integrity-Only** | EV424 verifies sameness, not truth, safety, legality, or meaning. |
| **Re-Verifiable** | A third party can independently check the same source and hash. |
| **No-Overwrite** | Closed evidence artifacts must not be silently mutated. |

---

## How Verification Works

```text
Official public source
        ↓
Retrieved raw bytes
        ↓
SHA-256 fingerprint
        ↓
G1-G5 integrity gates
        ↓
FINAL RECEIPT
        ↓
Independent re-verification
```

| Gate | Meaning |
|---|---|
| G1 | Source accessibility |
| G2 | Byte identity over raw bytes |
| G3 | Local reproduction |
| G4 | Official re-download match |
| G5 | No-overwrite / immutability |

A PASS result requires all required gates to pass. No discretionary override is part of the verification result.

---

## Verify in 30 Seconds

1. Open a public EV424 entry.
2. Inspect the FINAL RECEIPT and the latest Revalidation status, when available.
3. Re-download the official public source.
4. Compute SHA-256.
5. Check whether the hash matches.

Historical reference with a recorded revalidation failure:

- https://ev424verify.com/?q=EV424-ENTRY-000006

Latest public document passport as of 2026-12-09 KST:

- [EV424-ENTRY-000210 — Non-rigidly rotating stationary cylindrical dust spacetimes](https://ev424verify.com/?q=EV424-ENTRY-000210)

---

## Seven-Day Revalidation

The final receipt preserves the issuance result. The Revalidation section records later source checks. An issuance PASS can appear alongside a later revalidation FAIL.

The first check becomes due seven days after issuance. Each subsequent check becomes due seven days after the latest revalidation PASS. Due checks are run in manual batches.

| Outcome | Public record |
|---|---|
| PASS | The retrieved PDF matches the issuance SHA-256. A PASS event is added and the seven-day interval starts again. |
| FAIL | The retrieved file passes PDF structure checks and its SHA-256 differs. A FAIL event closes recurring checks for that entry. A new source object or an approved reopening is required for further review. |
| HOLD | The fetch or PDF evidence is inconclusive. The public history receives no event, and the check remains eligible for a later manual batch. |

---

## QR Delivery Rail

A QR delivery rail helps third parties reproduce verification on Linux/Unix systems.

Complete verification receipts remain available through the EV424 public verification page.

---

## What PASS Means

PASS means:

- Integrity, Reproducibility, and Non-Custody were reproduced together
- the defined integrity procedure passed
- the official source bytes were hashed
- the recorded fingerprint was reproduced
- the re-download match was checked
- the receipt was closed under the EV424 procedure

If any required component fails, PASS is not granted.

PASS does **not** mean:

- the content is true
- the content is safe
- the content is legal
- EV424 endorses the issuer
- EV424 verifies author identity
- EV424 proves earliest existence time
- EV424 provides legal, medical, financial, investment, safety, or policy advice

EV424 is not a semantic judgment engine.
It is an integrity and reproducibility structure.

---

## What EV424 Does / Does Not Do

| EV424 does | EV424 does not |
|---|---|
| Verify byte-level sameness | Judge truth or falsehood |
| Publish SHA-256 fingerprints | Host original PDFs |
| Publish FINAL RECEIPTS | Mirror or redistribute originals |
| Enable independent re-verification | Interpret meaning or intent |
| Maintain public evidence indexes | Provide legal, medical, financial, or policy advice |

---

## Public Evidence Examples

### Fixed Reference Examples

| Entry | Source | Meaning |
|---|---|---|
| [EV424-ENTRY-000006](https://ev424verify.com/?q=EV424-ENTRY-000006) | NIST.SP.800-228.pdf | Issuance PASS with a later source-hash mismatch |
| [EV424-VIDEO-ENTRY-000002](https://ev424verify.com/video/?q=EV424-VIDEO-ENTRY-000002) | NIST video public projection | Video Passport v0.1 public evidence rail example |

### Latest 10 Document Passports

| Entry | Source | Meaning |
|---|---|---|
| [EV424-ENTRY-000210](https://ev424verify.com/?q=EV424-ENTRY-000210) | `2407.11695v2` | Latest document passport as of 2026-12-09 KST |
| [EV424-ENTRY-000209](https://ev424verify.com/?q=EV424-ENTRY-000209) | `2612.0001.pdf` | The Motion of a Small Charged Black Hole in Electrovacuum: A First-Order Derivation, Second-Order Structure, and an Exact-Solution Test |
| [EV424-ENTRY-000208](https://ev424verify.com/?q=EV424-ENTRY-000208) | `EV424_Riemann_Principle_20261206_EN_Public_Original.pdf` | The EV424 Riemann Principle |
| [EV424-ENTRY-000207](https://ev424verify.com/?q=EV424-ENTRY-000207) | `Leben.pdf` | Bernhard Riemann’s Lebenslauf. |
| [EV424-ENTRY-000206](https://ev424verify.com/?q=EV424-ENTRY-000206) | `SpaceX Letter to Commission SU26-22 -Final (letter only).pdf` | Special Use Authorization SU26-22 (US Hwy 191 Data Center Campus) — Response to the Attorney General's Letter of November 19, 2026 |
| [EV424-ENTRY-000205](https://ev424verify.com/?q=EV424-ENTRY-000205) | `EV424_Invariant_Subspace_Lean_Replay_EN_v1.2.pdf` | The invariant subspace problem on ℓ²: an independent Lean replay |
| [EV424-ENTRY-000204](https://ev424verify.com/?q=EV424-ENTRY-000204) | `EV424_Warren_Buffett_Memorial_EN_v1.0.pdf` | Warren Buffett Memorial EN v1.0 |
| [EV424-ENTRY-000203](https://ev424verify.com/?q=EV424-ENTRY-000203) | `EV424_Chandra_Reverification_EN_v1_1.pdf` | An algebraic quantization of gravity from the null cone — EV424 Independent Reverification |
| [EV424-ENTRY-000202](https://ev424verify.com/?q=EV424-ENTRY-000202) | `EV424_ACCOUNTING_01_Public_KO_v1.0_r2.pdf` | 삼성전자 연결현금흐름표 2025·2024년 수치 재검증 |
| [EV424-ENTRY-000201](https://ev424verify.com/?q=EV424-ENTRY-000201) | `EV424_AGENT_SCALE_01_R2_Public_EN_v1.0_Rev3.pdf` | Towards a Science of Scaling Agent Systems — Independent Verification by EV424 of Eight Reported Means Using Table 16 and Equal Model Weights |

Older document passports remain available on the [evidence website](https://ev424verify.com/) and in Git history.

---

## Why Re-Verifiable Evidence Matters Now

Digital trust is moving beyond “who said it,” “where it was stored,” or “what platform recorded it.”

In the AI era, documents, summaries, citations, reports, and copies can move faster than people can manually inspect them.

That creates a new baseline question:

> Can the official public source be independently re-verified as the same bytes?

EV424 focuses on this gap.

It does not replace signatures, storage systems, archives, blockchains, or AI provenance layers.

It closes a different layer: official-source byte identity, verified through SHA-256, FINAL RECEIPT, and independent re-verification.

---

## EV424 vs Existing Verification Models

| Verification model | Main trust center | Strong at | Remaining gap in the AI era | EV424 focus |
|---|---|---|---|---|
| E-signature | Signer / certificate | Approval, agreement workflow, signer validity | Does not directly answer whether an official public source still re-downloads as the same bytes | Official-source byte identity |
| Document storage / DMS | Repository / stored copy | Access control, retention, collaboration | Requires custody or platform trust | Non-custodial verification |
| Archive / mirror | Retained copy | Preservation of a copy | Copy retention is not the same as official-source re-verification | Link-only receipt, no mirroring |
| Blockchain anchoring | Chain record | Inclusion, anchoring, timestamp-like proof | Chain inclusion does not itself prove current official-source byte sameness | Re-download match from official source |
| Manual SHA-256 | Local file | Simple one-off fingerprint | No public receipt, index, continuity, or exact-search rail | Reproducible public receipt |
| AI provenance metadata | Origin / generation metadata | Creator or content-origin signal | Metadata can describe origin but may not close official file sameness | SHA-256 same-file evidence |
| EV424 | Official public source | Same-source byte identity, receipt, re-verification | Integrity-only by design; not a truth judgment engine | Independent non-custodial evidence rail |

EV424 asks one direct question:

> When the official public source is retrieved again, is it still the same bytes?

That question becomes more important as AI-generated summaries, citations, documents, and automated workflows scale across the digital environment.

---

## Video Passport v0.1

EV424 Video Passport extends the same verification philosophy from documents to official public video-source references.

A Video Passport does **not** host, copy, mirror, download, or redistribute the original video.

Instead, it publishes a non-custodial public projection that can include:

- provider
- official public source reference
- VIDEO_ENTRY_ID
- receipt / projection metadata
- reproducible integrity signals
- re-verification path

The purpose is not to judge whether a video is true, safe, legal, authentic, edited, or endorsed.

The purpose is to create a reproducible, non-custodial evidence rail so future observations can be compared against a closed public verification record.

Public example:

- https://ev424verify.com/video/?q=EV424-VIDEO-ENTRY-000002

---

## Public / Private Boundary

This repository is a public verification surface, not the full internal engine.

| Public surface | Private engine |
|---|---|
| Official URLs | Issuance engine |
| ENTRY_ID | Internal candidate and eligibility logic |
| SHA-256 fingerprints | Internal scripts and operational logs |
| FINAL RECEIPTS | Private SSOT |
| public_data index/catalog/toc | Optional sidecar proof layers |
| Policy / whitepaper pages | API / agent implementation |

EV424 publishes the minimum evidence needed for independent re-verification.

Internal implementation details remain private to protect the verification engine and prevent operational-surface contamination.

---

## Roadmap

| Stage | Direction |
|---|---|
| 2026 Foundation | Document Passport, Video Passport v0.1, public receipts, exact-search |
| 2027 Productization | API/SDK, enterprise verification workflow, multi-type re-verification |
| 2028 Infrastructure | Institutional integration, independent verification engine |
| Always | Non-custody, no-overwrite, reproducible evidence |

---

## Public Project Boundary

Licensed under the Apache License 2.0. See [LICENSE](LICENSE).

Repository-owned code and content are licensed under the Apache License 2.0 unless otherwise noted.

Additional notices are provided in [NOTICE](NOTICE).

EV424-specific operational, legal, and third-party document boundaries are described in [LEGAL_NOTICE.md](LEGAL_NOTICE.md).

---

## Security / Contact

For private security reporting or correction/removal requests:

- ev424.verify@gmail.com

Please include the relevant `ENTRY_ID` or 64-hex PASS hash when requesting correction or removal.

---

## Skipped Entry IDs

Some Entry IDs may appear missing due to deterministic generation rules.

- EV424-ENTRY-000014 — slot reserved, but no actual entry was materialized
- EV424-ENTRY-000015 — demo reference only, with no actual entry artifact

Entry ID continuity is not itself a validity requirement.

Validity is established by:

- SHA-256 verification
- reproducible receipts
- verification continuity

---

Accuracy(4)=Truth(2)=Life(4)
