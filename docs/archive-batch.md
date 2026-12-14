# Batch historical ingestion
Run acquisition first, then inspect actual workbook headers and create a JSON array of mappings. Each mapping requires filename, output (unique CSV basename), sheet, header (zero-based), market_column, value_column, vintage (ISO date), source, kind, unit (decimal or percent), and optional region. Do not guess columns or dates. Example mappings in tests are synthetic, not actual archive mappings.

Run: python -m src.archive_batch mappings.json --raw data/raw --output data/research

All panels are validated in a staging directory before copying new files into the library. Existing CSVs are not overwritten. Sidecars retain source workbook hashes and missing observations. Publication is not transaction-safe against concurrent writers or filesystem failures; use a single process. No financial observations are imputed. Live archive extraction and source audit remain outstanding.
