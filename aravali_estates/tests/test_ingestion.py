
import polars as pl
import pytest

from aravali_estates.ingestion import load_complaint_register


def test_load_csv_register(tmp_path):
    csv_file = tmp_path / "complaints.csv"
    csv_file.write_text(
        "complaint_id,zone\nC001,Zone A\nC002,Zone B\n",
        encoding="utf-8",
    )

    result = load_complaint_register(csv_file)

    assert isinstance(result, pl.DataFrame)
    assert result.height == 2
    assert result.columns == ["complaint_id", "zone"]


def test_missing_file_raises_error(tmp_path):
    missing_file = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        load_complaint_register(missing_file)


def test_unsupported_format_raises_error(tmp_path):
    text_file = tmp_path / "complaints.txt"
    text_file.write_text("sample data", encoding="utf-8")

    with pytest.raises(ValueError, match="Unsupported file format"):
        load_complaint_register(text_file)
