# Contributing

Bug reports, ideas and pull requests are welcome. For a larger change, please
[open an issue](https://github.com/nict41/esp3d-homeassistant/issues) first.

This is a fork. A fix or feature that isn't about `M73` progress or pause detection
helps more people in the
[original project](https://github.com/dbuezas/esp3d-homeassistant).

## Running the tests

The tests run the integration in Home Assistant against a pretend Marlin printer, so
you don't need a real one. They need the Python version named in the
[test workflow](.github/workflows/test.yml):

```bash
pip install -r requirements_test.txt
pytest
```

Every pull request runs them, and checks the documentation too.

## Pull requests

1. Create a branch from `main`.
2. Add or update a test for any behaviour you change.
3. Update `README.md` if an entity, the action or a requirement changes.
4. Add an entry to [CHANGELOG.md](CHANGELOG.md).

Marlin's messages vary between versions, so quote the exact lines your printer sends
when a change depends on them.

## License

By contributing you agree that your work is released under the
[Apache License 2.0](LICENSE).
