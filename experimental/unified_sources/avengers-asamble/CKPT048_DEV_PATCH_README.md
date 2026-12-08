# Avengers Asamble v0.4.4 preflight update

Derived from the verified v0.4.3 text files; this archive contains only changed source. Publishing to the private plugin does not modify ANRE repo, answer keys or release the ANRE app.

New preflight: `skills/context-expansion-reasoning/scripts/semantic_field_alignment.py`.

Tests:

```bash
python skills/context-expansion-reasoning/scripts/semantic_field_alignment.py selftest
python skills/context-expansion-reasoning/scripts/semantic_field_alignment.py scan --archive CKPT_047_4_LOTURI_47_GRILE_2026_11_16.zip --bank ANRE_Trainer_MAPPING_FINAL_V1.csv
# expected: BLOCKED_ALIGNMENT with 35/47
python skills/context-expansion-reasoning/scripts/semantic_field_alignment.py recover --archive CKPT_047_4_LOTURI_47_GRILE_2026_11_16.zip --bank ANRE_Trainer_MAPPING_FINAL_V1.csv --out FIXED_COPY.zip
# expected: new artifact, 47/47 clean alignment only, 0 answer approvals
```

Publishing this plugin update does not authorize merging ANRE PR #7 or releasing ANRE HTML/APK; source and independent content QA gates remain mandatory.
