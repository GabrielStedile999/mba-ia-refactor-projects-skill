"""Confere consistência das cópias, dos relatórios e das localizações históricas."""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ("code-smells-project", "ecommerce-api-legacy", "task-manager-api")
LEVELS = ("CRITICAL", "HIGH", "MEDIUM", "LOW")
SKILL = Path(".agents/skills/refactor-arch")
BASE = "6d1ce6248c3e956801010a89d8bdaab48029bf30"


def skill_files(project):
    folder = ROOT / project / SKILL
    return {
        p.relative_to(folder).as_posix(): p.read_text(encoding="utf8")
        for p in folder.rglob("*")
        if p.suffix in {".md", ".py"}
    }


def check():
    reference = skill_files(PROJECTS[0])
    assert reference["SKILL.md"].startswith("---\nname: refactor-arch\n")
    catalog = reference["references/catalogo.md"]
    playbook = reference["references/playbook.md"]
    ids = re.findall(r"^\| (A\d+) \|", catalog, re.MULTILINE)
    assert len(set(ids)) >= 8
    assert ids == re.findall(r"^## (A\d+) ·", playbook, re.MULTILINE)
    assert all(
        "Antes\n```" in block and "Depois\n```" in block
        for block in playbook.split("\n## ")[1:]
    )
    print(f"Catálogo e playbook OK · {len(ids)} padrões")
    git = (ROOT / ".git").exists() and subprocess.run(
        ["git", "cat-file", "-e", BASE], cwd=ROOT, capture_output=True, check=False
    ).returncode == 0
    if not git:
        print("Sem histórico da base. Verificação das linhas originais indisponível.")
    for number, project in enumerate(PROJECTS, 1):
        assert reference == skill_files(project), f"Skill divergente em {project}"
        report = (ROOT / "reports" / f"audit-project-{number}.md").read_text(
            encoding="utf8"
        )
        records = report.split("\n### ")[1:]
        levels = []
        sources = {}
        citations = 0
        for index, record in enumerate(records, 1):
            assert record.startswith(f"{index:02} · ")
            level, pattern = re.search(r"\[(\w+)\] (A\d+)", record).groups()
            assert pattern in ids
            levels.append(LEVELS.index(level))
            assert all(
                f"**{field}**" in record
                for field in ("Local", "Descrição", "Impacto", "Recomendação")
            )
            places = re.findall(r"`([\w./-]+):(\d+)(?:-(\d+))?`", record)
            assert places
            citations += len(places)
            if git:
                for file, start, end in places:
                    if file not in sources:
                        sources[file] = (
                            subprocess.check_output(
                                ["git", "show", f"{BASE}:{project}/{file}"], cwd=ROOT
                            )
                            .decode()
                            .splitlines()
                        )
                    assert 1 <= int(start) <= int(end or start) <= len(sources[file]), (
                        project,
                        file,
                        start,
                        end,
                    )
        assert levels == sorted(levels) and len(levels) >= 5 and min(levels) <= 1
        assert levels.count(2) >= 2 and levels.count(3) >= 2
        counts = [levels.count(i) for i in range(4)] + [len(levels)]
        assert "| " + " | ".join(map(str, counts)) + " |" in report
        print(
            f"{project} · cópia idêntica · {len(levels)} achados · {citations} referências"
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Ative as asserções do Python")
    check()
