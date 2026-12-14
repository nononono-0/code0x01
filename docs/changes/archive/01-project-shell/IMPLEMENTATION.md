# Как собрать каркас в UE 5.8

Это настройки, а не описание геймплея. Игровая логика проекта — только Blueprint. При создании не добавлять C++ модуль. Если шаблон всё же создал папку `Source`, в ней не писать геймплей: персонаж, виджеты, захват и материалы остаются блюпринтами.

Если пункт меню в 5.8 называется иначе, записать фактическое имя в `PLAN.md` и выставить то же значение.

Движок читает ключи ниже из `Config/DefaultEngine.ini`. Шаблон First Person уже записывает туда Lumen, виртуальные тени и distance fields. Пункт мастера Scalable эти строки не очищает: он меняет сглаживание (None на Scalable, TSR на Maximum), автоэкспозицию и размытие движения. Поэтому ключи правятся в файле до того, как редактору дают докомпилировать шейдеры.

## Рендер

Секция `[/Script/Engine.RendererSettings]`. Уже лежащие строки шаблона заменить, вторую копию с тем же ключом не оставлять.

| Ключ | Значение |
| --- | --- |
| r.DynamicGlobalIlluminationMethod | 0 (None) |
| r.ReflectionMethod | 0 (None) |
| r.Shadow.Virtual.Enable | 0 (Shadow Maps) |
| r.Nanite.ProjectEnabled | False |
| r.GenerateMeshDistanceFields | False |
| r.Lumen.HardwareRayTracing | False |
| r.RayTracing | False |
| r.MegaLights.EnableForProject | False |
| r.RayTracing.Shadows | False |
| r.AntiAliasingMethod | 0 (None). Значение 1 (FXAA) тоже годится |
| r.DefaultFeature.AutoExposure | False |
| r.DefaultFeature.AutoExposure.Method | 2 (Manual) |
| r.DefaultFeature.AutoExposure.Bias | 0 |
| r.DefaultFeature.MotionBlur | False |

`r.AntiAliasingMethod=4` — это TSR, его не оставлять. Смещение автоэкспозиции 0, потому что в этом шаблоне диапазон яркости расширенный и число является ступенью EV, а не старой шкалой «около 1».

После правки ini редактор перезапустить. Если глобальное освещение включить обратно в Lumen через интерфейс, редактор сам вернёт distance fields. Проверка C3 — эти ключи в файле после перезапуска.

Substrate не включать. Материал, сохранённый при включённом Substrate, потом рисуется неправильно.

## Карты

В шаблоне стартовая карта — `/Game/FirstPerson/Lvl_FirstPerson`. Рядом с ней лежит описание World Partition. До рабочей сессии обе карты проекта переключить на пустую карту движка, режим игры шаблона не трогать:

```
[/Script/EngineSettings.GameMapsSettings]
EditorStartupMap=/Engine/Maps/Entry.Entry
GameDefaultMap=/Engine/Maps/Entry.Entry
```

`GlobalDefaultGameMode` остаётся `/Game/FirstPerson/Blueprints/BP_FirstPersonGameMode.BP_FirstPersonGameMode_C`.

Дальше: File → New Level → Empty Level. Пункт Open World не выбирать. Сохранить как `Content/Maps/Apartment` и записать:

```
EditorStartupMap=/Game/Maps/Apartment.Apartment
GameDefaultMap=/Game/Maps/Apartment.Apartment
```

Снова перезапустить. Проект должен открыться уже на `Apartment`. У уровня GameMode Override пустой, чтобы взялся режим First Person из ini. World Partition на `Apartment` не создавать.

## Коробка и материал

Меш — `/Engine/BasicShapes/Cube`, коллизия у него уже есть.

- Пол 600×600×20. Верхняя грань на Z=0: у куба движка точка опоры в центре, поэтому сам куб стоит на Z=−10.
- Стены высотой 270 и толщиной 20 стоят на этой грани по периметру.
- Player Start в центре комнаты, Z=100, не внутри пола и не внутри стены.

Один материал `Content/Materials/M_BoxUnlit`: Surface, Opaque, Shading Model Unlit, постоянный серый цвет, без текстуры. Пока он компилируется, realtime вьюпорта выключен (Ctrl+R). Направленный свет не ставить, Build Lighting не жать.

## Масштаб

Окно Play около 1280×720. Scalability — Low, это настройка редактора на машине, не строка ini. Платформы Linux, Mac и мобильные не добавлять и под них шейдеры не компилировать. Секции, которые шаблон уже записал, не раздувать.

## Чего не делать в этом куске

Не открывать плагины Quixel, Fab, Bridge, Chaos destruction, MetaHuman, nDisplay. В `Apartment` не переносить акторы карты шаблона. Меш рук на персонаже шаблона можно оставить: приёмку 01 это не блокирует, в куске `03` он скрывается, если закрывает экран.
