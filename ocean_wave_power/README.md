# OWP-01 Ocean Wave Power

Оригинальная визуализация морской волновой установки (не рабочая конструкция). `OWP01_Ocean_Wave_Power.blend` передаётся отдельно и в репозитории не хранится.

- Сцены: `Hero_Surface`, `Integrated_Cutaway`, `Equipment_Section`, `Modules`, `Illustrative_Array`, `Inspection_Studio`; геометрия общая.
- Открыть разрез: выключить коллекции `01_Hull_Sector_Removable` и `02_Housing_Cover_Removable`. Вода: `06_Water`.
- Для рендера переключите сцену, слой вида и камеру: они записаны в свойствах камеры `scene`, `layer`, `render_exposure`.
- Сборка: `python textures.py <tex>`, `python build.py <tex> <out.blend>`, `python audit.py <blend> <report.json>`, `python render.py <blend> <outdir> 1600 40 01 05 …` (Python 3.11, `bpy` 4.5, scipy, Pillow).
