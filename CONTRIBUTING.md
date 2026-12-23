# Contributing

Contributions that improve genebank data validation, portability, documentation, or tests are welcome.

## Before opening a pull request

- Keep examples synthetic or explicitly public.
- Do not include confidential accession-management exports, credentials, private identifiers, or institution-restricted data.
- Add or update tests when changing validation behaviour.
- Keep validation rules explicit and explain why a record is flagged.
- Prefer small, reviewable pull requests.

## Development setup

```bash
python -m pip install -e .[dev]
pytest
```

## Proposing a new validation rule

Please describe:

1. the data-quality problem,
2. the fields involved,
3. an example of a valid and invalid record,
4. whether the rule comes from a formal standard, local business rule, or heuristic,
5. expected severity: error, warning, or information.

Formal standards should be linked to their authoritative source where possible.
