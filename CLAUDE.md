# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A single-script tool that turns a JSON contact file into a vCard (`.vcf`) and a QR code PNG that encodes either the vCard data directly or a URL to a hosted `.vcf`. The repo itself doubles as the hosting location: generated `.vcf` files under `cards/` are committed and pushed, then referenced via their `raw.githubusercontent.com` URL (remote is `git@github.com:ajardan/vcards.git`).

## Commands

```bash
make contact   # create .venv, install deps, run generate_qr.py with defaults
make clean     # remove contact_qr.png
```

Equivalent manual run (e.g. for custom flags):

```bash
.venv/bin/python3 generate_qr.py --config contact.json --output contact_qr.png
```

There is no test suite or linter configured.

## Setup

`contact.json` is gitignored (personal data) and must be created by copying `contact.example.json`. `generate_qr.py` exits with an error pointing to this if the config file is missing.

## Architecture

Everything lives in `generate_qr.py`:

- `build_vcard(contact, project_root)` — builds an RFC 2426 vCard string from the contact dict. Lines are escaped (`escape_vcard`) and folded at 75 chars (`fold_vcard_line`) per the spec. If `photo_path` is set, the image is read relative to `project_root` (the config file's directory, not cwd) and base64-embedded inline as a `PHOTO;ENCODING=b;TYPE=...` line — not a `PHOTO;VALUE=URI` reference, so the photo survives even if image hosting disappears.
- `main()` — loads the JSON config, builds the vCard, decides what to encode in the QR code, and writes outputs:
  - The `.vcf` is written to `--vcf-output`, or defaults to `cards/<first_name slug>.vcf` *only if* `photo_path` is set (otherwise no `.vcf` file is written).
  - The QR code encodes `card_url` if present in the config, otherwise it encodes the full vCard text directly. This is the key tradeoff: a `card_url`-based QR is small/scannable but requires the URL to stay live (i.e. the `.vcf` must be committed and pushed to this repo first); embedding the vCard directly works offline but produces a denser QR, especially with a photo.

## Working with contact data

`cards/*.vcf` and `images/*` are real, committed contact data for actual people (not test fixtures) — treat edits/deletions accordingly. New contacts follow the same pattern: drop a photo in `images/`, point `photo_path` at it in the per-person JSON config, generate, then commit the resulting `cards/<name>.vcf` and push before relying on its `card_url` in a distributed QR code.
