# AeroDisc — черновик v4

3D-печатная накладка-колпак на штатный диск **Mercedes A-Class W177** (2018, 1.3 AMG Style, хэтчбек). Статус: **геометрия — черновик, крепление — концепт, замеры не сняты, печать не начата.**

Репозиторий: <https://github.com/44Klic44/AeroDisc>

## Что открыть

- **`index.html`** — главный отчёт: как выглядит модель (интерактивное 3D + рендер), 7 замеров с примерами на вашем фото диска (рулетка, линейка, штангенциркуль) и что осталось сделать. Работает офлайн, двойным щелчком.
- `docs/measurements.md` — те же замеры текстом и таблицей.
- `assets/img/measure/` — 15 схем замеров (PNG); исходники — `assets/img/measure_svg/`.

## Модель

| | |
|---|---|
| Накладка | Ø 495 × 74,6 мм · 20 окон · выпуклое кольцо, поле, центральное углубление · 14 852 треугольника, watertight |
| Гайка-крышка | Ø 140 мм · шестигранник 104 мм под ключ · 4 252 треугольника, watertight |
| Файлы | `models/aerodisc_draft_v4.stl`, `models/aerodisc_nut_v4.stl`, `cad/aerodisc_v4.blend` |
| Генератор | `src/aerodisc_params.py` — пересобирает STL v4 байт-в-байт |

## Что замерить (7 пунктов)

01 маркировка на обратной стороне · 02 наружный диаметр кромки · 03 ширина обода W и backspacing B (→ ET) · 04 высота спиц над кромкой · 05 центральная часть и болтовые площадки · 06 болт, отверстие и седло · 07 зазоры, вентиль, грузики.

В модели сейчас заложены предположения: толщина центра 18 мм, отверстия под болты Ø26 мм, посадка стоек под винты M8 не смоделирована. Крепление v4 (винт M5 для гайки, стойки под болты) — **концепт, не готовый к эксплуатации**.

## Ключевые вводные

- Штатный 18″ W177: **7.5J×18 ET49**, 5×112, DIA 66.6, шина 225/45 R18 (OEM A1774011500). AMG A35: 8J×18 ET40.
- В объявлении: **8J×18 ET35** — со штатным не совпадает. Внешний борт у 8J ET35 наружу на **20,35 мм** относительно 7.5J ET49, плюс накладка добавляет **26 мм** — проверять арку, крыло, суппорт.
- Колесо должны держать штатные болты (момент ~130 Н·м, уточнить по инструкции). Накладка крепится отдельно; нужны стальные токарные переходники, печатными стойками колесо не зажимать.

## Что осталось

1. **Сейчас:** снять 7 замеров и прислать фото; назвать принтер, стол, сопло, материал; выбрать крепёж и токаря; проверить зазоры на машине.
2. **После замеров:** внести размеры в модель, переделать крепление, добавить рёбра, параметрический CAD/STEP, разрезать на сегменты под стол принтера с замками.
3. **Перед выездом:** пробный сегмент 1:1, печать комплекта, сборка, затяжка моментом, балансировка, аккуратный тест.

## Пересборка

```powershell
cd C:\Users\stanc\OneDrive\Desktop\Aerodisc
.\.venv\Scripts\python.exe src\aerodisc_params.py          # пересобрать STL
.\.venv\Scripts\python.exe scripts\build_web_data.py       # обновить данные для 3D-вьюера
cd web; npm run build; cd ..                                # пересобрать вьюер (если менялся web/viewer.js)
.\.venv\Scripts\python.exe scripts\make_measure_guides.py  # перерисовать схемы замеров (SVG)
powershell -ExecutionPolicy Bypass -File scripts\render_guides.ps1  # SVG → PNG (headless Chrome)
```

Blender-сцена и рендер:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' --background --python scripts\blender_scene.py -- --render
```

## Структура

```text
index.html                  отчёт: модель + замеры + что осталось
assets/                     style.css, app.js, viewer.bundle.js, models-data.js
  img/                      user_wheel.jpg, render_v4.png, reference_rotiform.png
  img/measure/              15 готовых схем замеров (PNG)
  img/measure_svg/          исходные SVG
models/                     STL накладки и гайки
cad/                        aerodisc_v4.blend
src/                        aerodisc_params.py, requirements.txt
scripts/                    blender_scene.py, build_web_data.py, make_measure_guides.py, render_guides.ps1
web/                        viewer.js, package.json (Three.js + esbuild)
docs/measurements.md        инструкция по замерам
files/                      исходные файлы, не изменялись
```

## Безопасность

Проект любительский. Накладка работает при высокой скорости, вибрациях и нагреве. Без проверки крепежа мастером, балансировки и контроля затяжки на дорогу не выезжать. Логотип Rotiform не копировать, требования к выступу колёс учитывать.

## Программы

Blender 5.3.0 · UltiMaker Cura 5.14.1 · FreeCAD 26.3.0 · Python `.venv` (numpy, trimesh, manifold3d, scipy, pillow) · Node.js + esbuild.
