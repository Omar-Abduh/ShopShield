# Catalogue and page input test notes

Scope: the team's local Flask application. These checks use fictional product records and temporary SQLite databases. They were run through Flask's test client; no browser, Burp proxy, live deployment or naive comparison was used.

| Request or input | Result from automated check | Evidence |
| --- | --- | --- |
| Search with SQL-like text `' OR 1=1 --` | HTTP 200, no products found; the notebook is not returned. | `tests/test_unexpected_catalogue_inputs.py` |
| Search with `<script>alert(1)</script>` | HTTP 200, no products found; the raw script tag is not present in the HTML. | `tests/test_unexpected_catalogue_inputs.py` |
| Search with 1,000 characters | HTTP 200 with no products found. The application truncates search input to 100 characters. | `tests/test_unexpected_catalogue_inputs.py`, `catalogue.py` |
| Search containing `%` or `_` | These characters are treated literally in the cases tested. | `tests/test_literal_search.py` |
| Missing, nonnumeric and negative product IDs | The tested URLs return HTTP 404. | `tests/test_unexpected_catalogue_inputs.py` |
| Account page without login | The request returns HTTP 302. | `tests/test_unexpected_catalogue_inputs.py` |

These results are limited examples. The project still needs the course-required naive-versus-defended demonstrations, broader payload coverage, and the agreed red-team exercise with recorded requests and results.
