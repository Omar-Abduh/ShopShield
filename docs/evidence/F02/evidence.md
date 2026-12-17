# Evidence Record — F02: Catalogue & Search

- **Evidence ID:** EV-F02-01
- **Feature ID:** F02
- **Course reference:** L06, A02, A03
- **Requirement:** List active products, search by name with literal `%`/`_` escaping and 100-char bound, show product details, and return 404 for missing, negative, out-of-range, or retired product IDs.
- **Expected behavior:** SQL-like and XSS payloads in `?q=` are treated as literal data and HTML-escaped; retired products are hidden from `/` and `/product/<id>`.
- **Actual observed behavior:** All catalogue, literal-search, bound, and XSS-escaping tests pass.
- **Implementation file:** `catalogue.py`, `templates/index.html`, `templates/product.html`
- **Implementation function:** `register_catalogue`, `index`, `product`
- **Test name:** `test_catalogue.py`, `test_literal_search.py`, `test_product_id_bounds.py`, `test_unexpected_catalogue_inputs.py`, `test_sql_comparison.py`
- **Git revision:** `d6720c93957ae7c1a005654785380c8c03d11d77` (verified on clean archive; historical baseline bf99a9d)
- **Environment:** Python 3.12.16 `.venv` and Python 3.12 Docker (`--network none`)
- **Date:** 2026-12-17
- **Sanitized screenshot or output:** `test_search_escapes_html_and_does_not_run_sql ... ok`, `test_out_of_range_product_id_is_not_found ... ok`
- **Reviewer:** Larry (Pending independent human review)
- **Status:** Automated checks passed; awaiting independent human review
- **Limitations:** Automated test-client coverage; manual browser/Burp capture pending timed exercise.
- **Follow-up owner:** Ziad (code) / Larry (review)
