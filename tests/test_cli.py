from __future__ import annotations

import json

from isomap.cli import main


def test_cli_validate(capsys):
    rc = main(["validate"])
    assert rc == 0
    assert "OK:" in capsys.readouterr().out


def test_cli_lookup_json(capsys):
    rc = main(["lookup", "A.6.2.4", "--framework", "42001", "--json"])
    assert rc == 0
    data = json.loads(capsys.readouterr().out)
    assert len(data) == 1
    assert data[0]["id"] == "A.6.2.4"
    assert len(data[0]["mappings"]) >= 6


def test_cli_gaps_json(capsys):
    rc = main(["gaps", "--from", "42001", "--to", "27001", "--json"])
    assert rc == 0
    data = json.loads(capsys.readouterr().out)
    assert data["unmapped_count"] == 5


def test_cli_stats(capsys):
    rc = main(["stats"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Total controls: 309" in out
    assert "Total mappings: 460" in out


def test_cli_export_and_soa_to_files(tmp_path):
    csv_out = tmp_path / "out.csv"
    oscal_out = tmp_path / "out.oscal.json"
    soa_out = tmp_path / "soa.csv"
    assert main(["export", "--format", "csv", "--crosswalk", "iso42001_to_iso27001", "-o", str(csv_out)]) == 0
    assert main(["export", "--format", "oscal", "--crosswalk", "iso42001_to_iso27001", "-o", str(oscal_out)]) == 0
    assert main(["soa", "-o", str(soa_out)]) == 0
    assert csv_out.read_text(encoding="utf-8").startswith("crosswalk_id,")
    assert "mapping-collection" in oscal_out.read_text(encoding="utf-8")
    soa_text = soa_out.read_text(encoding="utf-8")
    assert soa_text.startswith("Field,Value\n")
    assert "\nStandard,Control ID," in soa_text


def test_cli_lookup_unknown_framework(capsys):
    rc = main(["lookup", "A.5.1", "--framework", "bogus"])
    err = capsys.readouterr().err
    assert rc == 2
    assert "Unknown framework 'bogus' for --framework" in err
    assert "Traceback" not in err


def test_cli_lookup_unknown_target(capsys):
    rc = main(["lookup", "A.5.1", "--target", "nope"])
    err = capsys.readouterr().err
    assert rc == 2
    assert "Unknown framework 'nope' for --target" in err


def test_cli_gaps_reverse_note(capsys):
    assert main(["gaps", "--from", "27001", "--to", "42001"]) == 0
    out = capsys.readouterr().out
    assert "does not make it a gap in the AIMS" in out
    assert main(["gaps", "--from", "42001", "--to", "27001"]) == 0
    out = capsys.readouterr().out
    assert "does not make it a gap in the AIMS" not in out


def test_cli_gaps_reverse_note_json(capsys):
    assert main(["gaps", "--from", "27001", "--to", "42001", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["unmapped_count"] == 55
    assert "not make it a gap in the AIMS" in data["note"]
    assert main(["gaps", "--from", "42001", "--to", "27001", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["note"] is None


def test_cli_soa_no_header(tmp_path):
    soa_out = tmp_path / "soa.csv"
    assert main(["soa", "--no-header", "-o", str(soa_out)]) == 0
    assert soa_out.read_text(encoding="utf-8").startswith("Standard,Control ID,")
