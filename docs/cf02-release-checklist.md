# CF02 release gates
Target branch: develop/cf02. No merge or release without user approval.

- [ ] Latest corporate finance and capital web workflows green.
- [ ] Browser acceptance: four pages, inventory, empty library, ERP coverage, Excel/PDF downloads.
- [ ] Local installation with actual country risk CSV and industry workbook.
- [ ] Independently compare historical observations with original source workbooks; provisional samples must remain labelled.
- [ ] Populate intended 2013–2026 panels or explicitly agree to a narrower release scope.
- [ ] Verify live SEC retrieval using a compliant contact header.
- [ ] Open exported workbook in Excel and verify recalculated formulas; inspect PDF pagination.
- [ ] Review dependency audit and release documentation.
- [ ] User approval before merging or tagging.

CI browser checks exercise the empty-library state on a clean checkout, not a populated historical database. Existing tests use provisional ERP samples and synthetic reference cases. Passing CI does not certify financial source accuracy.
