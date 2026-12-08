"""Tests for the starter pipeline."""

from aravali_estates.pipeline import main


def test_pipeline_returns_success(capsys):
    exit_code = main()

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "pipeline is ready" in captured.out
