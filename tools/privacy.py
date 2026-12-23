"""Prepare a public PDF from the original single-page portfolio résumé template."""

import argparse
import re
from pathlib import Path

import pymupdf as pdf
from design import OUT, RESUME

# These coordinates and separators belong to the original Canva layout.
HEADER = pdf.Rect(128, 77, 475, 86)
PUBLIC_LINE = "Nandyal, Andhra Pradesh, India  |  jayanthreddy2828@gmail.com"


def verify(data, digits, body):
    with pdf.open(stream=data, filetype="pdf") as output:
        text = output[0].get_text()
        if body not in "".join(text.split()) or PUBLIC_LINE not in text:
            raise ValueError("The résumé body or header changed unexpectedly")
        if digits in re.sub(r"\D", "", text):
            raise ValueError("Phone number remains in page text")
        for ref in range(1, output.xref_length()):
            raw = output.xref_object(ref).encode() + (output.xref_stream(ref) or b"")
            if (
                digits.encode() in raw.replace(b"\x00", b"")
                or digits.encode("utf-16-be").hex().encode() in raw.lower()
            ):
                raise ValueError("Phone number remains in a PDF object")


def redact(source):
    with pdf.open(source) as doc:
        if len(doc) != 1:
            raise ValueError("Expected the original one-page résumé")
        page = doc[0]
        header = page.get_textbox(HEADER, textpage=page.get_textpage())
        match = re.search(r"\|\+\d{2}-(\d{10})\|", header)
        if not match or "jayanthreddy2828@gmail.com" not in header:
            raise ValueError("Contact row does not match the original template")
        digits = match[1]
        before = page.get_text().partition("PROFESSIONAL SUMMARY")[2]
        if not before:
            raise ValueError("Missing professional summary")
        page.add_redact_annot(HEADER, fill=False)
        page.apply_redactions(images=0, graphics=0)
        width = pdf.get_text_length(PUBLIC_LINE, fontsize=10)
        page.insert_text(
            ((page.rect.width - width) / 2, 85.3), PUBLIC_LINE, fontsize=10
        )
        doc.del_xml_metadata()
        # Canva stores an extra copy of the contact row in an accessibility tag.
        for ref in range(1, doc.xref_length()):
            if digits in doc.xref_get_key(ref, "E")[1]:
                doc.xref_set_key(
                    ref,
                    "E",
                    pdf.get_pdf_str(PUBLIC_LINE + " linkedin.com/in/jayanthreddy2828"),
                )
        doc.set_metadata(
            {"title": "Panta Jayanth Reddy - Resume", "author": "Panta Jayanth Reddy"}
        )
        data = doc.tobytes(garbage=4, deflate=True, clean=True)
    verify(data, digits, "".join(before.split()))
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Path to the original private PDF")
    args = parser.parse_args()
    output = OUT / RESUME
    if args.source.resolve() == output.resolve():
        parser.error("Keep the original separate from the output")
    data = redact(args.source)
    OUT.mkdir(parents=True, exist_ok=True)
    output.write_bytes(data)
    print(f"Review the cleaned PDF at {output}")
