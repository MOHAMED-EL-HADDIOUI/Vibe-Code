"""Keep the committed demo index pristine: API tests record queries/feedback
to data/demo/*.json at runtime — snapshot and restore those runtime logs
around every test so the suite never leaves dirty files behind."""

import os

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DEMO_DIR = os.path.join(REPO, "data", "demo")
RUNTIME_FILES = ("feedback.json", "queries.json", "collections.json")


@pytest.fixture(autouse=True)
def _restore_demo_runtime_logs():
    before: dict[str, bytes | None] = {}
    for name in RUNTIME_FILES:
        path = os.path.join(DEMO_DIR, name)
        if os.path.exists(path):
            with open(path, "rb") as fh:
                before[name] = fh.read()
        else:
            before[name] = None
    yield
    for name in RUNTIME_FILES:
        path = os.path.join(DEMO_DIR, name)
        if before[name] is None:
            if os.path.exists(path):
                os.remove(path)
        else:
            with open(path, "wb") as fh:
                fh.write(before[name])
