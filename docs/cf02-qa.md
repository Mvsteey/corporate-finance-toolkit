# CF02 QA evidence

Browser acceptance passed on d5ac850 (run 49103949850). The generated PDF and workbook were inspected. The workbook contains live formulas for summary and 48 sensitivity cells. For the exported assumptions (ERP 4.96%, beta 1.4, risk-free 4%, debt cost 5%, tax 20%, debt weight 20%), independently calculated WACC is 9.5552%, consistent with PDF 9.56%. Excel application recalculation remains untested.

The original PDF research sections exposed raw floating-point representations and nested dictionaries. The next revision formats scenario and country comparisons as tables and rounds rates. New rendering requires inspection.

The historical ERP and country catalog remain provisional until independent source verification. Historical CRP and industry beta imports are supported but datasets are not bundled.

Release requires passing CI, audit review, visual review of revised reports, and owner approval.
