"""Deterministic checks for external JSON data, not UI/API acceptance cases."""

import json
import os

import pytest

from utils.config import PROJECT_ROOT
from utils.data_loader import load_json


@pytest.mark.parametrize("payload", [{"name": "Muñoz"}, [{"id": 1}, {"id": 2}]])
def test_load_utf8_json(tmp_path, payload):
    source = tmp_path / "sample.json"
    source.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    assert load_json(source) == payload


def test_relative_path_uses_project_root_not_cwd(tmp_path, monkeypatch):
    source = tmp_path / "relative.json"
    source.write_text('{"value": 7}', encoding="utf-8")
    relative_path = os.path.relpath(source, PROJECT_ROOT)
    other_directory = tmp_path / "other"
    other_directory.mkdir()
    monkeypatch.chdir(other_directory)
    assert load_json(relative_path) == {"value": 7}


def test_missing_file_has_actionable_error_and_no_side_effects(tmp_path):
    source = tmp_path / "missing.json"
    before = list(tmp_path.iterdir())
    with pytest.raises(FileNotFoundError, match="missing.json"):
        load_json(source)
    assert list(tmp_path.iterdir()) == before


def test_malformed_json_has_path_and_preserves_original_error(tmp_path):
    source = tmp_path / "broken.json"
    source.write_text('{"unfinished":', encoding="utf-8")
    original = source.read_bytes()
    with pytest.raises(ValueError, match="Invalid JSON.*broken.json") as error:
        load_json(source)
    assert isinstance(error.value.__cause__, json.JSONDecodeError)
    assert source.read_bytes() == original


def test_loader_fixture_is_reusable(data_loader, tmp_path):
    source = tmp_path / "fixture.json"
    source.write_text('{"loaded": true}', encoding="utf-8")
    assert data_loader(source) == {"loaded": True}
