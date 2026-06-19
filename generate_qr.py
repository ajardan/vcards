#!/usr/bin/env python3
"""Generate a vCard QR code from a JSON contact file."""

import argparse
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


def build_vcard(contact: dict) -> str:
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
    if contact.get("photo_url"):
        lines.append(f"PHOTO;VALUE=uri:{contact['photo_url']}")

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

    contact = json.loads(config_path.read_text())
    vcard = build_vcard(contact)

    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=args.box_size,
        border=args.border,
    )
    qr.add_data(vcard)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(args.output)

    print(f"Saved QR code to {args.output}")


if __name__ == "__main__":
    main()
