# AI Heat District

Оригинальная условная диорама 96×64 м: тепло ЦОД → станция рекуперации → жилой квартал. Не инженерная документация.

- `AI_Heat_District.blend` — Blender 4.5 LTS, все ресурсы упакованы; передаётся отдельно и в репозитории не хранится.
- `renders/` — контрольные рендеры Cycles.
- `docs/` — таблица референсов и отчёт проверки.
- `scripts/` — скрипты, из которых файл собирается заново.

**Состояния** — слои вида сцены `AI_Heat_District`: `Closed District`, `Open Cutaway`, `Heat Flow Overlay`.
**Модули отдельно** — сцена `Module_Studio`.
**Экспозиция** — у части камер есть свойство `render_exposure`; его учитывает `scripts/render.py`, при ручном рендере задайте значение в Color Management.

Пересборка (Python 3.11, `pip install bpy==4.5.18 scipy pillow`):

    python scripts/textures.py tex && python scripts/build.py tex AI_Heat_District.blend
    python scripts/audit.py AI_Heat_District.blend docs/audit_report.json
