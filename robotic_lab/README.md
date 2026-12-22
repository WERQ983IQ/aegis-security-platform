# Robotic Cell Therapy Lab — Illustrative (RCT-05)

Оригинальная немаркированная 3D-декорация. **Не проект помещения, не GMP, не работающее оборудование.**

- `Robotic_Cell_Therapy_Lab_Illustrative.blend` (Blender 4.5 LTS) и `Original_Editable_Modules.blend` передаются отдельно, в репозитории не хранятся. Текстуры упакованы внутрь.
- Сцены: `HERO_ALL` (закрытая диорама), `CUTAWAY_DISPLAY` (без потолка, передней и правой стены), `ASSET_BOARD` (ряд модулей в одном масштабе).
- Съёмное вынесено в коллекции `*_Removable`. Настройки кадра записаны в свойствах камеры `scene`, `layer`, `render_exposure`, `aspect`.
- Сборка (Python 3.11, `bpy` 4.5, scipy, Pillow): `python textures.py <tex>`, `python build.py <tex> <out.blend> [modules.blend]`, `python audit.py <blend> <report.json>`, `python render.py <blend> <outdir> 2560 24 01 04 …`

**Происхождение и AI disclosure:** геометрия, текстуры, HDRI и рендеры созданы кодом, который написал AI-ассистент по заданию автора. Чужие модели, текстуры и логотипы не использованы, внешние 3D-генераторы не применялись. Перед публикацией проверьте актуальные правила площадки об AI-контенте.

FBX не экспортировался: он нужен только под конкретную площадку.
