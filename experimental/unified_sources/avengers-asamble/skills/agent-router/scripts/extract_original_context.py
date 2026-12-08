#!/usr/bin/env python3
"""Extract literal adjacent paragraphs from supplied UTF-8 text, without rewriting.

Input must be a text document already legally accessible to the user; no scraping,
OCR, legal-text verification or edition identification is performed by this script.
Output remains unverified until someone compares it to the original document.
"""
import argparse
import hashlib
import json
import pathlib
import re
import sys


def extract(content, needle):
    # Preserve internal line breaks and all source punctuation/diacritics.
    text = content.replace("\r\n", "\n")
    paragraphs = [p.strip("\n") for p in re.split(r"\n(?:[ \t]*\n)+", text) if p.strip()]
    matches = [i for i,p in enumerate(paragraphs) if needle in p]
    if len(matches) != 1:
        raise ValueError(f"needle must locate exactly one paragraph, matches={len(matches)}")
    i = matches[0]
    if i == 0 or i == len(paragraphs)-1:
        raise ValueError("one complete neighboring paragraph on each side required")
    return {"before": paragraphs[i-1], "target": paragraphs[i], "after": paragraphs[i+1],
            "span_index": i, "total_paragraphs": len(paragraphs)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True, type=pathlib.Path)
    p.add_argument("--output", required=True, type=pathlib.Path)
    p.add_argument("--needle", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--edition", required=True)
    p.add_argument("--locator", required=True)
    p.add_argument("--source-url", default="")
    p.add_argument("--reproduction-rights", choices=("user_supplied","licensed_for_reproduction","public_domain_confirmed","limited_external"), required=True)
    a=p.parse_args()
    raw=a.input.read_bytes()
    data=extract(raw.decode("utf-8-sig"), a.needle)
    result={"source": {"title":a.title,"edition":a.edition,"locator":a.locator,"url":a.source_url,
                      "reproduction_rights":a.reproduction_rights,"extraction_verified":False,
                      "file_sha256": hashlib.sha256(raw).hexdigest(), **data},
            "qa_warning":"NOT YET INDEPENDENTLY COMPARED WITH ORIGINAL PAGE. extraction_verified remains false."}
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"result":"EXTRACTED_NOT_SOURCE_VERIFIED","hash":result['source']['file_sha256'],"paragraph_index":data['span_index']},ensure_ascii=False))
    return 0


if __name__=="__main__": sys.exit(main())
