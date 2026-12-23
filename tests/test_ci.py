from pathlib import Path

import yaml

WORKFLOW = Path(__file__).parents[1] / ".github" / "workflows" / "ci.yml"


def test_workflow_is_valid_yaml_with_three_jobs():
    # GitHub rejette un fichier invalide sans lancer un seul job
    jobs = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]

    assert list(jobs) == ["test", "build-push", "deploy"]
