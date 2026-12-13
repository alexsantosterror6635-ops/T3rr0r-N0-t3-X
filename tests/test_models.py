from vrstudio.models import Blueprint, SceneSpec, SystemSpec


def valid_blueprint() -> Blueprint:
    return Blueprint(
        title="Test Game",
        genre="puzzle",
        platform="PCVR",
        locomotion=["Teleport"],
        scenes=[SceneSpec(name="Boot", purpose="startup", checklist=["add controller"])],
        systems=[
            SystemSpec(
                name="Salvage",
                summary="economy",
                behaviours=["SalvageManager"],
                public_api=["int GetBalance()"],
            )
        ],
        entities=[],
    )


class TestBlueprintValidate:
    def test_valid_blueprint_has_no_errors(self):
        assert valid_blueprint().validate() == []

    def test_empty_title_is_reported(self):
        blueprint = valid_blueprint()
        blueprint.title = "  "
        assert any("title" in error for error in blueprint.validate())

    def test_no_scenes_is_reported(self):
        blueprint = valid_blueprint()
        blueprint.scenes = []
        assert any("scenes" in error for error in blueprint.validate())

    def test_no_systems_is_reported(self):
        blueprint = valid_blueprint()
        blueprint.systems = []
        assert any("systems" in error for error in blueprint.validate())

    def test_duplicate_scene_names_are_reported(self):
        blueprint = valid_blueprint()
        blueprint.scenes.append(SceneSpec(name="Boot", purpose="dup"))
        assert any("duplicate" in error for error in blueprint.validate())

    def test_invalid_behaviour_identifier_is_reported(self):
        blueprint = valid_blueprint()
        blueprint.systems[0].behaviours = ["not a valid name"]
        assert any("identifier" in error for error in blueprint.validate())


class TestBlueprintRoundTrip:
    def test_from_dict_to_dict_preserves_data(self):
        data = {
            "title": "Roundtrip",
            "genre": "action",
            "platform": "Standalone",
            "locomotion": ["Teleport", "SmoothLocomotion"],
            "assembly_name": "Game.Runtime",
            "scenes": [{"name": "Main", "purpose": "play", "checklist": ["step"]}],
            "systems": [
                {
                    "name": "locomotion system",
                    "summary": "moves the player",
                    "behaviours": ["locomotion manager"],
                    "public_api": ["void SetMode(string mode)"],
                }
            ],
            "entities": [{"name": "player", "description": "the avatar", "systems": ["Locomotion"]}],
        }

        blueprint = Blueprint.from_dict(data)

        assert blueprint.systems[0].name == "LocomotionSystem"
        assert blueprint.systems[0].behaviours == ["LocomotionManager"]
        assert blueprint.to_dict()["title"] == "Roundtrip"
