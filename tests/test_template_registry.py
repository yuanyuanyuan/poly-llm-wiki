from polywiki.templates.registry import discover_templates, seed_project_templates


def test_packaged_defaults_are_discovered(tmp_path) -> None:
    project_root = tmp_path / "project"
    (project_root / "schema" / "templates").mkdir(parents=True)

    templates = discover_templates(project_root)

    assert {"decision", "meeting", "note"} <= set(templates)
    assert templates["decision"].name == "decision.md"


def test_global_template_overrides_packaged_defaults(tmp_path) -> None:
    project_root = tmp_path / "project"
    global_root = tmp_path / "global"
    (project_root / "schema" / "templates").mkdir(parents=True)
    (global_root / "templates").mkdir(parents=True)
    global_template = global_root / "templates" / "meeting.md"
    global_template.write_text("# Global meeting\n", encoding="utf-8")

    templates = discover_templates(project_root, global_root)

    assert templates["meeting"] == global_template


def test_project_template_overrides_global_and_packaged_defaults(tmp_path) -> None:
    project_root = tmp_path / "project"
    global_root = tmp_path / "global"
    project_template_root = project_root / "schema" / "templates"
    project_template_root.mkdir(parents=True)
    (global_root / "templates").mkdir(parents=True)

    global_template = global_root / "templates" / "note.md"
    global_template.write_text("# Global note\n", encoding="utf-8")
    project_template = project_template_root / "note.md"
    project_template.write_text("# Project note\n", encoding="utf-8")

    templates = discover_templates(project_root, global_root)

    assert templates["note"] == project_template
    assert templates["decision"].name == "decision.md"


def test_seed_project_templates_copies_resolved_defaults(tmp_path) -> None:
    project_root = tmp_path / "project"
    global_root = tmp_path / "global"
    (project_root / "schema" / "templates").mkdir(parents=True)
    (global_root / "templates").mkdir(parents=True)
    (global_root / "templates" / "decision.md").write_text(
        "# Overridden decision\n",
        encoding="utf-8",
    )

    created = seed_project_templates(project_root, global_root)

    assert (project_root / "schema" / "templates" / "decision.md").read_text(
        encoding="utf-8",
    ) == "# Overridden decision\n"
    assert {path.name for path in created} >= {"decision.md", "meeting.md", "note.md"}
