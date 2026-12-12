import pytest

from architectures import build, render
from architectures.__main__ import main
from architectures.patterns import load_patterns

PATTERNS = load_patterns()


def test_all_patterns_are_registered():
    assert len(PATTERNS) == 12


@pytest.mark.parametrize("key", PATTERNS)
def test_pattern_metadata(key):
    p = PATTERNS[key]
    for attr in ("TITLE", "SUMMARY", "WHEN_TO_USE", "AVOID_WHEN"):
        assert getattr(p, attr).strip(), f"{key}.{attr} is empty"


@pytest.mark.parametrize("key", PATTERNS)
def test_pattern_builds_on_disk(key, tmp_path):
    tree = PATTERNS[key].structure("demo", 2)
    result = build(tmp_path, tree)
    assert (tmp_path / "demo").is_dir()
    assert result.files and all(f.exists() for f in result.files)
    assert render(tree).startswith("└── demo/")


def test_units_generate_repeated_services(tmp_path):
    build(tmp_path, PATTERNS["microservices"].structure("shop", 3))
    services = sorted(p.name for p in (tmp_path / "shop").glob("service_*"))
    assert services == ["service_1", "service_2", "service_3"]


def test_existing_files_are_not_overwritten(tmp_path):
    tree = {"demo": ["main.py"]}
    build(tmp_path, tree)
    target = tmp_path / "demo" / "main.py"
    target.write_text("custom", encoding="utf-8")
    build(tmp_path, tree)
    assert target.read_text(encoding="utf-8") == "custom"


def test_dry_run_creates_nothing(tmp_path):
    result = build(tmp_path, {"demo": ["main.py"]}, dry_run=True)
    assert result.files and not (tmp_path / "demo").exists()


def test_cli_create_adds_base_files(tmp_path, capsys):
    assert main(["create", "clean", "api", "--output", str(tmp_path)]) == 0
    for f in ("main.py", "README.md", "requirements.txt", ".env.example"):
        assert (tmp_path / "api" / f).exists()
    assert "[OK]" in capsys.readouterr().out
