from pathlib import Path

import pytest

from olist.sample import prepare_sample


@pytest.fixture
def sample_root(tmp_path):
    return prepare_sample(tmp_path, Path(__file__).resolve().parents[1])
