from pathlib import Path
import shutil


GLOBAL_TEMPLATE_ROOT = Path.home() / ".polywiki" / "global" / "templates"
PROJECT_TEMPLATE_DIRECTORY = Path("schema/templates")


def discover_templates(
    project_root: Path,
    global_root: Path | None = None,
) -> dict[str, Path]:
    templates: dict[str, Path] = {}
    for root in _template_layers(project_root, global_root):
        for template_path in sorted(root.glob("*.md")):
            templates[template_path.stem] = template_path
    return templates


def seed_project_templates(
    project_root: Path,
    global_root: Path | None = None,
) -> list[Path]:
    project_templates_root = project_root / PROJECT_TEMPLATE_DIRECTORY
    project_templates_root.mkdir(parents=True, exist_ok=True)

    created: list[Path] = []
    for name, source_path in discover_templates(project_root, global_root).items():
        target_path = project_templates_root / f"{name}.md"
        if target_path.exists():
            continue
        shutil.copyfile(source_path, target_path)
        created.append(target_path)
    return created


def _template_layers(project_root: Path, global_root: Path | None) -> list[Path]:
    packaged_root = _packaged_templates_root()
    global_templates_root = (
        (global_root / "templates") if global_root is not None else GLOBAL_TEMPLATE_ROOT
    )
    project_templates_root = project_root / PROJECT_TEMPLATE_DIRECTORY

    layers = [packaged_root]
    if global_templates_root.exists():
        layers.append(global_templates_root)
    if project_templates_root.exists():
        layers.append(project_templates_root)
    return layers


def _packaged_templates_root() -> Path:
    return Path(__file__).resolve().parent.parent / "assets" / "templates"
