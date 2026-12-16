# Contributing

[← Back to the README](../../README.en.md) · [Castellano](../../CONTRIBUTING.md) · [Valencià](../va/contributing.md) · **English**

Thanks for wanting to help! If you suffer Empalme every morning, your experience already counts: an issue saying "today it sent me to E1 and the first tram left from E2" is a useful contribution.

## Before you start

- **Small changes** (typos, docs, an obvious bug): open the pull request straight away.
- **Big changes** (a new web, another data source, changing the decision logic): open an issue first to talk it over, so nobody works in vain.

## Setting up

```sh
git clone https://github.com/AIAYN-creator/E1vsE2
cd E1vsE2
python -m venv .venv
# Windows: .venv\Scripts\activate · Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
```

Before sending anything, run what CI runs:

```sh
ruff check .
ruff format .
pytest
```

More in the [development guide](development.md).

## Project rules

- **No runtime dependencies.** Python's standard library only. If you think one is needed, make the case in an issue.
- **Tests never touch the network.** Save real panel responses as fixtures in `tests/` and test against them. Metrovalencia's website can go down or change, and CI must not depend on it.
- **Respect Metrovalencia's server.** No loops that ask every second: cache responses (about 20 s is enough) and make no more requests than needed.
- **Better silent than wrong.** If the panel doesn't answer or the data doesn't add up, the tool has to say so, not give an answer that only looks right. Estimates are labelled as estimates.
- **User-facing text in Spanish** (and Valencian, if someone's up for it). Code, comments and commit messages in English.

## Pull requests

- `main` is protected: everything goes in through a pull request, with CI green and a linear history (merged by rebase or squash, never with a merge commit).
- One per change. If you fix two things, better two pull requests.
- Small commits that make sense on their own. The subject says what changes (`Area: what changed`) and the body explains why.
- If the change is visible (CLI or web), add a screenshot or the terminal output.

## Conduct

Treat others the way you'd like to be treated on the platform at 8 in the morning: patiently. Criticise code, not people.
