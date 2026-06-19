#!/usr/bin/env python3
"""Generate a vCard QR code from a JSON contact file."""

import argparse
import base64
import json
import sys
from pathlib import Path

import qrcode


def escape_vcard(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace(",", "\\,")
        .replace(";", "\\;")
        .replace("\n", "\\n")
    )


def fold_vcard_line(line: str, limit: int = 75) -> str:
    """Fold a long vCard line per RFC 2426 (continuation lines start with a space)."""
    if len(line) <= limit:
        return line
    parts = [line[:limit]]
    rest = line[limit:]
    while rest:
        parts.append(" " + rest[: limit - 1])
        rest = rest[limit - 1 :]
    return "\r\n".join(parts)


def build_vcard(contact: dict, project_root: Path) -> str:
    first = contact.get("first_name", "").strip()
    last = contact.get("last_name", "").strip()
    if not first and not last:
        raise ValueError("contact file must include first_name and/or last_name")

    full_name = " ".join(part for part in (first, last) if part)

    lines = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f"N:{escape_vcard(last)};{escape_vcard(first)};;;",
        f"FN:{escape_vcard(full_name)}",
    ]

    if contact.get("organization"):
        lines.append(f"ORG:{escape_vcard(contact['organization'])}")
    if contact.get("title"):
        lines.append(f"TITLE:{escape_vcard(contact['title'])}")
    if contact.get("phone"):
        lines.append(f"TEL;TYPE=CELL:{escape_vcard(contact['phone'])}")
    if contact.get("email"):
        lines.append(f"EMAIL:{escape_vcard(contact['email'])}")
    if contact.get("url"):
        lines.append(f"URL:{escape_vcard(contact['url'])}")
    if contact.get("address"):
        lines.append(f"ADR;TYPE=HOME:;;{escape_vcard(contact['address'])};;;;")
    if contact.get("photo_path"):
        photo_bytes = (project_root / contact["photo_path"]).read_bytes()
        encoded = base64.b64encode(photo_bytes).decode("ascii")
        suffix = Path(contact["photo_path"]).suffix.lstrip(".").upper()
        photo_type = "JPEG" if suffix in ("JPG", "JPEG") else suffix
        lines.append(fold_vcard_line(f"PHOTO;ENCODING=b;TYPE={photo_type}:{encoded}"))

    lines.append("END:VCARD")
    return "\r\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Generate a vCard QR code")
    parser.add_argument(
        "--config", default="contact.json", help="Path to contact JSON file"
    )
    parser.add_argument(
        "--output", default="contact_qr.png", help="Output PNG path"
    )
    parser.add_argument(
        "--vcf-output",
        default=None,
        help="Path to write the full .vcf file (with embedded photo). "
        "Defaults to cards/<first_name>.vcf when photo_path is set.",
    )
    parser.add_argument(
        "--box-size", type=int, default=10, help="QR pixel box size (default: 10)"
    )
    parser.add_argument(
        "--border", type=int, default=4, help="QR border size in boxes (default: 4)"
    )
    args = parser.parse_args()

    config_path = Path(args.config)
    if not config_path.exists():
        print(
            f"Error: '{config_path}' not found.\n"
            f"Copy contact.example.json to {config_path.name} and fill in your details.",
            file=sys.stderr,
        )
        sys.exit(1)

    project_root = config_path.resolve().parent
    contact = json.loads(config_path.read_text())
    vcard = build_vcard(contact, project_root)

    vcf_output = args.vcf_output
    if vcf_output is None and contact.get("photo_path"):
        slug = (contact.get("first_name") or "contact").strip().lower().replace(" ", "_")
        vcf_output = f"cards/{slug}.vcf"
    if vcf_output:
        vcf_path = Path(vcf_output)
        vcf_path.parent.mkdir(parents=True, exist_ok=True)
        vcf_path.write_bytes(vcard.encode("utf-8"))
        print(f"Saved vCard to {vcf_path}")

    qr_data = contact.get("card_url") or vcard

    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=args.box_size,
        border=args.border,
    )
    qr.add_data(qr_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(args.output)

    print(f"Saved QR code to {args.output}")


if __name__ == "__main__":
    main()
