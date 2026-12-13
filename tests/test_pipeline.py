import json
from pathlib import Path

from vrstudio.pipeline import run_pipeline


def test_offline_pipeline_generates_full_project(tmp_path: Path):
    result = run_pipeline("climbing VR game", tmp_path / "out", offline=True)

    generated = {path.relative_to(result.out_dir).as_posix() for path in result.files}
    assert "docs/story/CONCEPT.md" in generated
    assert "docs/story/CHARACTERS.md" in generated
    assert "docs/story/STORY_ARC.md" in generated
    assert "docs/GDD.md" in generated
    assert "docs/BLUEPRINT.json" in generated
    assert "docs/SCENES.md" in generated
    assert "docs/ENTITIES.md" in generated
    assert "docs/LOCOMOTION.md" in generated
    assert "Assets/Scripts/EchoesVoid.Runtime.asmdef" in generated
    assert "Assets/Scripts/Locomotion/LocomotionManager.cs" in generated
    assert "Assets/Tests/EditMode/SalvageTests.cs" in generated
    assert ".gitignore" in generated


def test_expanded_systems_are_generated_with_tests(tmp_path: Path):
    run_pipeline("climbing VR game", tmp_path / "out", offline=True)

    root = tmp_path / "out"
    expected_scripts = [
        "Assets/Scripts/EnemyAI/EnemyBrain.cs",
        "Assets/Scripts/EnemyAI/PatrolRoute.cs",
        "Assets/Scripts/EnemyAI/Damageable.cs",
        "Assets/Scripts/Audio/AudioManager.cs",
        "Assets/Scripts/Inventory/InventoryManager.cs",
        "Assets/Scripts/Inventory/Pickup.cs",
        "Assets/Scripts/Quests/QuestManager.cs",
        "Assets/Scripts/Network/NetworkSession.cs",
        "Assets/Scripts/Network/PlayerSpawner.cs",
    ]
    for relative in expected_scripts:
        assert (root / relative).exists(), f"missing {relative}"

    for test_file in ["EnemyAITests.cs", "InventoryTests.cs", "QuestsTests.cs", "NetworkTests.cs", "AudioTests.cs"]:
        assert (root / "Assets/Tests/EditMode" / test_file).exists(), f"missing {test_file}"


def test_enemy_ai_generated_script_matches_test_api(tmp_path: Path):
    run_pipeline("climbing VR game", tmp_path / "out", offline=True)

    damageable = (tmp_path / "out/Assets/Scripts/EnemyAI/Damageable.cs").read_text(encoding="utf-8")
    assert "public void TakeDamage(int amount)" in damageable
    assert "public bool IsDead" in damageable

    inventory = (tmp_path / "out/Assets/Scripts/Inventory/InventoryManager.cs").read_text(encoding="utf-8")
    assert "public void Add(string itemId, int amount = 1)" in inventory
    assert "public bool Remove(string itemId, int amount = 1)" in inventory


def test_offline_pipeline_blueprint_is_valid_json(tmp_path: Path):
    run_pipeline("climbing VR game", tmp_path / "out", offline=True)

    raw = (tmp_path / "out" / "docs" / "BLUEPRINT.json").read_text(encoding="utf-8")
    data = json.loads(raw)
    assert data["title"]
    assert data["scenes"]
    assert data["systems"]


def test_generated_scripts_declare_monobehaviour(tmp_path: Path):
    run_pipeline("climbing VR game", tmp_path / "out", offline=True)

    script = (tmp_path / "out" / "Assets/Scripts/Salvage/SalvageManager.cs").read_text(encoding="utf-8")
    assert "public class SalvageManager : MonoBehaviour" in script


def test_spend_logic_matches_generated_upgrade_station(tmp_path: Path):
    run_pipeline("climbing VR game", tmp_path / "out", offline=True)

    salvage = (tmp_path / "out/Assets/Scripts/Salvage/SalvageManager.cs").read_text(encoding="utf-8")
    station = (tmp_path / "out/Assets/Scripts/Salvage/UpgradeStation.cs").read_text(encoding="utf-8")

    assert "public bool TrySpend(int amount)" in salvage
    assert "wallet.TrySpend(upgradeCost)" in station


def test_cli_create_offline(tmp_path: Path, capsys):
    from vrstudio.cli import main

    exit_code = main(
        ["create", "a VR puzzle game", "--out", str(tmp_path / "game"), "--offline"]
    )

    assert exit_code == 0
    assert (tmp_path / "game" / "docs" / "GDD.md").exists()
    assert "Project generated" in capsys.readouterr().out


def test_cli_requires_api_key_when_online(tmp_path: Path, monkeypatch, capsys):
    from vrstudio.cli import main

    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)

    exit_code = main(["create", "game", "--out", str(tmp_path / "g")])

    assert exit_code == 2
    assert "MISTRAL_API_KEY" in capsys.readouterr().err
