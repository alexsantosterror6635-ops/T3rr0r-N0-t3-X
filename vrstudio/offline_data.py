"""Offline sample data so the tool works without an API key (demo/test mode)."""

from __future__ import annotations

OFFLINE_STORY = {
    "title": "Echoes of the Void",
    "logline": "A lone salvager wakes inside a derelict orbital station and must climb its collapsing spires to escape.",
    "premise": (
        "You are Kai, a deep-space salvager who boards the abandoned station Meridian-7 "
        "for one last contract. The station's gravity core is failing, and every district "
        "you clear shifts the station's balance, forcing you upward through decaying "
        "industrial spires."
    ),
    "setting": (
        "Meridian-7, a decaying orbital station in low orbit of a gas giant. Volumetric "
        "fog, emergency lighting and zero-gravity pockets define each district."
    ),
    "tone_visual": (
        "Physically based rendering, HDR bloom on emergency lights, cold teal-and-amber "
        "palette, subtle film grain and chromatic aberration in high-stress moments."
    ),
    "characters": [
        {"name": "Kai", "role": "Player character", "motivation": "Pay off a debt and retire"},
        {"name": "VESPER", "role": "Station AI", "motivation": "Preserve the station at any cost"},
        {"name": "Mara", "role": "Mission handler", "motivation": "Keep Kai alive and loyal"},
    ],
    "story_arc": [
        {"act": "Act I - Arrival", "summary": "Board the station, learn the traversal kit."},
        {"act": "Act II - Collapse", "summary": "The gravity core fails; climb the first spire."},
        {"act": "Act III - Betrayal", "summary": "VESPER seals the exits; Mara reveals the truth."},
        {"act": "Act IV - Escape", "summary": "Ride the collapsing core to the escape pod."},
    ],
}

OFFLINE_GDD = {
    "core_loop": [
        "Scan the district to find salvage and hazards",
        "Traverse vertical terrain with hand-over-hand climbing",
        "Solve a gravity puzzle to unlock the next sector",
        "Escape a collapse event under time pressure",
        "Spend salvage on traversal upgrades",
    ],
    "mechanics": [
        {
            "name": "Hand Climbing",
            "description": "Grab holds with either hand and pull the body upward",
            "vr_interaction": "Physical grip buttons, both hands independently",
        },
        {
            "name": "Gravity Shift",
            "description": "Rotate local gravity to walk on walls",
            "vr_interaction": "Two-hand rotate gesture with comfort vignette",
        },
        {
            "name": "Salvage Scanner",
            "description": "Highlight interactables through walls",
            "vr_interaction": "Point wrist scanner and pull trigger",
        },
    ],
    "progression": (
        "Early districts teach climbing with short, safe walls. Mid-game adds gravity "
        "puzzles and timed collapses. Upgrades shorten grip fatigue and unlock faster scanning."
    ),
    "ui_ux": [
        "All UI diegetic: wrist scanner, station signage, holographic markers",
        "Text at 60+ cm distance, minimum 24 px world-space size",
        "No global HUD; status shown on the wrist device",
    ],
    "comfort": [
        "Vignette during gravity shifts and fast descents",
        "Snap turning at 30/45 degrees, smooth turn optional",
        "Static frame of reference: cockpit/parent object during platform motion",
    ],
}

OFFLINE_BLUEPRINT = {
    "title": "Echoes of the Void",
    "genre": "VR action-puzzle",
    "platform": "PCVR + Standalone",
    "locomotion": ["Teleport", "SmoothLocomotion", "HandClimbing"],
    "assembly_name": "EchoesVoid.Runtime",
    "scenes": [
        {
            "name": "Boot",
            "purpose": "Splash, settings and save load",
            "checklist": [
                "Add BootController to an empty GameObject",
                "Wire XR Origin prefab from XR Interaction Toolkit",
                "Set URP asset to the standalone quality tier",
            ],
        },
        {
            "name": "DistrictOne",
            "purpose": "First playable district: climbing tutorial",
            "checklist": [
                "Import modular station kit and build the district blockout",
                "Add ClimbingManager and ScannerSystem to the systems root",
                "Bake occlusion culling and navmesh",
            ],
        },
        {
            "name": "SpireClimb",
            "purpose": "Vertical climbing set piece",
            "checklist": [
                "Place climbing holds along the critical path",
                "Add CollapseDirector trigger volumes",
                "Enable volumetric fog and emergency light rig",
            ],
        },
    ],
    "systems": [
        {
            "name": "Locomotion",
            "summary": "Teleport, smooth locomotion and hand climbing built on XR Interaction Toolkit",
            "behaviours": ["LocomotionManager", "HandClimber", "TeleportVignette"],
            "public_api": ["void SetMode(string mode)", "bool TryGrabHold(Transform hold)"],
        },
        {
            "name": "Interaction",
            "summary": "Grab, scan and gravity-shift interactions",
            "behaviours": ["InteractorService", "GravityShiftController"],
            "public_api": ["bool TryInteract(Interactable target)"],
        },
        {
            "name": "Salvage",
            "summary": "Collectible economy and upgrades",
            "behaviours": ["SalvageManager", "UpgradeStation"],
            "public_api": ["void AddSalvage(int amount)", "int GetBalance()"],
        },
        {
            "name": "Narrative",
            "summary": "Story beats, dialogue triggers and act progression",
            "behaviours": ["NarrativeDirector", "DialogueTrigger"],
            "public_api": ["void PlayBeat(string beatId)"],
        },
        {
            "name": "SaveSystem",
            "summary": "Checkpoint and settings persistence",
            "behaviours": ["SaveManager"],
            "public_api": ["void Save()", "bool TryLoad()"],
        },
        {
            "name": "EnemyAI",
            "summary": "Patrol, chase and attack state machine for station drones",
            "behaviours": ["EnemyBrain", "PatrolRoute", "Damageable"],
            "public_api": ["void SetTarget(Transform target)"],
        },
        {
            "name": "Audio",
            "summary": "Central sound registry and spatialised one-shots",
            "behaviours": ["AudioManager", "SfxSpatial"],
            "public_api": ["bool Play(string id)"],
        },
        {
            "name": "Inventory",
            "summary": "Item storage, pickups and key items",
            "behaviours": ["InventoryManager", "Pickup"],
            "public_api": ["void Add(string itemId)", "bool Remove(string itemId)"],
        },
        {
            "name": "Quests",
            "summary": "Objective tracking and world markers",
            "behaviours": ["QuestManager", "QuestMarker"],
            "public_api": ["void StartQuest(string questId)", "bool CompleteQuest(string questId)"],
        },
        {
            "name": "Network",
            "summary": "Multiplayer base: session lifecycle and player spawning",
            "behaviours": ["NetworkSession", "PlayerSpawner"],
            "public_api": ["void HostSession(int maxPlayers)", "void JoinSession(string address)"],
        },
    ],
    "entities": [
        {"name": "Player", "description": "XR Origin with climbing and scanning capabilities", "systems": ["Locomotion", "Interaction", "Inventory"]},
        {"name": "ClimbHold", "description": "Grabbable hold with grip feedback", "systems": ["Locomotion"]},
        {"name": "SalvageCrate", "description": "Collectible crate tracked by the economy", "systems": ["Salvage", "Inventory"]},
        {"name": "GravityZone", "description": "Volume that overrides local gravity", "systems": ["Interaction"]},
        {"name": "StoryTrigger", "description": "Volume that fires a narrative beat", "systems": ["Narrative"]},
        {"name": "StationDrone", "description": "Patrolling enemy drone with chase behaviour", "systems": ["EnemyAI", "Audio"]},
        {"name": "QuestMarkerPoint", "description": "World marker bound to an objective", "systems": ["Quests"]},
        {"name": "RemotePlayer", "description": "Other players spawned by the network layer", "systems": ["Network"]},
    ],
}
