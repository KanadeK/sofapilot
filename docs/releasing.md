# Release process

The tag is the publication boundary. Do not tag a commit until its local gate passes and the branch CI is green.

## Preflight

1. Confirm `pyproject.toml`, `src/sofapilot/__init__.py`, `CHANGELOG.md`, and the release notes use the same version.
2. Run `uv run python scripts/check.py` from a clean checkout.
3. Review `git diff` and confirm generated examples match the current solver.
4. Push `main` and wait for both CI matrix jobs to pass.

## Publish

Create and push annotated tag `v0.1.0`. The tag workflow repeats the release gate, builds the wheel and source archive, and creates the GitHub Release from `docs/releases/v0.1.0.md`.

Verify the public repository README, license, topics, default branch, CI run, tag, release notes, and both attached distributions. Publication is incomplete until those remote surfaces are accessible without local files.

## Recovery

Do not silently replace a published tag or artifact. If the release is wrong, mark it as a pre-release or document the issue, fix forward on `main`, run the full gate again, and publish the next patch version. A repository access or CI outage pauses publication; it does not convert local green checks into a release.
