# Contributing

Use the `mock` backend for offline tests. Keep `pytest -q` 100% offline with zero GPU hardware or model weights required.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install . pytest
pytest -q
```

Submit contributions under Apache-2.0.
