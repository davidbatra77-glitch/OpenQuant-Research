# Provenance and publishing checklist

The package combines newly authored research software and the user's prior project materials.

- New files: `openquant/`, `tests/`, `examples/`, `research/verify.py`, new documentation and workflow. The project owner may release these under MIT to the extent they control the rights.
- Prior materials: `indicators/MACD_V10.pine`, `indicators/MACD_V12_MTF.pine`, `research/legacy/replay.py`, `research/legacy/checks.py`, and `research/legacy/ORIGINAL_README.md`. These are copied without substantive changes from the supplied research project. No third-party rights are asserted or granted by this package. Confirm rights to these materials before publishing or relicensing; if uncertain, omit them from the public repository.
- The two aggregate CSVs are regenerated from the supplied cached inputs. The original raw historical quotes were intentionally omitted. Confirm any applicable data-derived-output rights.
- No API credentials, brokerage data or original market-price dataset is included.

The repository-level MIT license applies only to eligible new content; it is not a grant over third-party or unconfirmed legacy material. The owner should confirm and update licensing metadata for legacy material if authorized.

Before pushing: review your strategy disclosure preferences, ensure market-data terms permit the intended publication, and verify the repository contains no secret or private data.
