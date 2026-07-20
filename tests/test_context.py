from pathlib import Path

from sigma_coding.context import discover_project_context
from sigma_coding.paths import SigmaPaths
from sigma_coding.resources import SigmaResourcePaths


def test_discovers_user_project_and_agents_context_files(tmp_path: Path) -> None:
    sigma_home = tmp_path / "home" / ".sigma"
    agents_home = tmp_path / "home" / ".agents"
    project = tmp_path / "project"
    nested = project / "pkg"
    nested.mkdir(parents=True)
    (project / "pyproject.toml").write_text("[project]\nname = 'demo'\n", encoding="utf-8")
    (sigma_home).mkdir(parents=True)
    (agents_home).mkdir(parents=True)
    (project / ".sigma").mkdir()
    (project / ".agents").mkdir()

    (sigma_home / "AGENTS.md").write_text("User Sigma instructions", encoding="utf-8")
    (agents_home / "AGENTS.md").write_text("User agents instructions", encoding="utf-8")
    (project / "AGENTS.md").write_text("Project instructions", encoding="utf-8")
    (nested / "AGENTS.md").write_text("Nested instructions", encoding="utf-8")
    (nested / ".sigma").mkdir()
    (nested / ".agents").mkdir()
    (nested / ".sigma" / "AGENTS.md").write_text("Project Sigma instructions", encoding="utf-8")
    (nested / ".agents" / "AGENTS.md").write_text("Project agents instructions", encoding="utf-8")

    context_files = discover_project_context(
        SigmaResourcePaths(
            root=sigma_home,
            agents_root=agents_home,
            cwd=nested,
            paths=SigmaPaths(home=sigma_home, agents_home=agents_home),
        )
    )

    assert [Path(context_file.path) for context_file in context_files] == [
        sigma_home / "AGENTS.md",
        agents_home / "AGENTS.md",
        project / "AGENTS.md",
        nested / "AGENTS.md",
        nested / ".sigma" / "AGENTS.md",
        nested / ".agents" / "AGENTS.md",
    ]
    assert [context_file.content for context_file in context_files] == [
        "User Sigma instructions",
        "User agents instructions",
        "Project instructions",
        "Nested instructions",
        "Project Sigma instructions",
        "Project agents instructions",
    ]
