# Как собрать каркас в UE 5.8

Это настройки, а не описание геймплея. Если пункт меню в 5.8 называется иначе, записать фактическое имя в `PLAN.md` и выставить то же значение.

## Рендер

Project Settings → Rendering, либо `Config/DefaultEngine.ini` в секции `[/Script/Engine.RendererSettings]`:

| Параметр | Значение |
| --- | --- |
| Dynamic Global Illumination Method | None |
| Reflection Method | None |
| Shadow Map Method | Shadow Maps, не Virtual Shadow Maps |
| Nanite | Support Nanite выключен |
| Generate Mesh Distance Fields | выключено |
| Lumen Hardware Ray Tracing | выключено |
| Ray Tracing | выключено |

После правки ini редактор перезапустить.

Anti-Aliasing можно оставить FXAA или выключить. TSR и тяжёлый temporal на слабой машине не обязательны.

Auto Exposure выключить (Exposure → Manual, значение около 1), чтобы серые Unlit-цвета не затемнялись «глазом» камеры. Для Unlit это почти не влияет, для будущего экрана монитора важно.

## Масштаб и карты

- Editor preferences: отключить автозапуск тяжёлых превью, если они включены.
- World Partition на уровне `Apartment` не создавать.
- Default map и Game default map: `Apartment`.
- Scalability при Play: Low.

## Чего не делать в этом куске

Не открывать плагины Quixel, Bridge, Chaos destruction, MetaHuman, nDisplay. Шаблонный манекен First Person, если он мешает и тянет сложный скелет, в куске `03` заменяется на камеру без тела. В куске `01` его можно оставить, если Play и так идёт: удаление манекена не блокирует приёмку.
