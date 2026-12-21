# Contributing

Thanks for helping with Lebensretter! Bug reports, ideas, translations and code are all welcome.

**Never post real incident data** (places, times, patients) in issues or screenshots.

## Add a language

The settings dialogs and entity names are in `custom_components/lebensretter/translations/<language>.json`.
Copy `en.json`, translate the values and keep the keys.

## Changed app texts

The texts the integration looks for are in `custom_components/lebensretter/const.py`.

## Tests

```bash
pip install -r requirements_test.txt
pytest
```
