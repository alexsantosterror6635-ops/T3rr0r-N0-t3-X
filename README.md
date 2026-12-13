# T3rr0r-N0-t3-X

Estúdio de IA para criação de jogos em 3D / realidade virtual com Unity.

Você descreve o jogo em texto; a ferramenta gera, em pipeline:

1. **História e conceito** — premissa, universo, personagens, arco narrativo (`docs/story/`)
2. **Game Design Document** — mecânicas, loop de gameplay, progressão, conforto VR (`docs/GDD.md`)
3. **Blueprint técnico** — cenas, sistemas, entidades em JSON editável (`docs/BLUEPRINT.json`)
4. **Código Unity C#** — scripts por sistema, asmdefs, estrutura de projeto (`Assets/Scripts/`)
5. **Testes Unity** — testes EditMode por sistema (`Assets/Tests/EditMode/`) + guias de cena e QA (`docs/SCENES.md`)
6. **CI** — workflow GitHub Actions que testa o gerador a cada commit

## Requisitos

- Python 3.10+
- Chave da API Mistral: crie a sua em https://console.mistral.ai e exporte:

```bash
export MISTRAL_API_KEY="sua-chave"
```

## Uso

```bash
# pipeline completo usando a IA
python -m vrstudio create "um jogo de parkour VR em floresta low-poly onde o jogador escala torres com as mãos" --out MeuJogo

# demonstração sem chave de API (usa o blueprint de exemplo "Echoes of the Void")
python -m vrstudio create "qualquer descrição" --out Demo --offline
```

Saída típica:

```
MeuJogo/
├── Assets/
│   ├── Scripts/
│   │   ├── MeuJogo.Runtime.asmdef
│   │   ├── Locomotion/    LocomotionManager.cs, HandClimber.cs, ...
│   │   ├── Interaction/   InteractorService.cs, ...
│   │   └── ...
│   └── Tests/EditMode/    *Tests.cs (NUnit, EditMode)
├── docs/
│   ├── story/  CONCEPT.md, CHARACTERS.md, STORY_ARC.md
│   ├── GDD.md
│   ├── BLUEPRINT.json
│   ├── SCENES.md        checklists de montagem por cena
│   ├── ENTITIES.md
│   └── LOCOMOTION.md
└── .gitignore           padrão Unity
```

## Passos seguintes no Unity (manual, guiado pelos docs)

1. Abra a pasta gerada como projeto no **Unity 2022.3 LTS** com **URP**
2. Instale o **XR Interaction Toolkit** e ative o plugin **OpenXR** (Window > Package Manager; Project Settings > XR Plug-in Management)
3. Siga os checklists em `docs/SCENES.md` para montar cada cena
4. Rode os testes em Window > General > Test Runner (EditMode)

## Escopo honesto

A IA gera **código-fonte, testes, documentação e checklists de cena** — a montagem final
das cenas no editor Unity e os assets 3D (modelos, texturas, áudio) continuam sendo
trabalho seu no editor, com a IA guiando cada passo.

## Desenvolvimento

```bash
pip install pytest
pytest -q
```

CI: `.github/workflows/ci.yml` roda os testes e um smoke test offline a cada push/PR.
