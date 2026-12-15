"""Package the matching participant guide and current runbooks into each kit."""

from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "docs"
KITS = ROOT / "kits"
ARCHIVES = ("CrossLab-Finance-Snowflake.zip", "CrossLab-Industry-Snowflake.zip")
INJECT = {
    "preparation-snowflake.md": GUIDES / "preparation-snowflake.md",
    "participant.md": GUIDES / "participant.md",
    "docs/scenario-retail.md": GUIDES / "scenario-retail.md",
    "docs/scenario-industry.md": GUIDES / "scenario-industry.md",
    "docs/scenario-finance.md": GUIDES / "scenario-finance.md",
    "assets/Fabric-official.svg": GUIDES / "assets/Fabric-official.svg",
    "assets/Snowflake-official.png": GUIDES / "assets/Snowflake-official.png",
    "assets/workshop/finance-taskflow.png": GUIDES / "assets/workshop/finance-taskflow.png",
    "assets/workshop/finance-report-overview.png": GUIDES / "assets/workshop/finance-report-overview.png",
    "assets/workshop/industry-taskflow.png": GUIDES / "assets/workshop/industry-taskflow.png",
    "assets/workshop/industry-report-overview.png": GUIDES / "assets/workshop/industry-report-overview.png",
    "docs/assets/Fabric-official.svg": GUIDES / "assets/Fabric-official.svg",
    "docs/assets/Snowflake-official.png": GUIDES / "assets/Snowflake-official.png",
}


def content_for_archive(path: str, archive: str) -> bytes:
    if path.startswith(("assets/", "docs/assets/")):
        return INJECT[path].read_bytes()
    guide = "participant-finance.md" if archive == "CrossLab-Finance-Snowflake.zip" else "participant-industry.md"
    text = (GUIDES / guide).read_text(encoding="utf-8") if path == "participant.md" else INJECT[path].read_text(encoding="utf-8")
    for scenario in ("retail", "industry", "finance"):
        text = text.replace(f"(scenario-{scenario}.html)", f"(docs/scenario-{scenario}.md)")
    text = text.replace("(preparation-snowflake.html)", "(preparation-snowflake.md)")
    text = text.replace("[`CrossLab-Industry-Snowflake.zip`](../kits/CrossLab-Industry-Snowflake.zip)",
                        "the CrossLab Industry Snowflake archive")
    text = text.replace("[`CrossLab-Finance-Snowflake.zip`](../kits/CrossLab-Finance-Snowflake.zip)",
                        "the CrossLab Finance Snowflake archive")
    if archive == "CrossLab-Industry-Snowflake.zip":
        text = text.replace("Utilisez l’archive the CrossLab Industry Snowflake archive.",
                            "Utilisez les scripts et le manifeste de cette archive Industry extraite.")
    return text.encode("utf-8")


def files_for_archive(archive: str) -> dict[str, Path]:
    files = INJECT.copy()
    domain = "finance" if Path(archive).name == "CrossLab-Finance-Snowflake.zip" else "industry"
    other = "industry" if domain == "finance" else "finance"
    for screen in ("taskflow", "report-overview"):
        files.pop(f"assets/workshop/{other}-{screen}.png")
    return files


def package(archive: Path) -> None:
    injected = files_for_archive(archive.name)
    with NamedTemporaryFile(prefix=f"{archive.stem}-", suffix=".zip", dir=archive.parent, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        with ZipFile(archive, "r") as source, ZipFile(temporary, "w", ZIP_DEFLATED) as target:
            replaced = set()
            for info in source.infolist():
                if info.filename in injected:
                    continue
                target.writestr(info, source.read(info.filename))
            for filename in injected:
                target.writestr(ZipInfo(filename), content_for_archive(filename, archive.name), compress_type=ZIP_DEFLATED)
                replaced.add(filename)
            if replaced != set(injected):
                raise RuntimeError("Not all workshop guides were packaged")
        temporary.replace(archive)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise


if __name__ == "__main__":
    for name in ARCHIVES:
        package(KITS / name)
        print(f"Updated {name}")
