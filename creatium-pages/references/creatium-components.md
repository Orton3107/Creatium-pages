# Креатиум: разработка HTML-компонентов

3 ноября 2026

HTML-компонент Креатиума — это виджет `WidgetMetaHtml`. Его код (HTML, CSS, JS, CDN) и поля панели настроек хранятся в одном JSON, который редактор копирует и вставляет как текст (как вставить — глава 11, «Как вставлять»). Документ собран по экспортам демо «HTML-компонент» (4 настройки), рабочего компонента «Slick Slider by batvai» (24 настройки, встраивания, JS, CDN) и демо «HTML-секция» (глава 11). Всё, что помечено **[?]**, — предположение, которое нужно проверить; вопросы собраны в главе 9.

## 1. Структура JSON-экспорта

Экспорт — один JSON-объект в одну строку (файл можно назвать как угодно, содержимое не HTML). Каркас:

```json
{
  "uid": "umw0hgnbwvc2xgvthw2r",
  "className": "WidgetMetaHtml",
  "data": {
    "datamix":   { ... },
    "style":     { "handlers": "style",    "vals": { ... } },
    "settings":  { "handlers": "settings", "vals": { ... } },
    "state":     {},
    "embeds":    { ... },
    "templates": { ... },
    "cells":     { "query": {}, "variable": "table" }
  },
  "redactor": "4.4"
}
```

| Ключ | Что это |
| --- | --- |
| `uid` | Идентификатор экземпляра, 20 символов `[a-z0-9]`. Подходит любая случайная строка (проверено импортом, вопрос 11 гл. 9); в одном JSON uid должны различаться — генератор ставит `uid()`. «Дублировать» выдаёт новый uid |
| `className` | Тип виджета. `WidgetMetaHtml` = HTML-компонент. Во вложенных виджетах встречаются `WidgetImagedText`, `WidgetGrid`, `WidgetElements`, `WidgetElement`, `WidgetImage`, `WidgetText`, `WidgetButton` |
| `data.datamix` | Список модулей виджета с версией формата (глава 7) |
| `data.style` | Стили обёртки виджета: отступы, фон, рамка, тень (вкладка «Элемент»). Может содержать `tabs` и `toggles` — запомненное состояние панели; не обязательны (вопрос 12 гл. 9) |
| `data.settings` | Код и настройки компонента (главы 2–5) |
| `data.state` | Состояние из «JS-кода состояния в редакторе» (`meta_js_state`, гл. 2); в шаблоне доступно как `state`. Обычно `{}` |
| `data.embeds` | Содержимое слотов встраивания — вложенные виджеты (глава 6) |
| `data.templates` | Шаблоны элементов `text`, `icon`, `image` (глава 6) |
| `data.cells` | Подключение к таблице: `{"query": {…запрос…}, "variable": "table"}`; работает при `settings.vals.enable_query: true` (гл. 11, «Подключение к таблице») |
| `data.special_case` | Встречается в слайдере, значение `42`; не обязателен (вопрос 12 гл. 9) |
| `redactor` | Версия редактора, сейчас `"4.4"` |

## 2. Код компонента: `data.settings.vals`

Всё, что пишет разработчик на вкладках редактора кода, лежит в `data.settings.vals`. Редактор открывается под страницей, вкладки: Элемент · HTML · Встраивания · CSS · JS · CDN · Настройки.

| Ключ | Вкладка | Тип | Пример |
| --- | --- | --- | --- |
| `name` | плашка над виджетом | string | `"Slick Slider by batvai"` |
| `html` | HTML | string | `"<div class=\"owl-carousel\">[[cont]]</div>"` |
| `css` | CSS | string | `".owl-stage-outer { overflow: {{overflow}}; }"` |
| `meta_js` | JS | string | код скрипта (глава 3) |
| `meta_js_lazy` | JS | boolean | «Ленивое выполнение JS»: `true` — код запускается, когда элемент доскроллили (на сайте `data-lazy="true"`); у новых компонентов редактора по умолчанию `true`, в скилле — `false` |
| `meta_js_state` | JS | string | «JS-код состояния в редакторе (бета)»: работает **только в редакторе** — функция `(params, fastUpdate, fullUpdate)` возвращает `{initialState, eventListeners, reset}`; состояние хранится в `data.state`, в шаблоне — `state`, обработчики вешаются атрибутами `cr-on:click="имя"`. Для сайта не нужен, оставляй `""` |
| `meta_cdn` | CDN | string[] | `["https://cdn.jsdelivr.net/npm/owl.carousel@2.3.4/dist/owl.carousel.min.js"]` |
| `embeds` | Встраивания | object[] | `[{"name":"cont","type":"cont"}]` |
| `tabs` | Настройки (вкладки панели) | object[] | `[{"id":"main","name":"Главные"}, …]` |
| `variables` | Настройки (поля) | object[] | глава 4 |
| `enable_query` | Элемент | boolean | «Включить подключение к таблицам» (гл. 11) |
| `encapsulation` | CSS | boolean | «Включить инкапсуляцию стилей», по умолчанию `true` (ключ можно не писать). `false` — CSS без префикса, действует на всю страницу (проверено) |
| `meta_cdn_sequentially` | CDN | boolean | «Метод загрузки скриптов»: `false` параллельно (по умолчанию), `true` последовательно — для зависимых библиотек. Стили CDN всегда параллельно; JS компонента ждёт загрузки CDN |
| `query_scheme` | Элемент | string | «Формат данных»: `"v0.1"` / `"v0.2"` (по умолчанию) |

Важно для ручной правки: `html`, `css` и `meta_js` — обычные JSON-строки, поэтому кавычки экранируются как `\"`, переносы строк — как `\n`.

### Шаблонизатор: `{{…}}` и `<% … %>`

HTML и CSS проходят через шаблонизатор до вывода на страницу. Каждая настройка доступна в нём как переменная по своему `macros`, и во вкладке HTML, и во вкладке CSS: `border-radius: {{radius}}px;`, `color: {{textcolor}};`. Цвет подставляется готовым CSS-цветом (в панели он показан как `rgb(255, 0, 187)`), число — без единиц, поэтому `px` и `%` дописываются вручную.

**Подстановка `{{выражение}}`.** Внутри скобок — JS-выражение, а не только имя:

```css
padding: {{vpadding_x_all}}px 0;
box-shadow: 0 {{shadow / 3}}px {{shadow}}px 0 {{colorg1.a_set(shadow_alpha/100).l_dec(shadow_dark/100)}};
transform: scale({{1 + hover_grow / 1000}});
width: {{size_x_all * (icon_size / 100)}}px;
```

**Условия `<% … %>`.** Синтаксис как у `_.template` из lodash/underscore: внутри — обычный JS.

```css
<% if (overflow == 'hidden') { %>
.shadow--right { width: {{widthhadow}}%; }
<% } else if (overflow == 'visible') { %>
.shadow--right { width: 0; }
<% } %>
```

Работает и в HTML:

```html
<% if (icon_img == 'icons') { %>
  <span class="ico"><cr-embed name="icon"></cr-embed></span>
<% } %>
```

**Встроенная переменная `{{_uid}}` даёт разные значения в HTML и CSS.** В HTML подставляется uid виджета (`umw0qbgxwfpvx6fsa05v`), в CSS — короткий класс стилей (`css3`). Поэтому связывать через него HTML и CSS нельзя: `class="box-{{_uid}}"` и `.box-{{_uid}}` не совпадут. В CSS он подходит для уникальных имён `@keyframes {{_uid}}_pulse`.

**Переменные из `<% %>` не видны в `{{ }}`.** Код `<% var h = height_x_all; %> height: {{h}}px;` падает с ошибкой «h is not defined». В `{{ }}` доступны только настройки и `_uid`, поэтому выражение пишут целиком: `{{height_x_md !== null ? height_x_md : height_x_all}}`.

**Шаблонизатор не пропускает комментарии.** `{{…}}` и `<% … %>` внутри `/* */` и `<!-- -->` тоже выполняются. Пустые фигурные скобки в комментарии дают ошибку «Unexpected token ')'» вместо компонента. Не пишите эти скобки в комментариях.

### Что получается на опубликованной странице

Проверено на компоненте «Вертикальный слайдер» (исходник опубликованной страницы):

```html
<div class="node widget-metahtml widget css2">
  <div class="metahtml css3">
    <script data-name="125923245" data-lazy="false" data-cdn="[&quot;&quot;]"
            data-static-params="{&quot;speed&quot;:500, …}" class="component-js-fn">
      function _component_js_125923245(page, el, params) { …ваш meta_js… }
    </script>
    …ваш HTML после шаблонизатора…
  </div>
</div>
```

- **JS** оборачивается в `function (page, el, params)`: `page` (JS API) доступен сразу, `cr.api` не нужен.
- **`params`** берётся из `data-static-params` и содержит только настройки с `useInJs: true`. `meta_js_lazy` → `data-lazy`, `meta_cdn` → `data-cdn`.
- **`el`** — блок `.metahtml.cssN` с вашим HTML.
- **Встраивание `[[cont]]`** рендерится как `<div class="cont">`, а каждый виджет внутри — как `<div class="node widget-… widget cssN">`.
- **Цвет** выводится как `rgb(22, 102, 241)`, `{{color.a_set(0.3)}}` → `rgba(22, 102, 241, 0.3)`. Глобальный цвет по умолчанию (`source: "global"` без id) — синий акцент сайта.
- **`uid`** при вставке генерируется заново: в JSON можно писать любой.

### Служебные приёмы в HTML и CSS

- `<style class="only-for-editor">…</style>` и элементы с классом `only-for-editor` видны только в редакторе. Слайдер так показывает рамку вокруг слотов и заглушки точек навигации.
- `.redactor .popover.settings { min-width: 535px !important; }` в такой «редакторной» стилевой вставке расширяет панель настроек компонента.
- Классы `.screen-xs`, `.screen-sm`, `.screen-md` стоят на предке компонента и показывают текущий брейкпоинт: `.screen-xs .button-546 { font-size: {{size_x_xs}}px; }`.
- **CSS компонента изолирован автоматически** (проверено на опубликованной странице). Каждый селектор получает префикс экземпляра: `.vs .vs-viewport` → `.metahtml.css3 .vs .vs-viewport`; `.screen-xs .vs` → `.screen-xs .metahtml.css3 .vs`. Пишите простые классы без своих префиксов: два экземпляра с разными настройками друг другу не мешают. Комментарии `/* */` попадают на страницу как есть.

### Режим редактора: класс `only-for-editor`

Всё с классом `only-for-editor` — элементы и `<style class="only-for-editor">` — видно в редакторе и **вырезается при публикации** (на опубликованной странице слайдера нет ни одного вхождения). Лучший приём — пустая **метка** перед корнем компонента и правила через соседний селектор (из компонента «Уведомления Cookies»):

```html
<div class="only-for-editor"></div>
<div class="cookies">[[cont]]</div>
```

```css
.cookies { position: fixed; bottom: 0; left: 20px; display: none; }   /* на сайте */
.only-for-editor + .cookies { position: relative; display: block; }    /* в редакторе */
```

Чем это лучше `<style class="only-for-editor">`:

- правила лежат в CSS компонента и изолируются префиксом — не задевают другие компоненты в редакторе;
- в них работают `{{макросы}}` и `<% условия %>`;
- достаточно добавить `.only-for-editor ~` перед селектором: специфичность выше, `!important` нужен только против inline-стилей виджетов.

Типичные задачи: показать скрытое (фиксированные баннеры, окна), разложить слайды столбиком, показать заглушки вместо элементов, которые создаёт JS (JS в редакторе не работает).

## 3. JS компонента

**JS работает только на опубликованной странице.** В редакторе скрипт не выполняется, поэтому компонент в редакторе должен нормально выглядеть без JS: для этого служат стили и заглушки `only-for-editor`. Поведение проверяйте после публикации.

Скрипт лежит в `meta_js` и выполняется для каждого экземпляра компонента. В области видимости есть:

| Имя | Что это |
| --- | --- |
| `el` | Корневой DOM-элемент этого экземпляра. Искать свои элементы нужно через него: `el.querySelector('.owl-carousel')` |
| `params` | Объект со значениями настроек, у которых `useInJs: true`: `params.margin` → `10`, `params.autoplay` → `false`, `params.butname` → `"kek"` |
| `$` | jQuery, подключён на странице. Слайдер вызывает `$(owlEl).owlCarousel({…})` |

Типы значений в `params`: `number` → число, `checkbox` → boolean, `string` и `btngroup` → строка. Незаданный адаптивный вариант (`items_x_md` и т.п.) приходит как `null` или `undefined`, поэтому слайдер пишет `(params.items_x_md == undefined) ? params.items_x_all : params.items_x_md`.

**Внешние библиотеки.** Подключаются ссылкой во вкладке CDN (`meta_cdn`) и доступны в `meta_js` сразу. Можно также грузить ES-модули через `import("https://…")`.

**API страницы.** Для работы с виджетами страницы (попапы, формы, корзина, слайдеры, спойлеры) есть [Creatium JS API](https://docs.creatium.io/js-api): `cr.api(function (page) { … })`. Справочник — в главе 10.

**Подводные камни из слайдера:**

- `document.querySelector('.shadow--right')` и `$('.owl-prev')` ищут по всей странице. Если на ней два слайдера, они будут управлять чужими элементами. Используйте `el.querySelector(…)` и `$(el).find(…)`.
- Компоненты, которые грузят код со стороннего сервера (слайдер импортирует `creatium-backend.uplinestudio.io/…` и показывает «Компонент заблокирован», если тот недоступен), перестанут работать, когда сервер отключат.

## 4. Настройки (`variables`)

Каждый элемент `variables` — это строка на вкладке «Настройки» и поле в панели, которая открывается по клику на компонент. Порядок в массиве = порядок полей (строки перетаскиваются за ⠇).

### Общие поля

| Поле | Тип | Значение |
| --- | --- | --- |
| `macros` | string | Имя переменной в шаблонизаторе и ключ в `params` |
| `name` | string | Подпись поля в панели (у `info` — жирный заголовок, может быть пустым) |
| `type` | string | Тип поля, см. справочник ниже |
| `value` | зависит от `type` | Текущее значение (оно же значение по умолчанию при вставке) |
| `tab` | string | `id` вкладки из `tabs` |
| `useInJs` | boolean | Передавать значение в JS через `params` |
| `showCondition` | string | JS-выражение над `macros` других настроек, `""` = показывать всегда |

### Справочник по типам

**17 типов** — полный список меню «Добавить настройку» (код редактора; выходы проверены на сайте 12.11.2026 тестовой HTML-секцией). В шаблоне `{{x}}` — всегда готовая строка; в JS (`useInJs: true`) — см. последний столбец.

| `type` | В меню («Добавить настройку») | Доп. поля | Формат `value` | В шаблоне `{{x}}` | В JS `params.x` |
| --- | --- | --- | --- | --- | --- |
| `string` | TextInput (Текстовое поле) | — | `"kek"` | строка | строка |
| `textarea` | Textarea (Текстовое поле, многострочное) | — | `"…"` | строка | строка |
| `dynamicstring` | DynamicTextInput (Текстовое поле с переменными) | — | AST с узлами `Code` и `Variable` ({x}) | строка с подставленными переменными (проверено: `promo={x: ?promo}` → `promo=Abc` на сайте; в редакторе — значение из «Данные → Адресная строка») | **объект** `{toString}` — бери `String(params.x)` (в `JSON.stringify` даёт `{}`); значение считается в браузере |
| `number` | Slider (Ползунок) | `min`, `max` | число; `null` = не задано | число | число. **Шаг всегда 1**, дробных значений нет |
| `checkbox` | Checkbox (Галочка) | — | `true` / `false` | boolean | boolean |
| `select` | Dropdown (Выпадающий список) | `values` `{ключ: подпись}` | ключ | ключ | ключ |
| `btngroup` | Группа кнопок | `values` | ключ | ключ | ключ |
| `radiolist` | RadioList (Список переключателей) | `values` | ключ | ключ | ключ |
| `checkboxlist` | CheckboxList (Список галочек) | `values` | массив ключей | список | массив |
| `color` | ColorPicker (Цвет) | — | объект цвета (гл. 7) | `rgb(…)`/`rgba(…)` + методы (гл. 7) | строка `rgb(…)` |
| `font` | FontPicker (Шрифт) | — | `"font-header"` / `"font-text"` / имя шрифта | готовый список `font-family`: `'TTNorms Medium',sans-serif` → `font-family: {{fnt}};` | та же строка |
| `image` | ImageLoader (Загрузка изображения) | — | `{"datamix":{"img":"4.4"},"file":URL,"size":[w,h]}` | URL **с хвостом** `#%7B"size":[w,h],"quality":8%7D` — в `url()` и `src` работает (фрагмент игнорируется), но для сравнения строк отрезай по `#` | та же строка |
| `info` | Info (Подсказка) | `message` — HTML | — | текст `message` | — |
| `queryfieldone` | QueryFieldOne (Колонка таблицы) | — | id колонки `"name_item"` | id колонки | строка; колонка попадает в `data` |
| `queryfieldmany` | QueryFieldMany (Список колонок) | — | массив id; `["..."]` — все колонки | `name_item,price_item` | массив; колонки попадают в `data` |
| `formula` | FormulaInput (Формула) | — | строка формулы `"2 * 21"` (гл. 20) | результат: `42` | **объект** `cr.api.v1.Formula` — значение `params.x.evaluate()` (бросает ошибку при ошибке формулы) |
| `scenariopicker` | ScenarioPicker (Выбор сценария) | — | сценарий (не проверялся) | — | — |

**Встроенные переменные шаблона** (есть всегда, без настроек; проверено): `{{_textcolor}}` — контрастный цвет текста для фона секции (`rgb(51,51,51)` на светлом фоне; объект цвета с методами), `{{_colorside}}` — `light` / `dark`, `{{_uid}}` — уникальный класс экземпляра (тот же, что `.metahtml.<uid>`), `{{_is_production}}` — `false` в редакторе, `true` на сайте, `{{state}}` — состояние `meta_js_state`. В JS помимо `page`, `el`, `params` есть `data` (результат запроса к таблице или `null`).

**CSS-переменных палитры и шрифтов на сайте нет** (проверено: в HTML и CSS сайта нет `--…` для цветов/шрифтов и нет глобальных классов `font-*`). Цвета и шрифты сайта в CSS компонента — только через настройки (`color` с `source: "global"`, `font: "font-header"`) или `{{_textcolor}}`.

Примечания:

- **info.** `message` — произвольный HTML: `<li>`, `<span>`, даже `<iframe>` и `<style>`. Нужен для инструкций и блоков «Информация».
- **select / btngroup.** Порядок вариантов = порядок ключей в `values`.
- **image.** В панели видно «Источник: Загруженное» и «Качество: 8», хотя в `value` только `file` и `size`. Значит, у остальных полей есть умолчания.

### Адаптивные настройки (`_x_all/_x_md/_x_sm/_x_xs`)

Если завести 4 настройки с одинаковым `name` и `macros` вида `<имя>_x_all`, `<имя>_x_md`, `<имя>_x_sm`, `<имя>_x_xs`, панель склеит их в одно поле с переключателем «для всех устройств». Так сделано «Кол-во блоков на экране» в слайдере.

```json
{"macros":"items_x_all","name":"Кол-во блоков на экране","type":"number","min":1,"max":6,"value":3,   "useInJs":true,"tab":"main","showCondition":""},
{"macros":"items_x_md", "name":"Кол-во блоков на экране","type":"number","min":1,"max":6,"value":null,"useInJs":true,"tab":"main","showCondition":""},
{"macros":"items_x_sm", "name":"Кол-во блоков на экране","type":"number","min":1,"max":6,"value":null,"useInJs":true,"tab":"main","showCondition":""},
{"macros":"items_x_xs", "name":"Кол-во блоков на экране","type":"number","min":1,"max":6,"value":null,"useInJs":true,"tab":"main","showCondition":""}
```

`null` значит «как у старшего брейкпоинта». В CSS это проверяют условием `<% if (size_x_xs !== null) { %> .screen-xs … <% } %>`, в JS — через `== undefined`.

### Условия показа (`showCondition`)

JS-выражение над `macros` других настроек. Поле видно, когда выражение истинно:

| `showCondition` | Когда видно поле |
| --- | --- |
| `"autoplay"` | включена галочка `autoplay` |
| `"overflow == 'hidden'"` | в `btngroup` выбран вариант `hidden` |
| `"widthhadow && overflow == 'hidden'"` | `widthhadow` не 0 и выбран `hidden` |
| `"sost == \"ob\""` | выбран вариант `ob` (кавычки внутри экранируются) |

### Вкладки панели (`tabs`)

`[{"id":"main","name":"Главные"}, {"id":"ulls2kjty6lzb57rrodd","name":"Прокрутка"}]`. `id` бывает осмысленным (`main`, `size`, `border`, `fx`) или случайным из 20 символов — редактор генерирует его при создании вкладки. Настройка попадает на вкладку по полю `tab`.

## 5. Пример: как устроен Slick Slider

Слайдер — обёртка над [Owl Carousel 2.3.4](https://cdn.jsdelivr.net/npm/owl.carousel@2.3.4/dist/owl.carousel.min.js). Пользователь собирает слайды и кнопки обычными виджетами внутри слота `cont`, а компонент превращает их в карусель.

1. **HTML** — контейнер со слотом и две тени по краям: `<div class="owl-carousel zero-height">[[cont]]</div>`.
2. **Встраивание `cont`** содержит обычные виджеты: сетку `WidgetGrid` с двумя кнопками и точками и блок `WidgetElements` с карточками-слайдами.
3. **Связь через классы.** Каждой карточке пользователь ставит класс `slide-block` (вкладка «Элемент» → классы), кнопкам — `but-prev kek` и `but-next kek`, где `kek` — значение настройки «Класс слайдера» (`butname`). Инструкция об этом выведена в панель через `info`.
4. **JS** находит `el.querySelector('.owl-carousel')` и запускает `owlCarousel({ nestedItemSelector: 'slide-block', margin: params.margin, items: params.items_x_all, … })`. Кнопки слайдер ищет как `$('.but-prev.' + params.butname + ' button')`.
5. **CSS** подстраивает DOM встроенных виджетов: `.owl-item > .widget-element > .widget-element.wrapper > .cont > .slide-block { height: 100%; }`.
6. **Настройки** разложены по трём вкладкам: «Главные», «Прокрутка», «Информация».

## 6. Встраивания, шаблоны, данные

Встраивание — это слот, в который пользователь редактора кладёт обычные виджеты Креатиума внутрь компонента.

**1. Объявить слот** во вкладке «Встраивания» (`settings.vals.embeds`):

```json
"embeds": [{"name": "cont", "type": "cont"}]
```

**2. Вывести слот в HTML** — одним из двух синтаксисов:

```html
<div class="owl-carousel">[[cont]]</div>
<span class="ico"><cr-embed name="icon"></cr-embed></span>
```

**3. Содержимое слота** хранится в `data.embeds.<name>`:

```json
"embeds": {
  "cont": {
    "datamix": {"cont": "4.4"},
    "sources": [ { "uid": "…", "className": "WidgetGrid", "data": { ... }, "redactor": "4.4" }, ... ],
    "tplname": "cont"
  }
}
```

**Важно:** ключ в `data.embeds` — имя слота (`header`), а `tplname` — его **тип** (`text`, `icon`, `cont`), т.е. имя шаблона из `data.templates`. Например, слот `{"name":"header","type":"text"}` хранится как `"header": { …копия templates.text…, "tplname": "text" }`. Если написать `"tplname": "header"`, редактор при вставке падает с ошибкой «Cannot read properties of undefined (reading 'datamix')».

### Типы встраиваний

| `type` | В редакторе | Что кладётся |
| --- | --- | --- |
| `cont` | Контейнер для компонентов | любые виджеты, `sources` — массив |
| `text` | «Редактируемый текст» | редактируемый текст по шаблону `templates.text` |
| `icon` | «Настраиваемая иконка» | SVG-иконка по шаблону `templates.icon` |
| `image` | «Загружаемая картинка» | картинка по шаблону `templates.image` |

Это полный список из меню «Добавить встраивание» (по коду редактора 12.11.2026). Имя встраивания — только `a-z`, `0-9`, `_`, начинается с буквы, не повторяется. Слот `cont` в HTML можно поставить только один раз: второй `[[cont]]` с тем же именем редактор удаляет.

### Текст во встраивании: `WidgetText`

Шаблоны нативных виджетов лежат в `assets/widgets/`: `text.json` (`WidgetText`), `image.json` (`WidgetImage`), `button.json` (`WidgetButton`). Образцы экспортов пользователя — `samples/`, сгенерированные примеры — `examples/`.

Тексты секций и компонентов кладутся не строкой в HTML, а нативным текстовым виджетом в слот `cont` — тогда пользователь форматирует их штатным редактором Креатиума. У каждого текста свой слот с уникальным именем: `[[title]]`, `[[subtitle]]`, для спойлера — `[[sp_title]]` и `[[sp_text]]`. Слоты объявляются в `embeds` с `"type": "cont"`, виджеты лежат в `data.embeds.<имя>.sources`.

Формат `WidgetText` (шаблон `assets/widgets/text.json`):

```json
{"uid":"…","className":"WidgetText","data":{
  "datamix":{"nodebg":"4.4","widgetpaddings":"4.4","widgetborders":"4.4","widgetshadow":"4.4","widgetfx":"4.4","widgetparameters":"4.4","widgetadaptive":"4.4"},
  "style":{"handlers":"style","vals":{}},
  "text":{"datamix":{"html":"4.4"},
    "html":{"datamix":{"ast":"4.4"},"children":[{"type":"Code","code":"Заголовок секции"}]},
    "tag":"h2",
    "lg":{"font":"font-header","size":48,"intervals":{"leading":1.1,"tracking":0},"color":{…}},
    "md":{"color":{…}}, "sm":{"color":{…}},
    "xs":{"override":{"align":true,"font":false,"weight":false,"size":true,"intervals":false,"columns":false,"color":false},
          "align":"center","size":38,"color":{…}}}},
 "redactor":"4.4"}
```

- `tag` — HTML-тег текста (`h1`–`h6`, `p`, `div`); `html` — текст в AST.
- `lg` — базовые параметры (`font`: `font-header` = шрифт заголовков сайта, `size`, `intervals.leading`/`tracking`, `align`); `md`/`sm`/`xs` — брейкпоинты, `override` перечисляет, что переопределено на этом брейкпоинте.
- Цвет `{"datamix":{"color":"4.4"},"data":[0,0,0,1],"source":"contrast","contrast":{"type":"frontcolor"},"inherit":false,"opacity":1}` — контрастный к фону секции.
- В скилле: `text("Заголовок секции", "h2", size=48, size_xs=38, align_xs="center")` даёт ровно этот JSON.
- **[?]** Значение `font` для основного шрифта текста не проверено — для `p` его не задаём.

### Кнопка во встраивании: `WidgetButton`

Шаблон `assets/widgets/button.json`. Главное в `data.settings.vals`:

| Ключ | Значение |
| --- | --- |
| `contentText` | текст кнопки (AST) |
| `contentIcon`, `contentImage` | иконка (`"fas fa-flag"`) и картинка кнопки |
| `btnColor` | цвет кнопки, по умолчанию `{"source":"global"}` — акцент сайта; `textColor`, `bgColor`, `borderColor` по умолчанию вычисляются от него (`source: "special"`/`"contrast"`) |
| `borderWidth*`, `borderRadius*` | рамка и скругление по сторонам/углам |
| `padTop/Bottom/Left/Right` | внутренние отступы кнопки (8/8/24/24) |
| `effectsHover*`, `effectsActive*` | цвета при наведении и нажатии |
| `action` | действие: `"modal"` — встроенное окно `data.modal` (шаблон), `"send"` — отправка формы. При генерации не меняется: действие пользователь выбирает в панели кнопки |
| `link` | адрес (AST) |
| `js` | код для действия-скрипта; в шаблоне демо-`alert`, при генерации очищается |

Во встроенном окне шаблона (`data.modal`, слот `container2`) лежит стандартная форма `WidgetForm2` с нативными полями `WidgetField` и кнопкой отправки — она отправляет заявки штатно; `button()` очищает её демо-`alert` в `js`.

`data.modal`, `data.sidemenu`, `data.popover` — встроенные окна кнопки (их HTML описан выше). В скилле: `button("Записаться", radius=8)`.

### DOM встроенных виджетов

Слот `[[cont]]` рендерится как элемент с классом `cont`, внутри — виджеты: `.cont > .widget-element.widget`. У составных виджетов есть обёртка `.widget-element.wrapper > .cont`. Классы, которые пользователь задал во вкладке «Элемент», хранятся в `data.style.vals.classes` в AST-формате и попадают на элемент виджета:

```json
"classes": {"datamix":{"ast":"4.4"},"children":[{"type":"Code","code":"but-prev kek"}]}
```

### Виджет «Картинка» (`WidgetImage`) во встраиваниях

Удобный демо-контент для слайдеров и галерей. Ключевые поля `data.settings.vals`:

| Поле | Значения |
| --- | --- |
| `src` | `{"datamix":{"img":"4.4"},"file":"https://…/image.jpg","size":[2260,688]}` |
| `type` | `"normal"` — обычная картинка (`size_x_*` — ширина в %), `"bg"` — картинка-фон с высотой `height_x_*` в px |
| `bgsize` | `"cover"` / `"contain"` |
| `normalradius` / `roundradius` | скругление, px / % |
| `align_x_*` | `"center"` и т.п. |
| `action`, `link`, `newtab`, `nofollow`, `download`, `group` | клик по картинке (`"none"` — ничего) |
| `alt`, `title` | AST-текст |
| `effectType`, `effectColor`, `effectAlpha`, `effectScale` | эффект при наведении |

На странице картинка-фон рендерится как `.node.widget-image … .bgimage` (внутри `img` абсолютно на всю площадь). Чтобы растянуть её на высоту слайда, JS компонента задаёт `.bgimage` нужную `height`; в редакторе остаётся высота из `height_x_all`.

### HTML-вид кнопки (`WidgetButton` с `viewType: "metahtml"`)

Обычной кнопке можно дать свой HTML, CSS, JS и настройки — тот же формат, что у компонента. Специальные атрибуты:

- `cr-button-root` — корневой элемент кнопки;
- `cr-button-content` — сюда подставляется текст кнопки;
- `<cr-embed name="icon">` — слот иконки.

JS у такой кнопки хранится в ключе `js`, а не `meta_js` **[?]**.

### HTML-вид окон кнопки: `modal`, `sidemenu`, `popover`

У `WidgetButton` есть три встроенных окна — `data.modal` (всплывающее окно), `data.sidemenu` (боковое меню), `data.popover` (всплывающая панель). У каждого свои `html`, `css`, `variables`, `embeds` в том же формате, что у компонента, плюс параметры окна (`width_x_all`, `duration`, `backColor`). Специальные атрибуты и переменные:

| Что | Значение |
| --- | --- |
| `cr-modal-root` | корень окна; при открытии получает класс `is-active`, при закрытии — `is-hiding` |
| `cr-modal-close` | кнопка закрытия |
| `cr-modal-spacer` | распорка в боковом меню |
| `cr-modal-arrow` | стрелка панели |
| `<cr-embed name="…" colorside="bgcolor.colorside()">` | слот; `colorside` сообщает вложенным виджетам, светлый или тёмный фон, для контрастного текста |
| `{{_duration}}` | длительность анимации окна, мс |
| `{{_side}}` | сторона бокового меню (`'left'` или другая) |

Атрибут `colorside` на `cr-embed`, вероятно, работает и в компонентах **[?]**. А чтобы JS нашёл вложенный виджет, ему можно задать id в `data.style.vals.id` (AST): `{"datamix":{"ast":"4.4"},"children":[{"type":"Code","code":"accept-cookies"}]}`.

### Шаблоны (`data.templates`)

Шаблон — значение по умолчанию для нового встраивания соответствующего типа (по коду редактора: `templates.cont/text/icon/image` копируются в новый слот). Имя шаблона повторяется в поле `tplname`.

| Шаблон | Обработчик | Содержимое по умолчанию |
| --- | --- | --- |
| `text` | `datamix.html` | Текст «Редактируемый текст», тег `p`, контрастный цвет на всех брейкпоинтах |
| `icon` | `rawsvgicon` | SVG-иконка (звезда `controls-33.svg`), в `vals.src.svg` — сырой SVG |
| `image` | `rawimage` | Картинка 477×500, в `vals.src` — `file` и `size` |

### Данные (`data.cells`, `enable_query`)

В обоих примерах выключено: `cells = {"query":{}, "variable":"table"}`, `enable_query = false`, `query_scheme = "v0.2"`. Как включить подключение к таблице и получить строки в JS — гл. 11, «Подключение к таблице» (проверено).

## 7. Служебные форматы

Эти форматы повторяются по всему экспорту. При написании компонента обычно достаточно скопировать их из рабочего экспорта без изменений.

### `datamix`

Словарь `модуль: версия`. Объявляет, какие обработчики применять к объекту. У `WidgetMetaHtml`:

| Модуль | Что делает (по названию) |
| --- | --- |
| `nodebg` | Фон виджета |
| `widgetpaddings` | Внутренние отступы |
| `widgetborders` | Рамка и скругление |
| `widgetshadow` | Тень |
| `widgetfx` | Анимация появления и hover |
| `widgetparameters` | ID, классы, условия показа |
| `widgetadaptive` | Видимость по устройствам |
| `metahtml` | Логика HTML-компонента |
| `repeater` | Повторение по данным |

Вложенные значения тоже несут свой `datamix`: `{"color":"4.4"}`, `{"img":"4.4"}`, `{"html":"4.4"}`, `{"ast":"4.4"}`, `{"cont":"4.4"}`, `{"icon":"4.4"}`, `{"condition":"4.4"}`.

### Стили обёртки (`data.style.vals`)

Хранятся только изменённые значения: в слайдере это нулевые `padTop/padBottom/padLeft/padRight_x_all`. Полный набор ключей виден у вложенного виджета:

- **Отступы:** `padTop|padBottom|padLeft|padRight` + `_x_all | _x_md | _x_sm | _x_xs`, `null` = как у старшего брейкпоинта.
- **Фон:** `bgType` (`clear`, …), `bgImage*`, `bgVideo*`, `bgColor*`, `bgGradient*`, `bgParticles*`.
- **Рамка:** `borderWidth`, `borderRadius`, `borderStyle`, `borderColor`.
- **Тень:** `shadow`, `shadowInset`, `shadowX`, `shadowY`, `shadowBlur`, `shadowScale`, `shadowColor`, `shadowAlpha`.
- **Эффекты:** `wow`, `wowType` (`fadeIn`), `wowDelay`, `hover`, `hoverType` (`hvr-grow-mini`).
- **Параметры:** `id`, `classes` (в AST-формате), `showOnXs|Sm|Md|Lg`, `showToMembers`, `showToGuests`, `showCondition`.

### Цвет

```json
{
  "datamix": {"color": "4.4"},
  "data": [0, 0, 0, 1],
  "global": {"id": 0, "transform": [["l", "rel", 0]]},
  "variable": {"source_id": "", "id": "5049", "transform": [], "basic": [1, 1, 0.5, 1]},
  "source": "variable-site",
  "contrast": {"type": "frontcolor"},
  "router": "color"
}
```

- `data` — цвет в HSLA, все четыре значения в диапазоне 0–1: `[0,0,0,1]` — чёрный, `[0,0,1,1]` — белый, `[1,1,0.5,1]` — красный. Альфа может отсутствовать (`[0,0,0]`). **Это HSL** (подтверждено в гл. 16 и 21).
- `source` — откуда брать цвет: `self` (свой, из `data`), `global` (цвет палитры сайта номер `global.id`), `variable-site` (переменная сайта номер `variable.id`), `contrast` (контрастный к фону), `parent` (от родителя), `special` (из списка `specials` виджета, например «Как фон, но темнее»). Без `source` — свой цвет из `data`.
- `transform` — модификации цвета: `["l","rel",0]`, `["l","dec",0.2]` (темнее), `["l","inc",0.1]` (светлее).
- **Методы в шаблоне:** `.a_set(x)` — задать прозрачность 0–1; `.l_dec(x)` — уменьшить светлоту; `.l_inv(x)` — инвертировать светлоту (`l_inv(1)` — контрастный текст на этом фоне, `l_inv(0.1)` — лёгкая рамка); `.colorside()` — светлая или тёмная сторона (для атрибута `colorside` у `cr-embed`). Вызовы цепляются: `{{colorg1.a_set(0.5).l_dec(0.1)}}`. Вывод — `rgb(…)` / `rgba(…)`. **Полный список** (код редактора, проверено на сайте 12.11.2026): `h_`, `s_`, `l_`, `a_` × `set` / `inc` / `dec` / `inv` — 16 методов (`h` — тон 0–1, `s` — насыщенность, `l` — светлота, `a` — прозрачность), плюс `.colorside()` → `"dark"` / `"light"`. Пример: `rgb(22,102,241)` → `.l_inv(1)` = `rgb(255,255,255)`, `.a_set(0.3)` = `rgba(22,102,241,0.3)`, `.h_inc(0.5)` = `rgb(201,22,241)`, `.s_set(0)` = `rgb(132,132,132)`, `.colorside()` = `dark`.
- Прозрачность часто хранится отдельным ключом: `bgColor_Alpha`, `shadowAlpha`, `opacity`. Фон виджета цветом: `bgType: "color"` + `bgColor` + `bgColor_Alpha`.

### Текст (AST)

Редактируемый текст и классы хранятся деревом узлов:

```json
{"datamix": {"ast": "4.4"}, "children": [{"type": "Code", "code": "Заголовок"}]}
```

Узлы: `Code` (сырой текст или HTML) и `Variable` (переменная {x}: `source` = `variable-site`, `get-parameter`, `formula`, `variable-table`… — гл. 19, 20, 25).

### Брейкпоинты

Четыре уровня: `lg` (десктоп) · `md` · `sm` · `xs` (телефон). В стилях и настройках они выглядят как суффиксы `_x_all/_x_md/_x_sm/_x_xs`, на странице — как классы `.screen-md/.screen-sm/.screen-xs`. В типографике — как объекты `lg/md/sm/xs` с флагами `override` (`align`, `font`, `size`, `intervals`, `columns`, `color`): `false` = брать значение старшего брейкпоинта. Ширина контента по брейкпоинтам — в экспорте страницы: `globals.screenSizes = {"xs": 290, "sm": 738, "md": 962, "lg": 1170}`, отступ по краям на телефоне `screenXsPadding: 15`. Холст зеро-блока: 1200 / 960 / 720 / 320 px (глава 14). **[?]** Ширины окна, при которых переключаются брейкпоинты.

## 8. Минимальный компонент

Шаблон ниже пока **не проверен вставкой** в редактор. Бейдж с текстом, цветом и скруглением из настроек, плюс слот для любых виджетов под ним:

```json
{
  "uid": "badge000000000000001",
  "className": "WidgetMetaHtml",
  "data": {
    "datamix": {"nodebg":"4.4","widgetpaddings":"4.4","widgetborders":"4.4","widgetshadow":"4.4",
                "widgetfx":"4.4","widgetparameters":"4.4","widgetadaptive":"4.4","metahtml":"4.4","repeater":"4.4"},
    "style": {"handlers":"style","vals":{}},
    "settings": {"handlers":"settings","vals":{
      "name": "Бейдж",
      "html": "<span class=\"badge\">{{label}}</span>\n<div class=\"badge-body\">[[cont]]</div>",
      "css": ".badge { display:inline-block; padding:4px 12px; border-radius:{{radius}}px; background:{{bg}}; color:#fff; }\n<% if (upper) { %>.badge { text-transform: uppercase; }<% } %>",
      "meta_js": "el.querySelector('.badge').addEventListener('click', function () { console.log(params.label); });",
      "meta_js_lazy": false,
      "meta_js_state": "",
      "embeds": [{"name":"cont","type":"cont"}],
      "meta_cdn": [""],
      "tabs": [{"id":"main","name":"Главные"}],
      "variables": [
        {"macros":"label","name":"Текст","type":"string","value":"Новинка","tab":"main","useInJs":true,"showCondition":""},
        {"macros":"bg","name":"Фон","type":"color","value":{"datamix":{"color":"4.4"},"source":"global"},"tab":"main","useInJs":false,"showCondition":""},
        {"macros":"radius","name":"Скругление","type":"number","min":0,"max":30,"value":12,"tab":"main","useInJs":false,"showCondition":""},
        {"macros":"upper","name":"Заглавные буквы","type":"checkbox","value":false,"tab":"main","useInJs":false,"showCondition":""}
      ],
      "enable_query": false,
      "query_scheme": "v0.2"
    }},
    "state": {},
    "embeds": {"cont": {"datamix":{"cont":"4.4"},"sources":[],"tplname":"cont"}},
    "templates": {},
    "cells": {"query":{},"variable":"table"}
  },
  "redactor": "4.4"
}
```

Что проверить при вставке:

- `uid` — любая случайная строка из 20 символов `[a-z0-9]` (проверено). `templates` бери из `scripts/creatium.py` (`templates()`); пустые `templates` не проверялись **[?]**.

## 9. Вопросы, на которые нужно ответить


Обновлено 12.11.2026: все вопросы закрыты, кроме мелочей из главы 6 (пустые `templates`, `colorside` у `cr-embed`). Остальные закрыты проверками (ответы в таблице). Отвечайте прямо в колонке «Ответ» или в чате — после ответа я уберу пометки **[?]** в главах 1–8.

| № | Вопрос | Как проверить | Ответ |
| --- | --- | --- | --- |
| 1 | Во что превращаются в HTML `{{color}}`, `{{font}}`, `{{image_1}}`: `rgba`/HEX, имя шрифта, URL? | Во вкладку HTML: `<pre>color=[{{color}}] font=[{{font}}] img=[{{image_1}}]</pre>`, прислать, что вывелось | Цвет → `rgb(…)`; шрифт → готовый `font-family` (`'TTNorms Medium',sans-serif`); картинка → URL с хвостом `#{size,quality}` (гл. 4). Проверено на сайте 12.11.2026 |
| 2 | Полный список методов цвета (`a_set`, `l_dec`, …) | Подсказка в редакторе или документация автора | `h_/s_/l_/a_` × `set/inc/dec/inv` + `colorside()` (гл. 7) |
| 3 | Когда выполняется `meta_js`: в редакторе тоже? После рендера встраиваний? Что делают `meta_js_lazy` и `meta_js_state`? | Во вкладку JS: `console.log('run', el, params)`; переключить «ленивую» загрузку, если она есть в интерфейсе | Только на сайте; `meta_js_lazy` — запуск при доскролле; `meta_js_state` — JS-состояние только в редакторе (гл. 2) |
| 4 | Какие методы есть у `cr.api(function (page) {…})` | Документация Креатиума или `console.log(page)` внутри `cr.api` | [docs.creatium.io/js-api](https://docs.creatium.io/js-api) — справочник в главе 10 |
| 5 | Полный список типов настроек | Скриншот раскрытого меню «Добавить настройку» | 17 типов, таблица в гл. 4 |
| 6 | Чем `dynamicstring` отличается от `string` | Окно редактирования (✏️) у обоих типов | `dynamicstring` подставляет переменные {x}; в JS — объект, `String(params.x)` (гл. 4) |
| 7 | Есть ли у Slider шаг (`step`) и дробные значения | Окно редактирования (✏️) у любой числовой настройки | Шаг всегда 1, дробных нет |
| 8 | Полный список типов встраиваний: есть ли `image`, что дают `text` и `icon` | Скриншот меню «Добавить встраивание» | `cont`, `text`, `icon`, `image` (гл. 6) |
| 9 | Изолируется ли CSS компонента | Два компонента на странице, оба с `.box { color: … }` разных цветов: у каждого свой или одинаковый? | Да, автоматически: все селекторы получают префикс `.metahtml.cssN` |
| 10 | Доступны ли в CSS глобальная палитра и шрифты сайта как CSS-переменные | В инспекторе браузера посмотреть переменные (`--…`) у `html`/`body` | Нет: ни CSS-переменных, ни глобальных классов; только через настройки и `{{_textcolor}}` (гл. 4) |
| 11 | Принимает ли редактор JSON без `templates` и с произвольным `uid` | Вставить пример из главы 8 | Да. Вертикальный слайдер вставился со случайным `uid` из 20 символов и `templates`, скопированными из демо. Пустые `templates` не проверены |
| 12 | Что такое `data.special_case` и `data.style.tabs/toggles`, можно ли их не указывать | Вставить компонент без них | Не обязательны: компонент без `special_case` и `style.tabs/toggles` вставился |
| 13 | Что включает `enable_query`, как работают `repeater` и `cells` | Простой пример с данными, если пользуетесь | `enable_query` + `cells.query` → `const data = {columns, rows}` в JS (гл. 11). Проверено на сайте |
| 14 | HTML-секция: есть ли у неё вкладки CSS, JS, CDN и «Настройки» с теми же ключами (css, meta_js, variables)? | Скриншот редактора кода секции; экспорт секции с непустыми CSS/JS и одной настройкой | Да. Секция «Слайдер экранов» с `css`, `meta_js`, `meta_cdn`, `variables`, `tabs` в тех же ключах, что у компонента, вставилась и работает |
| 15 | HTML-секция: какие значения бывают у relativeParent и что они меняют? | Найти переключатель в настройках секции (ширина / контейнер?), поменять и прислать экспорт | `container` / `section` — от чего считается `position:absolute`; ширину задаёт `fullwidth` секции (гл. 11) |
| 16 | HTML-секция: что задаёт common.commonColor и можно ли не указывать virtualHeight? | Где в панели секции выбирается этот цвет; вставить секцию без virtualHeight | `commonColor` работает только у сквозной секции; `virtualHeight` не нужен (гл. 11) |
| 17 | Кастомная форма (глава 13): видит ли CRM телефон и e-mail из `event.fields` как контакт заявки? | Отправить заявку из `lead-form-section.html`, открыть её в разделе «Заявки» и в CRM | Нет: контакт (Имя/Телефон/Почта) берётся только из штатных полей; поля из `event.fields` видны в заявке и уведомлениях как обычные поля (проверено отправкой, гл. 13) |
| 18 | Зеро (глава 14): чем отличается HTML «с фиксированной высотой» — значение `height_mode`? Работают ли в HTML-слое JS и `[[слоты]]`? | Экспорт зеро-секции с обоими HTML-элементами; в одном `console.log` во вкладке JS и `[[cont]]` | Да: JS и `[[слоты]]` работают на опубликованной странице (JS лениво, когда слой виден). «Фиксированная высота» = `height_mode: "fixed"`, автоматическая = `"auto"` |
| 19 | Зеро: что меняют `axis.x/y` (центр, право, низ), `axis.wide`, `axis.auto`? | В панели слоя переключить «Начало координат», «Контейнер», «Привязку», прислать экспорт | `axis.x/y` — начало координат, X/Y от этой точки; `wide` = «Контейнер: Окно». «Авто» — слой привязывается к ближайшей стороне и смещается от неё при адаптации; «Ручная» — сторону выбирают сами (верстка до пикселя) |
| 20 | Зеро: можно ли задать отдельные позиции для `md`/`sm`, как ведут себя слои на планшете без них? | Переключить редактор на планшет, сдвинуть слой, экспорт | Да: позиция, видимость и высота холста свои на каждом брейкпоинте. Холст 1200 / 960 / 720 / 320 px; контент по умолчанию 1170 / 962 / 738 / 290, меняется в «Адаптивности» |
| 21 | Зеро: формат видео, карты, иллюстрации, эффектов; ключи поворота, обрезки (`overflow`) и скругления прямоугольника | Экспорт зеро-секции с этими элементами и настройками | Видео `LayerVideo`, карта `LayerMap`, иконка `LayerIcon`, стекло — `LayerMetaHtml`; `rotate`, `overflow`, `pointer`, `visible`; скругление `borderRadius` |
| 22 | Импорт страницы целиком (`sections` + `globals` + `commons`): поддерживается ли и что перезаписывает? | Попробовать на тестовой странице | Да: «Страница» → «Трансфер»: скопировать страницу целиком; Cmd+V на этой вкладке заменяет текущую страницу |
| 23 | Зеро: как в JSON хранятся группа слоёв и отражение по горизонтали и вертикали? | Сгруппировать два слоя, отразить третий, экспорт | Группа — `LayerGroup` со своими `layers`; отражение — `mirror: {horizontal, vertical}` |

## 10. Справочник JS API

Creatium JS API управляет виджетами страницы: окнами, формами, корзиной, слайдерами, спойлерами. Источник — [docs.creatium.io/js-api](https://docs.creatium.io/js-api), версии API 3.7+ (исключения помечены). Пометка **[неясно]** — пробел или противоречие в самой документации.

### Как начать

```js
cr.api(function (page) {
  page.showSuccessMessage('Hello, world!');
});
```

- **В JS компонента `page` уже есть:** код оборачивается в `function (page, el, params)`, писать `cr.api` не нужно — сразу `page.getPopup('id').show()`.
- В других местах (плагин «Свой код» перед `</body>`, действие кнопки «Выполнить JavaScript») код оборачивают в `cr.api`. Он выполнится после критичных скриптов, когда уже загружены jQuery 3.4.1 и Lodash 2.4.1.
- **Компонент** = корневой элемент с классом `node`. Получить: `page.getComponent('id')` (id из настроек виджета или сам HTML-элемент) или `page.getComponentsByClass('class'[, root])`.
- **Окна** (попапы, всплывающие панели, боковое меню): `page.getPopup('id')`. Их содержимое попадает в DOM только перед первым открытием — работать с ним после события `show`.
- **Ленивая загрузка.** Слайдеры, вкладки, окна инициализируются, когда до них докрутили. Код, который трогает DOM чужих виджетов, оборачивают в `page.lazy(selector, cb)` или `page.waitForAppear(selector, cb)`. В JS компонента это не требуется.
- **Надёжность.** Опирайтесь только на документированный API, свои классы и классы с префиксом `cr-` (`cr-slider`, `cr-button`, `cr-spoiler`, `cr-field`, `cr-field-input`). Классы вида `widget-form2`, `widget-header` могут поменяться.
- **Отладка.** В консоли браузера есть готовый `_page`: `_page.getComponent($0)` — компонент выделенного в инспекторе элемента.

### События

| Метод | Описание |
| --- | --- |
| `obj.on(name, handler)` | Подписаться |
| `obj.off(name, handler)` | Отписаться (та же ссылка на функцию) |
| `obj.once(name, handler)` | Сработает один раз |
| `event.prevent()` | Отменить действие в событиях `before-*` |
| `event.isPrevented` | `true`, если событие уже отменено другим обработчиком |

### Page

| Член | Описание |
| --- | --- |
| `id` | Номер страницы |
| `cart` | Корзина (`Cart`) |
| `cookiesAccepted` (3.8+) | Boolean или null **[неясно]** |
| `lazy(selector, cb)` / `waitForLazy` | `cb(el)` для каждого элемента перед его появлением на экране |
| `waitForAppear(selector, cb)` | `cb(el)` при появлении элемента в DOM (раньше, чем `lazy`) |
| `getComponent(idOrEl)` | Компонент |
| `getComponentsByClass(cls[, root])` | Компоненты с классом |
| `getPopup(id)` | Окно (`Popup`) |
| `closeTopPopup()` / `closeAllPopups()` | Закрыть верхнее / все окна |
| `scrollTo(elOrId[, offset])` | Плавная прокрутка; учитывает фиксированную секцию, закрывает окна поверх |
| `scrollToTop()` | Наверх, закрыть окна |
| `showSuccessMessage(title[, text])` | Сообщение об успехе → Promise |
| `showInformationMessage(title[, text])` | Информационное сообщение → Promise |
| `showErrorMessage(title[, text])` | Сообщение об ошибке → Promise |
| `lightbox([{src}])` (3.8+) | Просмотр картинок |
| `acceptCookies()` / `declineCookies()` (3.8+) | **[неясно]** в документации TODO |
| `createPortal(el)` (3.8+) | → `Portal` **[неясно]** |
| `uploadImage(file)` / `uploadFile(file)` (4.1+) | Загрузка на сервер Creatium → Promise |
| событие `popup-show` / `popup-hide` | Открыто / закрыто любое окно; `event.popup` |
| событие `before-form-submit` / `form-submit` | Отправка любой формы; `event.form` |

### Компоненты

| Класс | Свойства | Методы | События |
| --- | --- | --- | --- |
| `Component` (все виджеты) | `el`, `id` | `hide()`, `show()`, `getComponentsByClass(cls)` | — |
| `Button` | `isActive` | `setActive(bool)` | — |
| `Section` | `isSticky`, `isStuck` | — | `sticky-change` (`event.isStuck`) |
| `Spoiler` | `isCollapsed` | `collapse()`, `expand()`, `toggle()` | `before-collapse`, `collapse`, `before-expand`, `expand`, `before-toggle`, `toggle` |
| `Hover` | — | — | `before-over`, `over`, `before-out`, `out` |
| `Countdown` | `until` (Date), `isExpired` | `setUntil(dateOrMs)` | `tick` (каждую секунду), `expiry` |
| `Slider` (слайдеры и вкладки) | `activeIndex`, `isBeginning`, `isEnd`, `isLoop`, `isAnimating`, `slides` | `slideTo(i)`, `slideNext()`, `slidePrev()` → Boolean | `before-slide-change`, `slide-change`, `before-slide-next`, `slide-next`, `before-slide-prev`, `slide-prev`, `reach-end`; данные `event.previousIndex`, `event.activeIndex` |
| `Slide` | `el`, `index`, `slider`, `isActive`, `isFirst`, `isLast` | `slideTo()`, `getComponentsByClass(cls)` | — |
| `Popup` | `el`, `id`, `isShown` | `attach()`, `show()`, `hide()`, `getComponentsByClass(cls)` | `before-show`, `show`, `before-hide`, `hide` |
| `Portal` (4.1+) | `el` | — | — **[неясно]** назначение |

Наследование явно указано только для счётчика (`Component` + `Countdown`); у остальных, вероятно, тоже есть `el`/`id`/`hide`/`show` **[неясно]**.

### Формы

Работает только с «новыми» формами (их поля можно вытащить за пределы формы).

| Класс | Свойства | Методы | События |
| --- | --- | --- | --- |
| `Form` | `name`, `isValid`, `isQuiz`, `fields` | `submit()`, `reset()`, `recalculate()`, `setName(name)` | `before-submit` (`event.fields` — массив `{name, value, uid?}`, можно менять; `prevent()` отменяет отправку), `submit` (`event.orderId`, `event.fields`), `reset`, `before-step-change`, `step-change` |
| `Field` | `form`, `name`, `type` **[неясно]**, `value`, `uid`, `variable`, `hasCondition`, `isDisabled`, `isRequired` | `setValue(v)`, `disable()`, `enable()`, `addValidationRule(cb, msg)`, `removeValidationRule(cb)` | `change`, `disable`, `enable` |

`Field.value` зависит от типа поля: текст/имя/телефон/почта — строка; галочка — boolean; список галочек — `{"Вариант 1": true, …}`; калькулятор — число; файл — массив адресов или `null`.

### Корзина

| Класс | Свойства | Методы | События |
| --- | --- | --- | --- |
| `Cart` (`page.cart`) | `items`, `subtotal` | `addItem({title, price, image?, quantity?})` → `CartItem`, `removeItem(item)` | `subtotal-change` (`event.oldSubtotal`, `event.subtotal`), `item-add`, `item-remove` (`event.item`) |
| `CartItem` | `title`, `price` (строка с валютой: `'25 610 руб.'`), `image`, `quantity` | `setTitle()`, `setPrice()`, `setImage()`, `setQuantity()` | — |

### Примеры

Добавить данные в заявку перед отправкой:

```js
cr.api(function (page) {
  page.getComponent('my-form').on('before-submit', function (event) {
    event.fields.push({ name: 'Ширина экрана', value: window.innerWidth });
  });
});
```

Валидация поля:

```js
field.addValidationRule(function (value) {
  if (value < 18) return false;
}, 'Вам должно быть не меньше 18!');
```

Аккордеон из спойлеров:

```js
cr.api(function (page) {
  var ids = ['spoiler-1', 'spoiler-2', 'spoiler-3'];
  var spoilers = ids.map(function (id) { return page.getComponent(id); });
  spoilers.forEach(function (s) {
    s.on('before-expand', function () {
      spoilers.forEach(function (o) { if (o !== s) o.collapse(); });
    });
  });
});
```

Работа с содержимым окна после первого открытия:

```js
cr.api(function (page) {
  page.getPopup('popup-id').once('show', function () {
    // содержимое окна уже в DOM
  });
});
```

Корзина:

```js
cr.api(function (page) {
  var item = page.cart.addItem({ title: 'Доп. сыр', price: '50 руб.', quantity: 2 });
  item.setPrice('75 руб.');
});
```

Прокрутка и просмотр картинок:

```js
page.scrollTo('form1', -100);
page.lightbox([{ src: 'https://…/1.jpg' }, { src: 'https://…/2.jpg' }]);
```

## 11. HTML-секция (`SectionMetaHtml`)

HTML-секция — тот же механизм, что и HTML-компонент, но на уровне целой секции страницы: её добавляют в списке «Добавить секцию», а не внутрь секции. Код, настройки, встраивания и шаблонизатор устроены так же, как в главах 2–6. Разобрано по демо-экспорту «HTML-секция».

```json
{
  "uid": "umw0rtcvodyhyir0b9uq",
  "className": "SectionMetaHtml",
  "data": {
    "datamix":  { "nodebg":"4.4", "sectionborders":"4.4", "sectionpaddings":"4.4", "sectionfx":"4.4",
                   "sectionparameters":"4.4", "sectionadaptive":"4.4", "sectioncommon":"4.4",
                   "metahtml":"4.4", "repeater":"4.4" },
    "style":    { "handlers": "style", "vals": { "padTop_x_all": 60, "padBottom_x_all": 60 } },
    "common":   { "handlers": "common", "vals": { "commonColor": { "datamix": {"color":"4.4"}, "data": [0,0,0,1] } } },
    "settings": { "handlers": "settings", "vals": {
      "name": "HTML-секция",
      "html": "<div style=\"border: 3px solid orange;\">\n [[cont]]\n</div>",
      "embeds": [{"name":"cont","type":"cont"}],
      "tabs": [{"id":"main","name":"Главные"}],
      "relativeParent": "container",
      "enable_query": false, "query_scheme": "v0.2"
    }},
    "state": {}, "embeds": { "cont": { … } }, "templates": { … }, "cells": { … }
  },
  "redactor": "4.4",
  "variants": [], "multilandings": [],
  "virtualHeight": { "lg": 158, "md": 500, "sm": 500, "xs": 500 }
}
```

### Отличия от HTML-компонента

| Что | HTML-компонент | HTML-секция |
| --- | --- | --- |
| `className` | `WidgetMetaHtml` | `SectionMetaHtml` |
| Модули `datamix` | `widgetpaddings`, `widgetborders`, `widgetshadow`, `widgetfx`, `widgetparameters`, `widgetadaptive` | `sectionpaddings`, `sectionborders`, `sectionfx`, `sectionparameters`, `sectionadaptive`, **`sectioncommon`** (тени нет) |
| Отступы по умолчанию | 10 px | 60 px сверху и снизу |
| `data.common` | — | `commonColor` — «Цвет секции» на вкладке «Сквозная секция»; используется **только у сквозной** секции (подменяет глобальные цвета внутри неё), у обычной ни на что не влияет. Можно писать `[0,0,0,1]` |
| `settings.vals.relativeParent` | — | «Элемент с position:relative» (на вкладке «Элемент» редактора кода): `"container"` (по умолчанию) или `"section"`. Ширину **не** меняет (см. ниже) |
| Верхний уровень | `uid`, `className`, `data`, `redactor` | + `variants`, `multilandings`, `virtualHeight` (кэш высот редактора; при импорте не нужен — проверено) |
| `css`, `meta_js`, `meta_cdn`, `variables` | есть | те же ключи, что у компонента (проверено). В демо их не было, потому что вкладки пустые |

Вложенные виджеты в `embeds.cont.sources` хранятся так же, в демо это `WidgetText` с текстом «Код этой секции можно редактировать.».

### Ширина, `relativeParent`, инкапсуляция, таблица (проверено импортом и на сайте 12.11.2026)

- **Ширина.** Содержимое HTML-секции лежит в `<div class="metahtml container">` — ширина контейнера сайта (1140 / 940 / 720 / окно − 30). **На всю ширину окна** — капелька → «Параметры» → «Растянуть по ширине экрана» (`style.vals.fullwidth: true`): контейнер получает класс `fullwidth` и ширину окна (2033 при окне 2048). `relativeParent` на ширину не влияет. Скрипт: `section(..., fullwidth=True)` (или старое `container=False`). Раньше генератор ошибочно писал `relativeParent: "fullwidth"` — такого значения нет.
- **`relativeParent`** — от какого элемента считается `position: absolute` внутри HTML:
  - `"container"` — `position: relative` у контейнера: блок `right:0; top:0` встаёт в правый верхний угол **контента** (после верхнего отступа секции);
  - `"section"` — у секции появляется класс `disable-relative`, контейнер `static`, блок встаёт в угол **всей секции** вместе с отступами. Для декораций, фоновых фигур, бейджей в углу экрана. Скрипт: `section(..., relative="section")`.
- **Инкапсуляция CSS** (`encapsulation`, «Включить инкапсуляцию стилей», по умолчанию вкл.): каждый селектор получает префикс `.metahtml.cssN` (`.abs` → `.metahtml.css59 .abs`); правило с `.screen-xs …` / `.layout-mobile …` переписывается в `.screen-xs .metahtml.css59 …` — **адаптивные правила можно писать как обычно**. Выключенная — CSS выводится как есть и действует на всю страницу: правило `.leak-a {outline…}` из одной HTML-секции покрасило элемент в другой. Выключать только для намеренно глобальных стилей. Скрипт: `section(..., encapsulation=False)`.
- **Редактор вырезает из HTML** `iframe`, `script`, `video`, `audio`, `object`, `embed`, `link`, `meta`, `title` и т. п. (только в редакторе — на сайте они есть). JS компонента в редакторе не выполняется.

### Подключение к таблице (`enable_query`, проверено на сайте)

Редактор кода → «Элемент» → **«Включить подключение к таблицам»** (`enable_query: true`, «Формат данных» `query_scheme` `v0.1`/`v0.2`). Появляется вкладка «Данные» с конструктором запроса («Подключение к таблице»: таблица, фильтры, сортировка, количество записей, «Текст на случай, если ничего не найдено», пагинация через параметр адреса), панель секции становится **фиолетовой**. Запрос хранится в `data.cells.query` в том же формате, что у блоков таблиц (гл. 15):
```json
"cells": {"variable": "table", "query": {"select": "*", "from": "<id таблицы>", "formula": "",
  "where": {"operator": "and", "filters": [], "ignore_empty": true},
  "order": [{"field": "price_item", "type": "desc", "formula": ""}], "limit": 3, "limit_dev": 3, "skip": 0}}
```
- **Данные приходят только в JS**, в HTML-шаблон — нет. В функции компонента объявлена `const data = …`: сервер подставляет JSON `{"columns": [{"id","name","type"}], "rows": [{"name_item": "Телефон", "price_item": 20000}, …]}`. Без подключения `data = null`.
- **В `rows` только колонки из настроек** типа «Колонка таблицы» (`queryfieldone`) и «Список колонок» (`queryfieldmany`, `["..."]` — все). Нет таких настроек — нет и колонок. Порядок и лимит — из запроса (проверено: 3 строки, по убыванию цены).
- Фильтры могут брать значения из адреса ({x} «Адресная строка»), как в «Каталоге» (гл. 25).
- Скрипт: `section(..., query={"from": "<id>", "limit": 3, "order": [...]}, variables=[var("f", "Поля", "queryfieldmany", ["name_item", "price_item"], js=True)])`, в JS: `data.rows.forEach(r => …)`. Id таблицы — в кабинете или в `cells.query.from` любого блока таблицы на странице.

### Когда что выбирать

- **HTML-компонент** — элемент внутри любой секции: кнопка, слайдер, таймер, виджет рядом с обычными.
- **HTML-секция** — готовый блок страницы со своим фоном и отступами: hero-экран, тарифы, таймлайн, FAQ. Внутрь через `[[cont]]` можно класть обычные виджеты и HTML-компоненты.

### Как вставлять

Готовый JSON вставляется через окно **Импорт**: им заменяется выделенная секция или виджет. Поэтому сначала добавляют пустую заготовку, а потом импортируют в неё код.

**HTML-секция (`SectionMetaHtml`):**

1. Добавить на страницу любую пустую секцию или HTML-секцию.
2. Кликнуть по ней, чтобы выделить.
3. На синей панели над секцией нажать значок ⧉ (два квадратика, второй слева после ✕).
4. Выбрать вариант «Импорт» и вставить в поле весь JSON.

**HTML-компонент (`WidgetMetaHtml`) и форма (`WidgetForm2`):** так же, но на уровне виджета. Выделить нужный виджет внутри секции → два квадратика → «Импорт» → вставить JSON.

**Панель и меню ⧉.** У выделенной секции или виджета сверху синяя панель: ✕ (удалить) · ⧉ (меню копирования) · 🔗 · ▲ ▼ (переместить) · название. Справа кнопки «Настройки секции» (стили обёртки: фон, границы, отступы, эффекты, параметры, видимость — гл. 44), «Настройки «название»» (код и настройки HTML-секции или компонента) и «Мультилендинг». Пункты меню ⧉:

| Пункт | Что делает |
| --- | --- |
| Дублировать | копия рядом |
| Копировать / Вставить | внутренний буфер редактора; «Вставить» неактивна, пока ничего не скопировано |
| Экспорт | показывает JSON выделенного элемента — так получены все образцы в этом документе |
| Импорт | поле для JSON: вставить код и подтвердить |
| Экспорт / Импорт по номеру | обмен через библиотеку компонентов по номеру **[?]** |
| Открыть библиотеку | библиотека компонентов в новой вкладке |

Быстрое дублирование — перетащить компонент на иконку ⧉.

**Один редактор — одна вкладка.** Редактор сайта нельзя держать открытым в двух вкладках или окнах одновременно: Креатиум выдаёт ошибку сохранения. Перед вставкой закройте лишние вкладки с редактором.

Секцию (`SectionMetaHtml`) вставляют на уровне секций, компонент (`WidgetMetaHtml`) — внутрь секции. Если перепутать, редактор покажет ошибку «Несовместимые типы компонентов».

Превратить компонент в секцию (проверено на «Слайдере экранов»):

1. `className` → `"SectionMetaHtml"`.
2. `data.datamix` → модули `section*` из демо-секции.
3. Добавить `data.common` и `settings.vals.relativeParent: "container"`.
4. На верхний уровень — `variants: []`, `multilandings: []`. `virtualHeight` не нужен.
5. Всё остальное (`html`, `css`, `meta_js`, `variables`, `embeds`, `templates`) — без изменений.

## 12. HTML-форма (`WidgetForm2`)

HTML-форма — стандартная форма заявки Креатиума, у которой внешний вид полей задаётся HTML и CSS с настройками, как у компонента. Отправка, валидация, шаги, калькулятор и CRM работают штатно; разработчик меняет только разметку и стили. Разобрано по экспорту `samples/form.html`.

### Структура

```json
{
  "className": "WidgetForm2",
  "data": {
    "datamix": { "nodebg", "widget…", "metahtml" },
    "style": { … },
    "settings": { "handlers": "settings", "vals": {
      "name": "Форма",
      "html": "…обёртка формы… <!-- _fields_delimiter_ --> …шаблоны полей…",
      "css":  "…стили обёртки… /* _fields_delimiter_ */ …стили полей…",
      "variables": [ 32 настройки ], "tabs": [ 6 вкладок ], "embeds": [{"name":"cont","type":"cont"}],
      "action": "order", "formname": AST, "after": "msg", "msg": AST, "url": AST, "js": "…",
      "sequence": "stepwise", "isquiz": false, "slides": [{"name":"Шаг 1"}], …
    }},
    "slides":   [ { "cont": { "sources": [ поля и кнопки ] }, "label": текст шага, "icon": иконка шага } ],
    "current":  0,
    "template": { "cont": …, "label": …, "icon": … },
    "state": {}, "embeds": {}, "templates": { … }
  }
}
```

Поля формы лежат не в `data.embeds`, а в **шагах** `data.slides[i].cont.sources`. `data.template` — заготовка нового шага, `data.current` — шаг, открытый в редакторе.

### Настройки формы (`settings.vals`)

| Ключ | Пример | Что делает |
| --- | --- | --- |
| `action` | `"order"` | что делать с заявкой |
| `formname` | AST «Форма» | название формы в заявке/CRM |
| `scenario` | `""` | «Сценарий» — для «Действие формы: Выполнение сценария на сервере» (`action: "scenario"`) |
| `after` | `"msg"` | «Действие после отправки»: `msg` Сообщение · `url` Перенаправление · `msg+url` · `pay` Переход к оплате · `msg+pay` · `addhtml` Вставка HTML кода (`addhtml`) · `msg+addhtml` · `js` Выполнение JavaScript (`js`). При составных — «Очередность» `sequence`: `stepwise` (после закрытия сообщения), `simultaneous`, `delayed3sec`, `delayed5sec`, `delayed10sec` |
| `msg` | AST «Спасибо! Ваша заявка отправлена…» | текст сообщения |
| `url`, `urlauto`, `urlclean` | AST `/thankyou`, `true`, `true` | «Адрес для перенаправления»; `urlauto` «Добавлять к адресу значения переменных из полей» и `urlclean` «Удалять из адреса пустые параметры» — только для `action: "filter"`. Ещё `dontreset` «Не сбрасывать форму после отправки» — только для `action: "scenario"`. `action` («Действие формы»): `order` Заявка · `signup` · `signup_order` · `login` · `filter` · `scenario` · `change_email` · `change_password` · `request_password_recovery` · `recover_password` |
| `dontreset` | `false` | не очищать поля после отправки |
| `addhtml` | HTML-строка | код перед `</body>` (счётчики, пиксели) |
| `js` | `alert(…)` | JS после успешной отправки заявки |
| `sequence`, `isquiz` | `"stepwise"`, `false` | пошаговая форма / квиз |
| `slides` | `[{"name":"Шаг 1"}]` | названия шагов |
| `fixheight`, `animated`, `skipfirst`, `skiplast` | `false`, `true`, `false`, `false` | для пошаговой формы («Включить пошаговую форму»): «Одинаковая высота всех шагов», «Плавное перелистывание», «Начинать нумерацию шагов со второго шага», «Заканчивать нумерацию на предпоследнем» |
| `align`, `width` | `"center"`, `384` | выравнивание и ширина формы, px |

### HTML и CSS: обёртка и шаблоны полей

`html` и `css` делятся маркером `_fields_delimiter_` на две части. Маркер обязателен — в HTML это комментарий `<!-- _fields_delimiter_ -->`, в CSS — `/* _fields_delimiter_ */`.

**1. Обёртка формы** — до маркера. Место для полей задаёт `cr-form-container`:

```html
<div class="form1-cover">
  <div cr-form-container colorside="cover_bgcolored?cover_bgcolor.colorside():_colorside"></div>
</div>
```

**2. Шаблоны полей** — после маркера: по одному `<div cr-field="тип">` на каждый тип поля. Креатиум берёт шаблон нужного типа для каждого поля и подставляет данные:

```html
<div cr-field="name">
  <div class="name {{_hidename ? 'hidden' : ''}}">{{_name}} {{_required ? '*' : ''}}</div>
  <div class="input"><input class="form-control" type="text"></div>
  <div cr-field-addon></div>
</div>
```

| `cr-field` | Поле | Особые элементы внутри |
| --- | --- | --- |
| `name`, `phone`, `email`, `count`, `text`, `password` | однострочный ввод | `<input>` |
| `textarea` | многострочный текст | `<textarea>` |
| `checkbox-list`, `radio-list` | список галочек / переключателей | `cr-field-item` (повторяется на вариант), `cr-field-item_value` |
| `checkbox-visual`, `radio-visual` | варианты с картинками | `cr-field-item`, `cr-field-item_bgimage`, `cr-field-item_value` |
| `checkbox-input` | одна галочка | `<input type="checkbox">` |
| `select-menu` | выпадающий список | `<select>`, `cr-field_value` |
| `file` | загрузка файла | `<input type="file">`, `cr-field_state`, `cr-field_clean` |
| `slider` | ползунок | `cr-field-input` с атрибутами `line-height`, `point-size`, `point-style`, `color` |
| `result` | результат калькулятора | `cr-field-result` |
| `html` | произвольный HTML | `cr-field-template` |
| `privacy-button`, `privacy-text`, `privacy-checkbox` | согласие на обработку данных | `cr-field-button`, `cr-field-text` |
| `hidden` | скрытое поле | видимый в редакторе `<input class="only-for-editor">` + `<input type="hidden">` |
| `hackable` | тип поля «Программируемое поле» | — |

`<div cr-field-addon>` в конце каждого шаблона — место для подсказки/ошибки валидации **[?]**.

**Переменные поля** (доступны только внутри `cr-field`): `{{_name}}` — подпись, `{{_required}}` — обязательное, `{{_hidename}}` — скрыть подпись, `{{_width}}` / `{{_height}}` — размеры картинок вариантов, `{{_align}}`, `{{_fontsize}}` — для результата. В обёртке — `{{_colorside}}` (светлый/тёмный фон формы).

**CSS полей** пишется через атрибуты: `[cr-field="checkbox-visual"] .item { … }`. Изоляция та же, что у компонента.

### Настройки (`variables`) — 32 поля на 6 вкладках

| Вкладка (`tab`) | Настройки |
| --- | --- |
| Форма (`cover`) | отступы, фон (`cover_bgcolored` + цвет), обводка, скругление, тень |
| Поля (`main`) | цвет активных элементов `color`, размер и шрифт текста, размер/шрифт/стиль заголовков, отступ между полями |
| Ввод текста (`fields`) | размер полей, скругление, цвет фона, непрозрачность текста, обводка (цвет, толщина, непрозрачность) |
| Галочки (`checkbox`) | размер |
| Картинки (`images`) | скругление, отступы, распределение (`space-between/around/evenly`), размер галочки |
| Ползунки (`sliders`) | форма ползунка, размер, толщина |

Полезные приёмы из CSS формы: `{{input_color.l_inv(1).a_set(input_text_opacity/100)}}` — цвет текста, контрастный к фону поля; `{{color.l_inc(0.5)}}` — светлее (метод `l_inc` подтверждён); строковые тернарники `{{title_style==='caps'?'uppercase':'normal'}}`.

### Поле (`WidgetField`) и кнопка отправки

Каждое поле в шаге — виджет `WidgetField`. Ключевые `settings.vals`:

| Ключ | Что |
| --- | --- |
| `type` | тип — одно из значений `cr-field` выше (`name`, `email`, …) |
| `text` | подпись поля |
| `hidename`, `required` | скрыть подпись, обязательное |
| `id` | id поля для интеграций |
| `list` | варианты для списков: `[{"text":"Чай","image":{…},"value":0,"name":"Вариант 1"}, …]` |
| `visual_width`, `visual_height` | размеры картинок вариантов, % |
| `min`, `max`, `step` | для числа и ползунка (строки) |
| `formula`, `variable`, `variable2`, `format` | калькулятор: формула, имя переменной, формат `"%result% руб."` |
| `condition` | условие показа поля |
| `valueOn`, `valueOff` | значения галочки для калькулятора |
| `file_text`, `select_text` | подписи загрузки файла и списка |
| `prefill_enable`, `prefill` | предзаполнение |
| `privacy_button`, `privacy_checkbox`, `privacy_text`, `privacy_source` | тексты согласия и ссылка на политику |

`data.value` хранит значения по умолчанию для всех типов сразу (`"count": "0"`, `"radio-list": [false, false, false]`, …).

Кнопка отправки — обычный `WidgetButton` с `"action": "send"`. Текст над полями — `WidgetText`. В JS формой управляют через классы `Form` и `Field` (глава 10): `page.getComponent('id формы')`, события `before-submit`, `submit`.

## 13. Своя разметка формы с отправкой в заявки

Когда форма свёрстана в коде (HTML-секция или компонент), её поля — обычные `<input>`, и Креатиум о них не знает: заявка сама не создастся. Приём: положить кастомные поля **внутрь стандартной формы Креатиума без полей** и отправлять заявку через JS API формы. Отправка, раздел «Заявки», CRM, уведомления и сообщение «Спасибо» работают штатно. Приём проверен на экспорте `samples/custom-form.html` и на `examples/lead-form.html` (5 ноября 2026: заявка уходит в раздел «Заявки»). Готовые файлы — `examples/lead-form.html` (форма) и `examples/lead-form-section.html` (секция с формой), генератор — `examples/generators/make_leadform.py`.

**Правило:** любая форма в генерируемой секции или компоненте работает только по этой схеме. Поля никогда не пишутся прямо в HTML секции; компонент с формой отдаётся завёрнутым в `WidgetForm2`; при нескольких формах у каждой своя `WidgetForm2` со своим названием (`formname`). Отправка через `fetch`, `mailto:` или заглушки не допускается.

### Устройство

```
SectionMetaHtml (секция: заголовок, текст, фон)
└─ [[cont]]
   └─ WidgetForm2 (форма Креатиума, полей нет, id «lead-form»)
      └─ data.slides[0].cont.sources
         └─ WidgetMetaHtml (компонент: свои <input> и кнопка)
```

- Форма Креатиума — `WidgetForm2` с одним шагом. В `data.slides[0].cont.sources` лежит только HTML-компонент: ни `WidgetField`, ни кнопки отправки (`WidgetButton` с `action: "send"`) нет.
- В секции форма кладётся во встраивание `[[cont]]` как обычный виджет. HTML-секция сама заявки не отправляет.
- Настройки формы (`formname`, `after`, `msg`, `url`, `dontreset`) работают как обычно. Демо-значения нужно убрать: `js` по умолчанию содержит `alert(…)`, а `addhtml` — комментарий-заглушку.

### JS компонента

1. **Найти форму.** Ближайший предок с классом `node`, у которого `page.getComponent(узел)` вернул объект с методом `submit()`. Так каждый экземпляр находит свою форму без id. Запасной вариант — `page.getComponent('id формы')` (id задаётся в `data.style.vals.id` формы).
2. **Дописать поля в заявку** в событии `before-submit`:
   ```js
   form.on('before-submit', function (event) {
     event.fields.push({ name: 'Телефон', uid: 'custom-phone', value: '+7…' });
   });
   ```
   `name` — подпись поля в заявке (удобно хранить в атрибуте `data-label`), `uid` — ID для интеграций.
3. **Отправить** по клику своей кнопки: проверить поля, затем `form.submit()`. Пустая форма Креатиума всегда проходит свою валидацию, поэтому обязательные поля проверяет компонент сам: `required`, `type="email"`, `checkValidity()` / `reportValidity()`.
4. **Очистить поля** в событии `submit`: форма Креатиума сбрасывает только свои поля.
5. **Любые типы полей.** Скрипт собирает все `input`, `textarea`, `select` с атрибутом `name`. Поля с одним `name` склеиваются в одно поле заявки: у радиокнопок — выбранное значение, у группы галочек — отмеченные значения через запятую, у одиночной галочки — «Да»/«Нет». Подпись — `data-label` у поля или у ближайшего предка (для групп ставится на обёртку).

### Чего избегать

- `document.getElementById(…)` и одинаковые `id` в HTML компонента: при двух формах на странице они конфликтуют. Ищите элементы через `el.querySelector(…)`.
- `<form>` внутри компонента: форма Креатиума может сама быть `<form>`, а вложенные формы браузер отбрасывает. Нужны `<div>` и `type="button"` у кнопки.
- `cr.api(…)` и `page.lazy('#id формы', …)` в JS компонента не нужны: `page` уже передан. Если форма к запуску скрипта ещё не готова **[?]**, её ищут повторно в момент клика (так сделано в `examples/lead-form.html`).

### Что проверить

### Проверено отправкой заявок (12.11.2026, кабинет → «Заявки»)

Две тестовые заявки с тёмной секции на «Зероблок»: **A** — эталон `lead_form_section.py` (своя разметка + `LEAD_JS`, поля Имя/Телефон/E-mail/Комментарий), **B** — `WidgetForm2` со штатными полями `fieldname`, `fieldphone`, `fieldemail`, `fieldhidden` (из `Sources.widgets`) и кнопкой `action: "send"`.
- **Контакт заявки распознаётся только из штатных полей.** В списке заявок у B колонка «Контакт» заполнена (Имя, Телефон, Почта), у **A — пустая**. В карточке A (`/order/<id>`) все поля есть, но как обычные поля «Имя / Телефон / E-mail / Комментарий»; в уведомления (Telegram, ВК, Email) они тоже уходят. Причина в коде сайта: контакт (`name`/`phone`/`email`) берётся по **типу** поля, а поля, добавленные через `event.fields`, получают тип `string` (поле `uid` не влияет).
  - Нужен контакт в CRM (поиск по телефону, интеграции с CRM по контакту) — ставь в форму **штатные** поля Имя/Телефон/E-mail (их можно оформить своим CSS), а своей разметкой — остальное. Вариант «скрытые штатные поля + копирование значений из своих инпутов перед отправкой» — не проверялся **[?]**.
  - Для уведомлений и просмотра в кабинете своя разметка достаточна.
- **Сообщение «Спасибо»** (`after: "msg"`) — всплывающее окно (`swal`): зелёная плашка с галочкой, белый текст, кнопка «OK». От фона секции не зависит — на тёмной секции выглядит так же.
- **События формы** (`page.getComponent(...)`, код сайта): `before-submit` (`event.fields`, `event.prevent()` — отменить отправку), `submit` (`{orderId, fields}`), `before-step-change`, `step-change`; методы `submit()`, `reset()`, `recalculate()`, `setName(имя)`, свойства `name`, `isQuiz`, `isValid`, `fields`. **События ошибки в API нет**; при неудаче сервер даёт сообщение об ошибке, а на элементе формы срабатывает jQuery-событие `submit-error` (при успехе — `submit-success`): `$(formEl).on('submit-error', …)`. Поэтому таймер разблокировки кнопки в `LEAD_JS` (10 с) оставляем.
- Отправка запускает **сценарии сайта** (в тесте 3 из 5: Telegram, ВКонтакте, Email; Webhook и MAX не сработали — у них свои условия). Перед тестовой отправкой посмотри «Интеграции и уведомления → Сценарии» и предупреди владельца.
- Первый клик по своей кнопке сразу после прокрутки к форме не сработал, второй — да: JS компонента ленивый (`meta_js_lazy`) и запускается, когда блок появился на экране. Для форм в первом экране это не важно; в тестах — подождать 1–2 с после прокрутки.
- После отправки штатные поля B на экране остались заполненными (хотя `dontreset: false`) — наблюдение, причина не выяснялась **[?]**.

## 14. Зеро-блоки: свободные координаты

Зеро-блок — холст, на котором элементы стоят не потоком, а по координатам: у каждого элемента своя позиция, размер, поворот и видимость на каждом брейкпоинте. Глава собрана по экспортам пользователя (`samples/zero/`) и проверкам в редакторе 10 ноября 2026: встроенные шаблоны элементов (`samples/zero/editor/sources-layers.json`), экспорт после каждого изменения настройки, импорт сгенерированных секций и публикация тестовой страницы.

| Вид | `className` | Где живёт | Как вставлять |
| --- | --- | --- | --- |
| **Зеро-секция** | `SectionZero` | Отдельная секция страницы | На уровне секций |
| **Зеро-слой** | `WidgetZero` | Виджет внутри обычной секции (`SectionClear` → `data.cont.sources`); у секции свои отступы и фон | На уровне виджетов или целой `SectionClear` |

### Элементы

| В панели | `type` слоя | `cont.sources` | Высота |
| --- | --- | --- | --- |
| Текст | `"text"` | — (текст в поле `text` слоя) | По тексту |
| Картинки | `"node"` | `LayerImage` (иконки-картинки — тоже) | По пропорциям **файла** |
| Фигуры: вектор | `"node"` | `LayerFigure` (SVG `path`) | По пропорциям |
| Фигуры: прямоугольник | `"node"` | `LayerRectangle` | Своя |
| Видео | `"node"` | `LayerVideo` (YouTube / Vimeo) | Своя |
| Карты | `"node"` | `LayerMap` (Яндекс / Google) | Своя |
| Контейнер | `"cont"` (в экспортах пользователя — без `type`) | **Любые обычные виджеты** | По содержимому |
| HTML с автоматической высотой | `"node"` | `LayerMetaHtml`, `height_mode: "auto"` | По содержимому |
| HTML с фиксированной высотой | `"node"` | `LayerMetaHtml`, `height_mode: "fixed"` | Своя |
| Иллюстрации (меню «Иллюстрации») | `"node"` | `LayerImage` — PNG из библиотеки (проверено 12.11.2026: слой «Картинка», файл `img2.creatium.app/plp/…/Casual Man Standing.png`) | По пропорциям файла |
| Иконки SVG | `"node"` | `LayerIcon` (SVG целиком в `src.svg`) | По пропорциям |
| Эффекты: «Стекло» | `"node"` | `LayerMetaHtml` с `backdrop-filter: blur` | Своя |
| Группа (кнопка «Сгруппировать») | `"node"` | `LayerGroup` со своими `layers` | Своя |

**Контейнер — мост к обычным виджетам.** Кнопки, формы, слайдеры, спойлеры, HTML-компоненты кладутся в контейнер; его `cont.sources` — обычный массив виджетов, как `[[cont]]` у HTML-секции. Правило «все формы — в заявки» (глава 13) действует и здесь.

### Каркас

```json
{
  "uid": "…", "className": "SectionZero",
  "data": {
    "datamix": {"nodebg":"4.4","sectionborders":"4.4","sectionfx":"4.4","sectionparameters":"4.4",
                "sectionadaptive":"4.4","sectioncommon":"4.4","layers":"4.4"},
    "style":  {"handlers": "style", "vals": {}},
    "common": {"handlers": "common", "vals": {"commonColor": {…}}},
    "layers": [ …слои… ],
    "template": { …шаблон нового слоя, необязателен… },
    "grid": {"lg": {"override": {"height": true}, "height": {"value": 480, "unit": "px"}},
             "xs": {"override": {"height": true}, "height": {"value": 820, "unit": "px"}}}
  },
  "redactor": "4.4", "variants": [], "multilandings": [],
  "virtualHeight": {"lg": 480, "md": 480, "sm": 480, "xs": 820}
}
```

- **Высота холста** — `data.grid.<bp>.height` с `override.height: true`, своя на каждом брейкпоинте (в панели «Секция → Высота», на телефоне с флажком).
- **Ширина холста** (измерено в редакторе при настройках по умолчанию): **lg 1200 px, md 960 px, sm 720 px, xs 320 px**. Это не ширины контента сайта (`globals.screenSizes`: lg 1170, md 962, sm 738, xs 290) и не «контент + отступы» (738 → 720, 962 → 960) — похоже, у холста свои фиксированные ширины. Устройства включаются и ширины контента меняются в «Адаптивности» (стрелка у переключателя устройств; включённые перечислены в `globals.screens`, например `screens-xs-sm-md-lg`). От ширины контента холст не зависит (гл. 42). Холст **не масштабируется**: на сайте он стоит по центру окна фиксированной ширины, а брейкпоинт выбирается по ширине окна (lg ≥ 1200, md 992–1199, sm 768–991, xs < 768) — подробно в гл. 43, «Как холст работает на сайте».
- **Зеро-слой** (`WidgetZero`) устроен так же: `datamix` `{nodebg, widgetborders, widgetfx, widgetparameters, widgetadaptive, layers}`, те же `layers` и `grid`. **Но холст у него другой** (проверено импортом и на сайте 12.11.2026): это ширина контейнера обычной секции — **lg 1140, md 940, sm 720, xs резиновый = ширина окна − 2 × «Отступы по бокам на телефонах» (15)**: 290 на окне 320, 345 на 375, 369 на 414, 707 на 767. Слой шириной 1200 в нём вылезает на 60 px, `w="100%"` = 1140, начало «справа» X = 0 — у правого края контейнера. Сетка — `z_cols(bp, widget=True)`, на xs рассчитывай на 290 и центрируй (`origin=("center", …)`), т. к. ширина плавает.
- **Минимальный JSON.** Редактор принимает секцию без `template`, без `templates` у HTML-слоёв и без служебного поля `text` у не-текстовых слоёв (проверено импортом).

### Слой

```json
{
  "datamix": {"layer": "4.4"}, "type": "node", "index": 3, "sort": 4, "name": "Вектор", "locked": false,
  "lg": {
    "axis": {"auto": false, "x": "left", "y": "top", "wide": false},
    "x": {"value": 100, "unit": "px"}, "y": {"value": 280, "unit": "px"},
    "width": {"value": 60, "unit": "px"}, "height": {"value": 60, "unit": "px"},
    "rotate": {"value": 15, "unit": "deg"}, "overflow": false, "pointer": false, "visible": true
  },
  "xs": {"override": {"axis": false, "x": true, "y": true, "width": true, "height": false,
                      "rotate": false, "overflow": false, "pointer": false},
         "axis": {…}, "x": {…}, "y": {…}, "width": {…}, "visible": false},
  "mirror": {"horizontal": true, "vertical": false},
  "sizing": {"horizontal": true, "vertical": true, "proportional": false},
  "cont": {"datamix": {"cont": "4.4"}, "sources": [ {"className": "LayerFigure", …} ]},
  "visibility": {"handlers": "visibility", "vals": {"showToMembers": true, "showToGuests": true, "showCondition": {…}}}
}
```

- **`layers` — массив по `index`.** Позиция в массиве = `index`, удалённые слои остаются `false`, у слоя на позиции 0 `index` нет. `sort` = `index + 1` — порядок наложения: последний слой лежит поверх всех и стоит первым в панели «Слои».
- **`md`, `sm`, `xs`** — значения на брейкпоинте; `override.<поле>: true` — своё значение, `false` — унаследованное. **Наследование идёт цепочкой xs → sm → md → lg** (функция `override` в коде редактора): xs без своего значения берёт значение sm, если у sm оно своё, иначе md, иначе lg. Поэтому правка на планшете меняет и телефон, пока у телефона нет своего значения. Наследуется каждое поле отдельно (`x`, `y`, `width`, `height`, `axis`, `rotate`, `overflow`, `pointer`), так же — высота холста `grid.<bp>.height`. `visible` (видимость на устройстве) не наследуется и от `override` не зависит.
- **Единицы.** `x`, `y`, `width`, `height` бывают `"unit": "px"` или `"%"` (кнопка «px» справа от поля переключает px ↔ %, значение пересчитывается). `x` и `width` в % — от ширины оси слоя (холст брейкпоинта, а при «Контейнер: Окно» — ширина окна), `y` и `height` — от высоты холста. На сайте это `left: …%`, `width: 43.33%` (проверено 12.11.2026: ширина 520 px → 43,3 %). У поворота только `deg`, у высоты секции только px.
- **Проверено импортом и на сайте (12.11.2026).** Секция из `scripts/creatium.py` с `w="50%"`, `xs=dict(w="90%")`, слоем «всё в %» (`x="10%", y="60%", w="20%", h="10%"`), полосой `z_rect(0, 0, "100%", 8, wide=True)` и заголовком `size=48, size_md=40, size_sm=32, size_xs=24, align="center", align_xs="left"` вставлена через «Импорт»: редактор сохранил `unit: "%"` и `text.<bp>.size` без изменений, затем страница опубликована и измерена на окнах 1600 / 1100 / 800 / 375 (после проверки секция удалена, страница переопубликована). Результат одинаков в редакторе и на сайте:

| | lg (1200 × 500) | md (960 × 500) | sm (720 × 500) | xs (320 × 600) |
| --- | --- | --- | --- | --- |
| `w="50%"`, начало по центру | 600, x = 300 | 480, x = 240 | 360, x = 180 | своё `90%` → 288, x = 16 |
| `x="10%" y="60%" w="20%" h="10%"` | 120 / 300 / 240 / 50 | 96 / 300 / 192 / 50 | 72 / 300 / 144 / 50 | 32 / **360** / 64 / **60** |
| «Окно» + `w="100%"` | вся ширина окна (1585) | 1085 | 785 | 360 |
| заголовок | 48 px, по центру | 40 px, по центру (выравнивание унаследовано) | 32 px | 24 px, влево |

  Выводы: проценты пересчитываются на каждом брейкпоинте от **его** холста — `y` и `height` в % берут высоту холста текущего устройства (на xs 600, а не 500); ширина в % у слоя «Окно» тянется на всё окно на любом экране; `size_md`/`size_sm` и `align_xs` работают, а не заданное (выравнивание на md/sm) наследуется по цепочке. Тестовый JSON — `samples/zero/editor/zero-pct-test.json`.
- Необязательные ключи (`rotate`, `overflow`, `pointer`, `visible`, `mirror`, `locked`) при отсутствии берутся по умолчанию: 0°, показать, обычный курсор, виден, без отражения, не заблокирован.

### Панель слоя → JSON (проверено)

| В панели | Значения | Ключ |
| --- | --- | --- |
| Устройства (телефон · планшет · ноутбук · десктоп) | вкл / выкл | `<bp>.visible` |
| Видимость → «Настроить» | гости, участники, условия | `visibility.vals` |
| Контейнер | Секция / Окно | `axis.wide`: `false` / `true` |
| Привязка | Ручная / Авто | `axis.auto`: `false` / `true` (см. ниже) |
| Начало координат | 9 точек | `axis.x`: `left` · `center` · `right`; `axis.y`: `top` · `middle` · `bottom` |
| Положение X, Y; Ширина; Высота | px или % (кнопка «px» у поля) | `x`, `y`, `width`, `height` (`unit`) |
| Флажок слева от параметра (только на md / sm / xs) | вкл — своё значение, выкл — серое поле с унаследованным | `<bp>.override.<поле>` |
| Поворот | градусы | `rotate: {"value": 15, "unit": "deg"}` |
| Переполнение | Показать / Скрывать | `overflow`: `true` / `false` |
| Курсор | Обычный / Сквозной | `pointer`: `true` / `false` (сквозной — клики проходят насквозь) |
| Отразить по горизонтали / вертикали | кнопки на панели | `mirror.horizontal` / `mirror.vertical` |
| Замок | кнопка в заголовке «Слой» | `locked` |

**Как считаются X и Y.** От выбранной точки начала координат у элемента до той же точки холста. Для «справа» / «снизу» X и Y обычно **отрицательные**: X = −20 — правый край слоя в 20 px **внутрь** от правого края холста (проверено на сайте 12.11.2026). Пример на холсте 1200 × 560, элемент 60 × 60 в левом верхнем углу на (100, 280):

| Начало координат | X | Y | Формула |
| --- | --- | --- | --- |
| левый верхний | 100 | 280 | от левого и верхнего краёв |
| центр | −470 | 30 | центр элемента минус центр холста: 130 − 600, 310 − 280 |
| правый нижний | −1040 | −220 | правый/нижний край элемента минус край холста: 160 − 1200, 340 − 560 |

**Привязка.** «Авто» — редактор сам привязывает слой к ближайшей стороне холста (**проверено 12.11.2026: слой, перетащенный из панели элементов, получает «Ручную»; «Авто» ставится группе при группировке**, см. гл. 44); при смене ширины на брейкпоинтах слой меняет положение от этой стороны и своих координат. «Ручная» — сторону выбираете сами в «Начале координат», X/Y задаются от неё: так верстают «до пикселя». Генератор скилла по умолчанию пишет «Ручную» с явным `origin`.

**Как «Авто» выбирает сторону** (код редактора, функция `auto`): свободный ход слоя по ширине (холст − ширина слоя) делится на три равные части; центр слоя в левой трети → начало координат слева, в средней → по центру, в правой → справа. По вертикали так же: верх / середина / низ. Сторона пересчитывается при каждом перетаскивании, X/Y пересчитываются от новой стороны, внешне слой не сдвигается. Поэтому у слоя с «Авто» после перетаскивания может поменяться начало координат — для точной вёрстки ставь «Ручную».

«Контейнер: Окно» пересчитывает X от края окна браузера, а не холста (100 → 516,5 при окне шире холста). На сайте ось такого слоя — `width: 100%` окна вместо 1200/960/720/320 (класс `lg-wide` и т. п.); в сочетании с шириной в % слой тянется на всю ширину окна на любом экране (гл. 43).

**Панель инструментов:** сетка (только в редакторе); сгруппировать / разгруппировать; отразить по горизонтали / вертикали; выровнять по левому краю, центру, правому краю, верхнему краю, середине, нижнему краю; на передний / задний план. Выравнивание и порядок — действия редактора: в JSON остаются итоговые `x`/`y` и порядок слоёв.

### Элементы подробно

**Текст** (`type: "text"`): поле `text` — тот же объект, что `data.text` у `WidgetText`. В `lg` нет `height`. Оформление текста тоже по брейкпоинтам: `text.<bp>` = `{override: {align, font, weight, size, intervals, columns, color}, align, font, weight, size, intervals: {leading, tracking}, columns, color}` с той же цепочкой наследования xs → sm → md → lg. В редакторе: переключись на устройство и поменяй размер в панели форматирования — запишется `text.xs.size` с `override.size: true` (пример на «Зероблок»: заголовок 64 → xs 34, абзац 18 → xs 15, цифры 32 → xs 22). Скрипт: `z_text(…, size=64, size_md=56, size_xs=34, align_xs="center")`. Цвет `source: "contrast"` считается от **фона секции**, а не от прямоугольника под текстом: на тёмной плашке в светлой секции текст выйдет тёмным. Тогда задают свой цвет (`source: "self"`) или фон секции.

**Картинка** (`LayerImage`): `data.image.vals.src` (`file`, `size`), `alt`, `title`, `link`, `action`, `scale`, `decorRadius`… **Действие** (проверено импортом и на сайте 12.11.2026): `action: "none"` · `"open"` («Увеличить картинку» — на сайте `<a class="fancybox" data-group>` на файл, просмотр во всплывающем окне; поле «Группа картинок» = `group` (AST): картинки с одинаковой группой листаются вместе) · `"link"` («Открыть ссылку» — поля «Ссылка» `link` (AST, {x}), «В новой вкладке» `newtab`, «Атрибут rel="nofollow"» `nofollow`; на сайте `<a href target="_blank" rel="nofollow">`). **Пропорции берутся из файла**: вертикальное фото с `size` 1600×1000 редактор нарисовал 400×600, и оно вылезло за секцию. `src.size` и `height` должны соответствовать реальной картинке.

**Эффекты слоя** (вкладка «Эффекты» у прямоугольника и других элементов) — в `data.style.vals` элемента: `wow` (вкл.), `wowType` (`fadeInUp`…, гл. 39), `wowDelay` (0–5 с), `hover`, `hoverType` (`hvr-grow`…). Проверено: импорт принят, панель показывает «Включить анимацию при прокрутке» + FadeInUp + 0,5 с; на сайте у элемента классы `fadeInUp hvr-grow`.

**Прямоугольник** (`LayerRectangle`): `data.style.vals` с ключами стилей виджета: `bgType`, `bgColor`, `bgColor_Alpha`, `borderRadius`, `borderWidth`, `borderStyle` (`none` / `solid`), `borderColor`, `shadow*`, а также фон-картинка и фон-видео (`bgImage*`, `bgVideo*`).

**Фигура** (`LayerFigure`): `data.left/top/width/height` — система координат `path` (как `viewBox`), `data.path` — SVG-путь, заливка в `data.settings.vals`: `fill` (`color` и др.), `color`, `color2` + `gradientDirection`, `image`, `fillOpacity` (0–100), `strokeWidth`, `strokeColor`.

**Видео** (`LayerVideo`): `data.settings.vals` — `videoService` (`youtube` / `vimeo` / `rutube` / `kinescope` / `vkvideo` — **пять сервисов**, см. гл. 44), `videoYoutubeSrc` / `videoVimeoSrc` / `videoRutubeSrc` / `videoKinescopeSrc` / `videoVkvideoSrc` (AST со ссылкой), `videoAutoplay`, `videoLoop`, `videoYoutubeRel`, `videoYoutubeLogo`. На сайте — iframe YouTube (проверено).

**Карта** (`LayerMap`): `data.settings.vals` — `service` (`yandex` / `google`), `yandex` и `google`: `center` [широта, долгота], `point` (метка), `zoom`, `type`; `google_api` (ключ), `yandex_builder` (код конструктора карт).

**Иконка SVG** (`LayerIcon`): `data.icon.vals.src` — `file`, `svg` (SVG целиком), `viewbox`, `pack`; `color`, `decor`, `scale`. Иконки-картинки (`icons-catforce` и т. п.) — обычная `LayerImage`.

**HTML** (`LayerMetaHtml`): `data.settings.vals` как у HTML-компонента — `html`, `css`, `meta_js`, `meta_js_lazy`, `meta_cdn`, `embeds`, `variables`, `tabs`; плюс `data.embeds`, `data.templates`, `data.height_mode`. Проверено на опубликованной странице:

- **JS работает**, сигнатура та же (`page`, `el`, `params`), но по умолчанию **лениво** (`meta_js_lazy: true`): скрипт запускается, когда слой появляется на экране.
- **Встраивания `[[слот]]` работают** — и в редакторе, и на сайте.
- `height_mode: "auto"` — пункт «HTML с автоматической высотой»: высота по содержимому, у слоя нет `sizing`. `"fixed"` — «с фиксированной высотой»: высота слоя своя (`sizing.vertical: true`), корень растягивается CSS-ом `position: absolute; width: 100%; height: 100%`.
- Ключи встроенных шаблонов редактора названы наоборот (`metahtml-autoheight` содержит `"fixed"`) — ориентируйтесь на `height_mode`.
- Экспорт выбрасывает ключи со значениями по умолчанию (`meta_js`, `embeds`…), импорт их принимает.

**Видимость слоя на сайте** (проверено 12.11.2026): слой с «гостям — нет» (`showToGuests: false`) и слой с ложным условием (`showCondition`: «a» `is` «b») **отсутствуют в HTML** опубликованной страницы для гостя; слой с истинным условием («a» `is` «a») выводится. Редактор вычисляет видимость сразу (сам считается гостем): такие слои на холсте скрыты, в списке «Слои» — перечёркнутый глаз. Ссылка `<a href target="_blank">` внутри текста слоя сохраняется на сайте.

**«Стекло»** (Эффекты): `LayerMetaHtml` с `<div class="glass">` и `backdrop-filter: blur(…)`. Настройки (панель ↔ ключ, диапазон): «Фон»: «Цвет фона» `color`, «Непрозрачность» `opacity` 0–100, «Размытие фона» `blur` 0–40; «Обводка»: «Скругление обводки» `radius` 0–100, «Толщина обводки» `border_width` 0–20, «Цвет обводки» `border_color`, «Яркость обводки» `border_opacity` 0–100; «Тень»: «Размер тени» `shadow_size` 0–40, «Яркость тени» `shadow_opacity` 0–100, «Цвет тени» `shadow_color` (проверено в панели 12.11.2026).

**Группа** (`LayerGroup`): слой `type: "node"`, в `cont.sources` — `LayerGroup` с собственными `data.layers` (тот же формат слоёв, координаты от левого верхнего угла группы) и `data.grid` (высота группы). Ширина группы в JSON не хранится — считается по вложенным слоям. При группировке редактор пересчитал вложенным слоям `axis`. **Адаптив группы работает в обе стороны** (проверено на сайте 12.11.2026): своя позиция группы `z_group(..., md=dict(x=300), xs=dict(x=20, y=300))` и свои значения вложенных слоёв `xs=dict(x=8, y=100, w=100)` внутри группы применяются на своих брейкпоинтах.

**Поворот** — всегда вокруг центра слоя (`transform: rotate()` на `.cont`, `transform-origin` = центр), независимо от начала координат; X/Y и рамка слоя от поворота не меняются (повёрнутый угол может вылезти за холст).

**Переполнение «Скрывать»** (`overflow: false`) на сайте — `overflow: hidden` на обёртке `.zero-layer`, а она размером **со всю секцию**: слой обрезается по границам секции, а не по своей рамке (проверено: длинное слово в тексте шириной 100 px не обрезалось ни при «Скрывать», ни при «Показать»). Нужно, когда слой (картинка, повёрнутая фигура) вылезает за секцию на соседнюю: с «Показать» иллюстрация из теста налезла на следующую секцию.

**Длинные слова без пробелов**: в редакторе текстовый слой переносит их по буквам, на сайте — нет (слово 460 px в слое 100 px торчит вправо). Не полагайся на перенос, проверяй на сайте.

### Как это выглядит на сайте

```
.section-zero
  .zero-layer-axis.lg-left.lg-top      ← холст 1200 × H; классы начала координат по брейкпоинтам
    .zero-layer-frame                  ← position: relative; left/top (или right/bottom) = x/y
      .cont                            ← transform: поворот и отражение
        .node.layer.layer-rectangle    ← сам элемент (.layer-metahtml, .layer-image …)
```

### Страница целиком

Экспорт страницы (`page-with-zero.html`): `{"redactor", "sections": [...], "globals": {...}, "commons": [...]}`.

- `sections` — секции в том же формате, что при импорте одной секции.
- `globals` — палитра (`colors[i].id` = `global.id` в цветах, глава 7), шрифты, `screens`, `screenSizes`, `screenXsPadding`, cookie-плашка.
- `commons` — общие секции (шапка, подвал) с привязкой к страницам.
- **Перенос всей страницы — «Страница» → вкладка «Трансфер».** Кнопка «Скопировать текущую страницу целиком» кладёт JSON страницы в буфер; пока открыта эта вкладка, Cmd+V (Ctrl+V) **заменяет текущую страницу** скопированной. Формат — как у экспорта страницы выше. Это заменяет все секции страницы, а также `globals` и `commons` целиком (по коду, гл. 16) — делайте только на новой или тестовой странице, а одиночные секции по-прежнему вставляйте через «Импорт».

### Сборка скриптом

`scripts/creatium.py`: `zero_section(layers, height=dict(lg=…, xs=…), bg=…)`, `zero_widget(...)` + `plain_section([...])`. Слои: `z_text`, `z_image` (размер читается из файла), `z_rect(radius=…, border_color=…)`, `z_figure`, `z_html(js=…, sources=…, height_mode="auto"|"fixed")`, `z_container([виджеты])`, `z_video`, `z_map`, `z_glass(color_hex, opacity, blur, radius, border_hex, …)`, `z_group([слои])`. Межбуквенный интервал `z_text(tracking=…)` задаётся **в em** (проверено: 0.3 — широкая разрядка надзаголовка, 3 — буквы разлетаются). Общие параметры любого слоя: `origin=("right", "bottom")`, `wide`, `auto`, `rotate`, `overflow`, `pointer`, `mirror="h"|"v"|"hv"`, `hidden_on=("xs",)`, `md=`/`sm=`/`xs=dict(x, y, w, h, origin, rotate, …)`. Шаблоны — `assets/zero.json`, примеры — `examples/zero_section.py` и `examples/zero_all_elements.py` (вставлен и опубликован). `lint` проверяет `index`, координаты и тип слоёв, в том числе внутри групп.

## 15. Таблицы: вывод записей в блоках

Записи таблицы (товары, статьи блога, сотрудники…) выводятся блоками: один блок-шаблон повторяется по каждой записи, а тексты и картинки внутри него подставляют значения колонок. Проверено 10 ноября 2026 на таблице «Товары»: подключение в редакторе, экспорт после каждого шага, вставка сгенерированной секции, публикация. Экспорты — `samples/tables/`.

### Где что

- **Сами таблицы** создаются в личном кабинете Креатиума, раздел «База данных». Источники: таблицы Креатиума, Google Sheets, Airtable, Notion, Directual, API ([справка](https://creatium.academy/help/displaying-information-from-tables-in-the-editor)).
- **Куда подключаются:** «Секция с блоками» (`SectionElements`) и виджет «Набор блоков» (`WidgetElements`, разбор ниже — «Виджет «Набор блоков»»). Виджет можно поставить в любую секцию, колонку или контейнер зеро-блока.
- **Как:** «Настройки блоков» → вкладка «Данные» → «Подключение к таблице»: «Не выбрано», «Формула» или имя таблицы. После выбора появляются вкладки:
  - **«Запрос»** — «Фильтры» («Добавить фильтр»), «Сортировка» («Добавить сортировку»), «Количество записей» (по умолчанию 10), «Пропуск записей» (0);
  - **«Результат (N)»** — предпросмотр записей; в редактор загружается не больше 20 записей;
  - **«Переменная: table»** — имя переменной и её предпросмотр.
- После «Применить» добавляются опции: «Включить пагинацию (нумерацию страниц)» и «Параметр адресной строки для пагинации» (`page`), «Текст на случай, если ничего не найдено», «Обновить страницу, если ничего не найдено».

### Переменная таблицы

```json
{"table": {
  "index": 0,
  "current": {"title": "1", "name_item": "Кошелек", "price_item": 100, "photo_item": "https://…/product1.png"},
  "rows": [ {…}, {…}, {…} ],
  "count": 3, "totalCount": 3
}}
```

Ключи колонок (`name_item`, `price_item`, `photo_item`) — это не подписи колонок («Название товара»…), а их внутренние ключи; смотрите их в предпросмотре вкладки «Переменная». Внутри блока `current` — запись этого блока.

### JSON секции

```json
{"className": "SectionElements", "data": {
  "settings": {"vals": {"cols_x_all": 3, "cols_x_sm": 2, "cols_x_xs": 1, "vpaddings_x_all": 30, "hpaddings_x_all": 30,
                         "empty": "Таблица пустая", "empty_reload": false, "pagination_enable": false,
                         "pagination_parameter": "page", …}},
  "cont1": {"sources": [ заголовок и подзаголовок секции ]},
  "cells": {
    "query": {"from": "6af2f94d6d042cdefb037d93"},
    "variable": "table",
    "cont": {"sources": [ {"className": "WidgetElement", "data": {"style": {…}, "settings": {…},
                            "cont": {"sources": [ виджеты блока ]}}} ]}
  }}}
```

- `cells.query.from` — ID таблицы (виден в экспорте после подключения). Без таблицы `query: {}`, а в `cells.cont.sources` лежат все блоки по отдельности; после подключения остаётся **один блок-шаблон**.
- Фильтры, сортировка и количество записей тоже лежат в `query` — см. «Запрос: фильтры, сортировка, количество» ниже.
- `WidgetElement.settings.vals` содержит `role`, `name`, `price`, `image`, `link`, `link_href` — по названию, роль блока как карточки товара для корзины и ссылка блока **[?]**.

### Запрос: фильтры, сортировка, количество

Проверено 10 ноября 2026: фильтр по цене из адресной строки, сортировка по убыванию и лимит собраны скриптом, вставлены и опубликованы. На сайте без параметра видны все товары, с `?max_price=150` только один, с `?max_price=1000` два. ([справка по фильтрам](https://creatium.academy/help/product-filters))

```json
"query": {
  "select": "*",
  "from": "6af2f94d6d042cdefb037d93",
  "where": {
    "operator": "and",
    "filters": [
      {"field": "price_item", "type": "lower than or equal", "formula": "",
       "value": {"datamix": {"ast": "4.4"}, "children": [
         {"type": "Variable", "variable": {"target": "string", "source": "get-parameter", "id": "max_price", "fallback": ""}}
       ]}}
    ],
    "ignore_empty": true
  },
  "order": [{"field": "price_item", "type": "desc", "formula": ""}],
  "limit": 6,
  "skip": 0
}
```

- **Фильтр** — «Добавить фильтр»: колонка (`field`), условие (`type`), значение (`value`, AST: число или текст в узле `Code`, переменная в узле `Variable`). Значения условий:

| Панель | `type` |
| --- | --- |
| Текст: Равняется / Не равняется | `is` / `is not` |
| Содержит / Не содержит | `contains` / `does not contain` |
| Начинается на / Оканчивается на | `starts with` / `ends with` |
| Один из вариантов | `in` |
| Числа: Равняется / Не равняется | `equal` / `not equal` |
| Больше чем / Меньше чем | `higher than` / `lower than` |
| Больше или равно / Меньше или равно | `higher than or equal` / `lower than or equal` |
| Пустое / Не пустое / Формула | `is empty` / `is not empty` / `formula` |

- **«Игнорировать фильтры с пустыми значениями»** — `where.ignore_empty`. Если параметра нет в адресе, фильтр не действует и показываются все записи.
- **Значение из адресной строки** — «{x}» → «Источник данных: Адресная строка»: «Переменная» (`id`, имя GET-параметра), «Значение по умолчанию» (`fallback`), «Значение в редакторе» (только для предпросмотра, в JSON секции не сохраняется), «Модификатор» (не используется, URL, компонент URL, нижний/верхний регистр, HMAC SHA-256). Другие источники: «Карточка товара», «Переменные сайта», «Формула», «Данные пользователя».
- **Сортировка** — «Добавить сортировку»: `order[]` из `{field, type: "asc" | "desc" | "formula", formula}`.
- **«Количество записей» / «Пропуск записей»** — `limit` (по умолчанию 10) / `skip` (0). Нумерация страниц — `settings.vals.pagination_enable` + `pagination_parameter` (`page`).
- **Как пользователь меняет фильтр на сайте:**
  - ссылки вида `?max_price=150` (пример: HTML-компонент со ссылками-«чипсами» над карточками, проверено);
  - или форма Креатиума с действием «Фильтр»: у каждого поля «предзаполнение» → «Адресная строка» с тем же именем переменной, что у фильтра (по справке, не проверено **[?]**). Такая форма — исключение из правила «формы — в заявки»: она не отправляет заявку, а меняет адрес.
- **Подводный камень интерфейса:** панель «Настройки блоков» закрывается от кликов мимо неё и при прокрутке, а несохранённые изменения пропадают. Нажимайте «Применить» до закрытия панели. Надёжнее собрать запрос скриптом и вставить через «Импорт».

Скрипт: `blocks_section(..., filters=[tfilter("price_item", "<=", url_param("max_price"))], order=[torder("price_item", desc=True)], limit=6, extra=[виджеты под заголовком])`. Условия — подписи из панели или значения из таблицы выше (`"<="`, `"Содержит"`, `"contains"`). Пример — `examples/table_products.py`.

### Привязка полей

**Текст** — кнопка «{x}» на панели выделенного текста: «Источник данных» (таблица), «Переменная» (колонка), «Модификатор». В AST текста появляется узел `Variable`; его можно смешивать с обычным текстом:

```json
"html": {"children": [
  {"type": "Variable", "variable": {"target": "string", "source": "variable-table",
                                    "source_id": "6af2f94d6d042cdefb037d93", "id": "price_item"}},
  {"type": "Code", "code": " ₽"}
]}
```

**Картинка** — настройки виджета «Картинка» → «Источник»: «Загруженное», «Карточка товара», «Переменные сайта», «Формула», «Данные пользователя» или таблица («Товары») → колонка типа «Картинка». В JSON:

```json
"src": {"source": "variable-table", "source_id": "6af2f94d6d042cdefb037d93", "variable_id": "photo_item",
        "file": "…запасная картинка…", "size": [900, 900]}
```

По справке, на шаблонных страницах (страница записи) используется формула `pageItem.<колонка>` **[?]**.

### Сборка скриптом

`scripts/creatium.py`: `blocks_section(виджеты_блока, table_id=…, title=…, subtitle=…, cols=(3, None, 2, 1), card_bg=…, card_radius=…, bg=…)`, внутри блока — `bound_image(table_id, "photo_item")`, `bound_text([("name_item",)], table_id, "h3")`, `bound_text([("price_item",), " ₽"], table_id)`, обычные `text()`/`button()`. Узел переменной — `tvar(поле, table_id)`. Каркас — `assets/blocks-section.json`, пример — `examples/table_products.py` (вставлен и опубликован). ID таблицы и ключи колонок узнайте у пользователя или из экспорта секции, подключённой к таблице.

### Виджет «Набор блоков» (`WidgetElements`)

Проверено 13.11.2026 на тестовой странице: вставка из меню, подключение таблицы «Товары», привязка текста через {x}, правки в карточках, экспорт до и после подключения (`samples/tables/widget-elements-0*.json`), черновик сайта (предпросмотр). Также разобран код виджета в `redactor.js`. Тестовую страницу не публиковали.

**Где в интерфейсе.** Верхняя панель → «Блоки». В списке группы: «Блок» (6 видов, `WidgetElement`), «Номер блока или слайда» (`WidgetElementNumber`), «Ограничитель ширины», «Растягиватель», **«Набор блоков»** (плитка «Блок 1 / Блок 2 / Блок 3»). Клик по названию группы прокручивает к ней список. Виджет вставляется **перетаскиванием** плитки в секцию. Бросать на нижнюю половину существующего виджета: первая попытка с броском на пустое место не вставила ничего.

**Чем отличается от «Секции с блоками».** Это то же самое, только виджетом: те же `cells.query`, `cells.variable`, «Пагинация», «Текст на случай, если ничего не найдено», тот же выпадающий список таблиц («Не выбрано», «Формула», таблицы сайта). Своих заголовка и подзаголовка нет. Вместо них флажки «Контейнер сверху» / «Контейнер снизу» (`container_top`/`container_bottom` → встраивания `cont1`/`cont2`, отступ до блоков = вертикальный отступ).

**JSON** (живой экспорт, а не шаблон `Sources.widgets.elements`: тот в старом формате `cells.template/basic/ibs`, редактор переводит его миграцией 4.4):

```json
{"className": "WidgetElements", "data": {
  "settings": {"vals": {"cols_x_all": 2, "cols_x_md": null, "cols_x_sm": null, "cols_x_xs": null,
     "valign": "top", "halign": "left", "stretch": false, "container_top": false, "container_bottom": false,
     "vpaddings_x_all": 10, "hpaddings_x_all": 10, "…_x_md/sm/xs": null,
     "empty": "", "empty_reload": false, "empty_reload_timeout": 5000,
     "pagination_enable": false, "pagination_parameter": "page"}},
  "cont1": {"sources": []}, "cont2": {"sources": []},
  "cells": {"query": {"from": "<id таблицы>", "where": {…}, "limit": 6}, "variable": "table",
            "cont": {"sources": [ {"className": "WidgetElement", …} ]}}}}
```

**Панель** (гаечный ключ), вкладки «Данные», «Вид», «Отступы»:
- «Данные» — «Подключение к таблице» → «Запрос» / «Результат (N)» / «Переменная: table», «Применить» (как в секции выше). По умолчанию «Количество записей» = **6** (у секции 10).
- «Вид» — «Колонки» **1–9** для каждого устройства (`cols_x_all/md/sm/xs`, `null` = как десктоп), «Вертикальное выравнивание» (`valign`), «Горизонтальное выравнивание» (`halign` → класс `halign-left|center|right`: по смыслу так встаёт неполный последний ряд **[?]**), «Растягивать» (`stretch` → класс `valign-stretch`: по смыслу одинаковая высота блоков в ряду **[?]**), «Контейнер сверху/снизу».
- «Отступы» — «Горизонтальные» 0–50 и «Вертикальные» 0–100, шаг 10, отдельно для каждого устройства.
- Вёрстка: `.w-elements-grid` → `.cont` с `gap: <верт>px <гор>px`, ширина блока `calc(100% / N − gap + gap / N)`.

**Подключение таблицы — что происходит с блоками:**
- **Остаётся только первый блок, он становится шаблоном записи.** Было 3 статичных блока («Блок 1/2/3»), после «Применить» стало 4 карточки (по записям «Товаров»), и **во всех «Блок 1»**. Блоки 2 и 3 удалены: в экспорте `cells.cont.sources` из одного блока (`cleanData` оставляет `slice(0, 1)`). Поэтому сначала оформи первый блок, потом подключай таблицу.
- Кнопка «Применить» в панели оказалась ниже края окна, а при прокрутке панель закрывается. Сработал синтетический клик: `[...document.querySelectorAll('button')].find(b => b.textContent.trim() === 'Применить').click()`.
- **{x} в тексте блока** (выдели хотя бы символ, появится плавающая панель, кнопка {x}): «Источник данных» по умолчанию уже «Таблица «Товары»», «Переменная» — подписи колонок (Title, Название товара, Цена товара, Фото товара, ЧПУ, SEO Title, Описание товара…). В JSON — тот же узел `Variable` (`source: "variable-table"`, `id: "name_item"`), что в секции. Выделенный символ заменяется переменной.

**Синхронизация записей (проверено):** все карточки — это **один и тот же блок-шаблон**, выведенный по разу на каждую запись. Любая правка в любой карточке сразу применяется ко всем:
- текст «Товар:», набранный в 1-й карточке, после снятия фокуса появился во всех четырёх (пока курсор в поле, остальные показывают старый текст);
- «★ », добавленное в **3-й** карточке, тоже ушло во все, включая 1-ю. Редактировать можно любую карточку, не только первую;
- «Дублировать» текста в 4-й карточке добавил второй текст **во все** карточки (структура блока общая);
- переменная, выбранная в {x}, сразу показала в каждой карточке значение своей записи (Title: 1, 2, 5…; затем Кошелек / Сумка / Телефон / Часы).
Отдельно оформить одну запись нельзя: различия делаются только данными (колонки таблицы, условия видимости по значению колонки).

**На сайте** (черновик): 4 карточки с данными приходят **готовым HTML с сервера**: в исходнике страницы есть «Кошелек… Часы», атрибута `data-repeater-query` нет. Записи видны поисковикам и без JavaScript. Обновятся ли карточки без переопубликования после правки записей в «Базе данных» — не проверялось **[?]** (по устройству вывода — серверный рендер при запросе страницы).

**«Номер блока или слайда»** (`WidgetElementNumber`) — HTML-виджет с переменными `_index` (номер блока, с 1) и `_total` (сколько блоков). Работает внутри блока «Набора блоков» / «Секции с блоками», а также в слайдере, вкладках и квизе (по коду).

**Скрипт:** `blocks_set([[виджеты блока], …], table_id=…, cols=(3, None, 2, 1), gap=(20, 20), top=[…], bottom=[…], card_bg=…, card_radius=…, card_pad=…, filters=…, order=…, limit=…)` — виджет, кладётся в `plain_section([...])`, колонку `grid()` или `z_container()`. С `table_id` берётся только первый блок. Шаблон — `assets/widgets/elements.json` (живой экспорт). Проверено импортом 13.11.2026: 4 карточки «Кошелек 100 ₽ … Часы 1200 ₽» в 3 колонки, контейнер сверху.

## 16. Шрифты и палитра страницы («Страница» → «Шрифты» / «Цвета»)

Проверено в редакторе 11 ноября 2026 на тестовой странице. Всё лежит в `globals` страницы (экспорт страницы, `App.page.globals` в редакторе): `globals.fonts` и `globals.colors`. Через «Импорт» отдельного виджета или секции они **не** передаются — это настройки страницы.

### Шрифты

```json
"fonts": {"text": "Open Sans", "header": "TTNorms Medium",
          "using": [{"code": "@font-face {…}", "names": "'Manrope', sans-serif"}, …]}
```

- `using` — список шрифтов страницы. `names` — значение `font-family` (с запасным семейством), `code` — CSS-код шрифта (`@font-face`); у системных шрифтов (Arial, Georgia…) `code` пустой. Порядок списка = порядок в выпадающих списках.
- `text` — «Шрифт для текста», `header` — «Шрифт для заголовков»: имя семейства без кавычек (`Manrope`).
- **Как добавить свой шрифт (проверено):** «Добавить шрифт» создаёт запись `{"code": "", "names": "'New font', sans-serif"}`. Карандаш у записи открывает окно с двумя полями: **«CSS-код шрифта»** и **«Свойство font-family»**. Вписываешь `@font-face` и `'Manrope', sans-serif`, шрифт сразу появляется в обоих выпадающих списках («Шрифт для текста», «Шрифт для заголовков») и в панелях текста. Выбрал в списке — текст страницы сразу сменил гарнитуру (проверено на Manrope).
- Запасной вариант без Google CSS — `@font-face` с прямой ссылкой на файл: Google Fonts отдаёт `woff2` на `fonts.gstatic.com` (достать ссылки: `curl -A "Mozilla/5.0 … Chrome/120" "https://fonts.googleapis.com/css2?family=Manrope:wght@400;700&display=swap"`, подмножества `cyrillic` и `latin` — две записи с `unicode-range`). У переменных шрифтов один файл на все веса: `font-weight: 200 800`. Для кириллицы нужно подмножество `cyrillic`, иначе русский текст пойдёт запасным шрифтом. Помощник: `font_face_css()`.
- **Проще всего — `@import` с Google Fonts (способ пользователя, на скриншоте в списке шрифт отображается):** в «CSS-код шрифта» вставляется строка из Google Fonts «Get embed code → @import», в «Свойство font-family» — просто название семейства (`Sofia Sans Extra Condensed`, без кавычек и запасного семейства):
  ```
  @import url('https://fonts.googleapis.com/css2?family=Rubik:wght@300;400;500;600&family=Sofia+Sans+Extra+Condensed:ital,wght@0,100;0,200;1,100&display=swap');
  ```
  Одна запись может подключать несколько семейств в одном `@import`. Помощник `google_font_import("Rubik:wght@300;400;500;600", "Sofia+Sans+Extra+Condensed:ital,wght@0,100;0,200")`. Мы этот способ сами не прогоняли (**[?]** применение на опубликованной странице), но он рабочий у пользователя; `<link>` не нужен.
- Кнопка «Добавить из списка» (готовые шрифты Креатиума) и загрузка своих файлов — не исследованы **[?]**. Встроенные шрифты Креатиума лежат на `//static.creatium.app/fonts/…` (TTNorms, Bebas Neue, Uni Sans, Sladkoeshka).
- Шрифты в списке рекомендуется держать не более 2–3 веб-шрифтов (подсказка редактора: страница грузится быстрее).
- Удалять шрифты можно ✖ в списке (запись убирается из `using`).
- В HTML-компоненте шрифт сайта наследуется: не задавай `font-family`; нужен шрифт заголовков/текста явно — как у соответствующего виджета.

### Палитра («Цвета»)

```json
"colors": [{"id": 0, "title": "Глобальный цвет", "data": [0.606, 0.887, 0.516], "active": true},
           {"id": 8, "title": "Золото", "data": [0.109, 0.45, 0.608], "active": true}, …]
```

- `data` — **HSL (+ альфа) в долях 0–1** (то же, что в главе 7): `rgb(200,169,110)` = `[0.109, 0.45, 0.608]`. Это подтверждает, что в главе 7 цвет именно HSL, а не RGB.
- `id` — номер цвета; именно его указывают в `global.id` (см. ниже). `id 0` — «Глобальный цвет», он же цвет по умолчанию для `source: "global"` без номера (акцент кнопок, ссылок). Новые цвета получают следующий `id` (8, 9…), старые номера не переиспользуются.
- `active` — показывается ли цвет в палитре. Страница по умолчанию хранит 8 цветов, активен только `id 0`; `id 1–7` («Цвет акцента», «Синий», «Бирюзовый», «Зеленый», «Оранжевый», «Красный», «Розовый») — неактивные заготовки.
- **Интерфейс:** вкладка «Цвета» → «Добавить цвет» создаёт запись с названием «Новый цвет» и случайным цветом (`active: true`). Поле названия — текстовое; поле цвета — текст вида `rgb(200,169,110)`. **Значение цвета принимается только при вводе с клавиатуры и Enter** — выставление `value` скриптом меняет лишь название. Кнопка ✖ у цвета **не удаляет** запись, а ставит `active: false` (данные и `id` остаются). Кнопка-«прицел» выбирает цвет пипеткой.
- **Особое название:** цвет с именем «Цвет всех ссылок на странице» меняет цвет всех ссылок страницы (подсказка в интерфейсе).
- **Ссылка на цвет в JSON** — как в главе 7: `{"source": "global", "global": {"id": 8, "transform": []}}`. Помощник `palette_color(8)` (`transform` по умолчанию `[["l","rel",0]]`, `[["l","dec",0.2]]` — темнее). Так сделаны цвета всех встроенных виджетов в `Sources.widgets` (`block1`, `badge`… — `{"id": 0, "transform": []}`), то есть смена палитры перекрашивает виджеты, привязанные к цвету сайта.
- В HTML-компоненте настройка цвета с `source: "global"` и `global.id` даёт в шаблоне обычный цвет: `{{acc}}` → `rgb(…)`, `{{acc.l_dec(0.2)}}`.

### Сверка с документацией Креатиума (creatium.academy/help/global-fonts-and-colors, 11 ноября 2026)

Совпало с нашими проверками: инструменты — «Страница» → «Шрифты»/«Цвета»; два шрифта страницы (заголовки и обычный текст); цвета не делятся на группы, их можно добавлять сколько нужно; изменение глобального цвета меняет его везде, где он использован; свой цвет можно ввести вручную в формате RGB.

Новое из документации (в нашей проверке не было):
- **Как выбрать цвет палитры в виджете или секции:** настройки (значок «капелька») → «Фон» → пункт с «Цвет» → кнопка с **глобусом** (это и есть `source: "global"`). Кнопка с текущим цветом открывает свой цвет (`source: "self"`).
- **Шрифт виджета привязан к глобальному через «тип шрифта»:** в настройках виджета тип шрифта выбирается «заголовок» или «обычный текст» — тогда смена шрифта страницы меняет и виджет. У части виджетов настройки шрифта нет, они всегда берут шрифт обычного текста.
- **Ловушка:** если в виджете «Текст» выбрать шрифт, отличный от глобального, вернуть глобальный через настройки нельзя — только удалить виджет или убрать стили шрифта из исходного кода. Поэтому `text(font=…)` задавать только по явной просьбе, по умолчанию шрифт не трогать.
- Шрифт можно менять у части текста (выделить фрагмент → список шрифтов), у виджетов «Счётчик» и форм — в их настройках.

Документация **не описывает** добавление Google/своих шрифтов, поля окна шрифта, особое имя цвета «Цвет всех ссылок на странице», удаление цветов (✖ = `active:false`) и ограничения. Эти пункты у нас подтверждены только интерфейсом редактора и скриншотом пользователя, а не документацией.

### Палитра, шрифт отдельного текста, «Трансфер» (проверено в редакторе и на сайте 12.11.2026)

- **Перекраска работает.** Тестовая HTML-секция: настройки `color` с `palette_color(0)`, `palette_color(8)`, `palette_color(8, [["l","dec",0.2]])` и фон секции `palette_color(8, [["l","inc",0.3]])`. «Страница → Цвета» → «Глобальный цвет» сменён на `rgb(200,30,30)`: в редакторе `{{c0}}` сразу стал `rgb(200, 30, 30)`, после публикации на сайте — тоже (7 мест на странице, всё, что привязано к цвету 0). Цвет возвращён.
- **Выключенные цвета палитры тоже работают.** У сайта активен только цвет 0, цвета 1–8 выключены (`active: false`) и в окне «Цвета» не видны, но `palette_color(8)` («Золото») дал `rgb(200,169,110)`, сдвиги `l dec/inc` работают — и в редакторе, и на сайте.
- В окне «Цвета» подсказка: **«Чтобы изменить цвет всех ссылок на странице, добавьте цвет с именем „Цвет всех ссылок на странице“»** — так задаётся цвет ссылок всей страницы.
- **Шрифт отдельного текста** — `text(..., font="Georgia")`: значение — `"font-text"`, `"font-header"` или **короткое имя шрифта из списка «Используемые шрифты»** (`globals.fonts.using`); редактор разворачивает его в полный стек (`Georgia, Palatino, serif`) — проверено на сайте. Шрифта нет в списке страницы — подставится как есть (браузер возьмёт запасной).
- **«Добавить из списка»** — 26 готовых шрифтов: Roboto, Open Sans, Montserrat, Inter, Oswald, Noto Sans, Raleway, Nunito, Ubuntu, Rubik, Roboto Slab, PT Sans, Fira Sans, Exo 2, Comfortaa, Lobster, Overpass, Cuprum, PT Mono, Bad Script, Prosto One, Andika, Playfair Display, Jura, Lora, Russo One. Окно «Добавить шрифт» (код + имя): при вставке в поле кода `<link href=… rel="stylesheet">` превращается в `@import url(…)`, при вставке `font-family: …;` в поле имени остаётся только имя (по коду).
- **«Трансфер» переносит палитру и шрифты** (по коду вставки): JSON должен содержать `redactor` (та же версия, `4.4`), `globals` и `sections`; вставка присваивает `globals` (палитра, шрифты, адаптивность, cookie…) и `commons` **целиком** и заменяет секции. Значит, страницу можно сгенерировать сразу со своей палитрой и шрифтами — но только на новой/тестовой странице. Вживую не вставлялось **[?]**.

## 17. Нативные виджеты: колонки, блоки, спойлеры, вкладки, слайдеры, меню, видео, сервисы

Проверено 11 ноября 2026 на тестовой странице: шаблоны `Sources.widgets` (232 шт.), экспорт виджетов из редактора, импорт собранной скриптом секции (`examples/native_widgets*.py`), публикация и проверка живой страницы (клики по вкладкам, слайдеру, спойлеру, кнопке-видео; автопереключение; цели ссылок). Помощники: `grid`, `block`, `spoiler`, `tabs`, `slider`, `menu`, `video`, `video_button`, `hamburger`, `socials`, `share`.

### Общее

- **Вставка из верхней панели виджетов** («Колонки», «Вкладки», «Меню»…): клик по пункту только раскрывает список шаблонов, сам виджет вставляется **перетаскиванием** (`left_click_drag` из шаблона в секцию) — проверено. Выбрать виджет: клик по его свободному месту; на синей панели значки: гаечный ключ (настройки), капля (стиль), ⧉ (меню), ✕.
- **Меню ⧉:** Дублировать, Копировать, Вставить, Экспорт, Импорт; «Библиотека компонентов»: «Экспорт по номеру», «Импорт по номеру», «Открыть библиотеку» (не исследована **[?]**). У секции значок ⧉ на нижней/верхней панели секции — «Дублировать» (подсказка!), меню Импорта открывается тем же значком, но с первого клика может не открыться: проверяй наличие пункта «Импорт» и кликай повторно, не плодя дублей.
- **Панель «Добавить секцию»:** клик по «Пустая секция» открывает всплывающее окно с вариантами; секция добавляется кликом по варианту в нём (не по пункту панели). Клики по пунктам верхнего ряда перекрывает это окно.
- **Экспорт — компактная форма:** `datamix` `"4.4"`, `style.vals` только с изменёнными ключами, значения по умолчанию (`meta_js`, `encapsulation`, `videoService:"youtube"`…) выбрасываются. Шаблоны в `Sources` «толстые» (полный набор ~90 ключей `style.vals`). Импорт принимает минимальную форму; собранная скриптом секция **вернулась из редактора без изменения значений** (потеряны только ключи по умолчанию).
- **Формат живого редактора ≠ `Sources`:** у меню пункты лежат в `cells.cont.sources` (как `WidgetButton`), а не в `cells.ibs` (`WidgetMenuButton`) из `Sources`. Для таких виджетов берись за экспорт из редактора, а не за `Sources`.
- Встроенные виджеты — те же HTML-шаблоны, что у компонента (`settings.vals.html/css/variables/tabs/embeds`), поведение дают атрибуты `cr-*`: `cr-spoiler-toggle/-container` (классы `is-collapsed`/`is-expanded`); `cr-slider-container/-pagination/-page/-previous/-next/-index/-total`, `cr-slider-page_label/_icon/_image/_number`; `cr-hamburger-root/-toggle/-menu`; `cr-video-button`; `cr-modal-root`; `cr-countdown-root`; `cr-stories-*`; `<cr-embed name>`. В своих компонентах работают ли они — **[?]**.
- **Встраивания:** `text` — AST текста с `tplname:"text"`; `cont` — `{"datamix":{"cont":"4.4"},"sources":[…],"tplname":"cont"}` (без `tplname` lint ругается).
- **Опции видимости и стиль** (`style.vals`): `padTop/Bottom/Left/Right_x_all|md|sm|xs`, `bgType/bgColor/bgColor_Alpha`, `border*`, `shadow*`, `showOnXs…Lg`, `wow*`, `hover*`, `id`, `classes`. Рамка блока на сайте отрисовывается через `outline`, не `border`.

### Колонки — `WidgetGrid` · `grid(contents, widths | px, valign, paddings, wrap, wrap_sm, wrap_md, delimiter…)`

- Всегда 6 ячеек, `data.grid[i] = {show, width (%), pxwidth}`, `data.conts[i] = {datamix, sources}`; `settings.vals`: `colsCount`, `valign` (`top|middle|bottom`, на сайте класс `valign-top`), `paddings` (отступ между колонками, px), `wrap` (переносить на планшете/телефоне; на сайте класс `xs-wrap`), `delimiterEnable/Width/Style/Color/Opacity` (проверено: разделитель-линия появляется). Ширины 40/60 в редакторе точные.

**Подробно (13.11.2026).** Источник — код виджета в `redactor.js` (`className:"WidgetGrid"`), CSS редактора и сайта. Проверено тестовой секцией из 8 сеток: импорт, панель, замеры в редакторе на 4 устройствах, затем черновик сайта (предпросмотр) в iframe шириной 1280 / 1000 / 800 / 375. Тестовую страницу не публиковали: в черновике и на сайте один и тот же CSS, результаты совпали.

**Панель** (гаечный ключ). Вкладки: «Колонки», «Разделители» и вкладки устройств телефон / планшет / ноутбук. Вкладка устройства показана, только если оно включено в `globals.screens`.

| Поле панели | Ключ | Значения |
|---|---|---|
| Количество колонок | `colsCount` | кнопки **2–6**. Значение 1 при импорте работает (одна колонка на 100 %), но в панели его нет |
| Ширина колонок: В процентах / В пикселях | `measure` | `"%"` / `"px"` |
| Растягивать колонку (только в px) | `pxwide` | **индекс с нуля** (кнопка «2» = `1`). Эта колонка получает `width:100%` и забирает остаток, остальные — `grid[i].pxwidth` px |
| Вертикальное выравнивание | `valign` | `top` / `middle` / `bottom`. По умолчанию в коде `top`, у шаблонов каталога `middle` |
| Горизонтальные отступы | `paddings` | ползунок 0–40, шаг 10 → класс `paddings-<N>px` |
| Телефон / планшет / ноутбук → «Переносить колонки» | `wrap` / `smwrap` / **`mdwrap`** | классы `xs-wrap` / `sm-wrap` / `md-wrap` |
| Разделители | `delimiterEnable`, `delimiterWidth` (0–5 px), `delimiterStyle` (`solid`/`dotted`/`dashed`/`double`), `delimiterColor` (по умолчанию цвет сайта, `source:"global"`), `delimiterOpacity` (0–1, в панели %) | линия рисуется у колонок со 2-й, если ширина > 0 и прозрачность > 1 % |

**Как вёрстается.** `.grid` → `.gridwrap` (`display:table; table-layout:fixed; width:100%`) → `.col` (`display:table-cell`, ширина `width:%` или px) → `.cont`. Отступ — `padding:0 N/2` у колонки и `margin:0 -N/2` у `.grid`, поэтому крайние колонки стоят по краю контента.

**Нюансы, проверенные замерами:**
- **Сумма ширин в % должна быть 100.** При 30/30 колонки получили по 30 %, а остаток поровну разошёлся по бокам (ряд центрирован, слева и справа пусто). Причина — псевдоэлементы `::before`/`::after` с `display:table` у `.gridwrap`: в табличной раскладке они становятся пустыми ячейками. Помощник `grid()` при сумме ≠ 100 падает с ошибкой.
- **Смена числа колонок в панели нормализует ширины**: видимые колонки пересчитываются пропорционально до 100 %, а новая колонка берёт свою прежнюю ширину из `grid[i].width`. Пример: 30/30 и скрытая 25 → 35,29/35,29/29,41. Обратно на 2 → 50/50.
- **Отступ — только 0/10/20/30/40.** Для `paddings: 15` редактор выдал класс `paddings-15px`, но CSS для него нет. На сайте сработало базовое правило: `padding:10px`, то есть как 20.
- **Отступ только горизонтальный.** После переноса у колонок `padding:0`, у `.grid` `margin:0`, и колонки идут **вплотную** друг под другом (шаг 32 px = высота текста). Вертикальный зазор задают отступами виджетов внутри колонок.
- **Перенос не наследуется.** Каждый флажок работает только на своём устройстве (`.area.screen-md .grid.md-wrap` и т. д.). На ноутбуке и планшете проверено: `mdwrap` + `smwrap` переносят, сетка только с `wrap` в ряд остаётся. На десктопе (lg) переноса нет вообще. После переноса у каждой колонки `width:100% !important`, это действует и в px-режиме: 200 | тянется | 150 на 375 px стало тремя колонками по 316 px.
- **Без переноса на телефоне** колонки сжимаются: 3 колонки на 375 px — по 112 px, ширина `.grid` 336 = 316 + 2 × 10 (отрицательные поля).
- **px-режим держит ширины на всех устройствах.** 200 | ⇔ | 150: на 1280 растянутая колонка 800 px, на 1000 — 600, на 800 — 380. Если сумма фиксированных колонок больше контента, растянутой ничего не остаётся. Переключение «В процентах» → «В пикселях» в панели (по коду) записывает текущие экранные ширины колонок в `pxwidth`, а растягиваемой делает самую широкую.
- **Разделитель** на сайте — `div.grid-delimiter` (`position:absolute`, `border-right`, `left:-width/4`). После переноса скрыт (`display:none`). Цвет по умолчанию — цвет сайта (`rgb(66,166,255)` на тестовой странице).
- **Скрытые колонки.** В модели редактора `conts[i]` со `show:false` хранит содержимое: если вернуть число колонок, оно появится снова (проверено). Но **экспорт и сохранение вычищают** его (`cleanData`: при `colsCount` N у `conts[N..5]` `sources = []`), на сайте скрытых колонок нет. В шаблонах `Sources.widgets` скрытые колонки содержат заготовки `WidgetText`, это нормально.
- **Ширина ряда:** на десктопе контент 1170 → `.grid` 1150 (при отступе 20; при 0 — 1130); на 1000 → 950; на 800 → 730; на 375 → 316 при переносе. Так совпадает с шириной обычного контейнера из гл. 42.
- В колонку можно положить любой виджет: `conts[i].sources` — обычный массив. Колонки внутри колонок в этом тесте не проверялись **[?]**.
- **Стиль отдельной колонки не задаётся.** Фон, рамка, отступы есть только у всего виджета (капля: `nodebg`, `widgetborders`, `widgetpaddings`…). Карточка в колонке = `block()` внутри неё.

**Шаблоны каталога** (`Sources.widgets`, 13 шт. `WidgetGrid`): `grid-1-1` … `grid-1-1-1-1-1-1` (2–6 равных), `grid-1-2` (33/67), `grid-2-1`, `grid-1-3` (25/75), `grid-3-1`, `grid-1-2-1` (25/50/25), `grid-1-4-1` (20/60/20), `grid-2-1-1` (50/25/25). У всех: проценты, `valign: middle`, отступ 20, перенос только на телефоне, без разделителя. Название = пропорции колонок. Ещё один — `decoration5` («Декорации»): px-режим 105 | ⇔ (иконка `WidgetMetaHtml` слева и текст справа). Помощник `grid()` собирает то же самое через `widths=` и `px=`, отдельные шаблоны не нужны.

### Блоки — `WidgetElement` · `block(contents, look=1…6)`

Карточка-контейнер: `data.cont.sources`, оформление в `style.vals`. 1 — прозрачный; 2/3 — фон с альфой 0.1/1; 4 — белый, скругление 5, тень; 5 — белый, рамка 2px, тень; 6 — белый, рамка 6px цвета сайта. Проверено на сайте (тень, рамка). `settings.vals` блока (`name/price/image`) нужны только как шаблон записи таблицы (глава 15).

### Спойлеры — `WidgetSpoiler` · `spoiler(title, content, expanded, variant=1|2|3)`

Встраивания `header` (text) и `container` (cont); `data.expanded`. Проверено на сайте: `expanded=True` — раскрыт сразу; клик по заголовку меняет `is-collapsed` ↔ `is-expanded` и высоту контейнера 0 → >0. Три вида: шеврон справа / круглая кнопка на рамке (`position` слева-справа) / линия под заголовком и стрелка слева.

### Вкладки и слайдеры — `WidgetTabs`, `WidgetSlider` · `tabs(items, variant, **opts)`, `slider(items, variant, **opts)`

- `data.slides[i] = {cont, label, icon, image}`, `data.template` — прототип нового; `data.current`. **Названия дублируются в `settings.vals.slides = [{value,name,lock}]`** — помощник пишет оба.
- Опции `settings.vals` ↔ панель (проверено по панели «Вкладки»): `animated` — «Плавное перелистывание влево и вправо», `loop` — «Зациклить вкладки», `touch` — «Пролистывать вкладки жестами», `fixheight` — «Одинаковая высота всех вкладок», `auto` — «Автоматическое переключение вкладок», `pause` (мс) — «Время показа вкладки (в секундах)» (2000 → «2»). Вкладки по умолчанию всё выключено, слайдеры — включено, `pause 5000`.
- **Проверено на сайте:** клик по второй вкладке меняет содержимое и класс `is-active`; стрелка слайдера двигает слайд; `auto=True, pause=2000, loop=True` у вкладок — переключение каждые ~2.6 с, **JS ленивый и стартует, когда виджет попал в видимую область** (проверять после `scrollIntoView`). Программный `.click()` по `.tabs-page` не переключает — нужен настоящий клик мыши.
- Панель: «Вкладки»/«Слайды» (список с перетаскиванием, дублированием, удалением, «Добавить», чекбоксы), «Внешний вид» (выпадающий «Выбрать дизайн» — подмена HTML/CSS/переменных на один из шаблонов, ползунки = `variables`, кнопка «Исходный код»).
- 11 видов вкладок (`tabs1…11`: 1 заливка, 2 подчёркивание, 3 «таблетки» — проверено на сайте, 4 контур, 5 линия сверху, 6–8 с иконками — 6 проверено, 9 минимум, 10–11 с картинками — 11 проверено, в слайдах-картинках нужен `image`) и 8 слайдеров (`slider1…8`: 1 стрелки+точки, 3 цветные кружки — проверено, 8 миниатюры-картинки — проверено; 6 — счётчик `cr-slider-index/total`; 5 — номера). Вид = HTML/CSS/переменные из `assets/widgets_variants.json`, прототип слайда у всех одинаков.
- `WidgetSliderGallery` (`imgslider1-1/-2`) — слайды-картинки с миниатюрами; шаблон `assets/widgets/gallery.json`, помощника нет.

### Меню — `WidgetMenu` · `menu(items, new_window=False)`, `hamburger(items, mobile)`

- Пункты — `cells.cont.sources[i]` (`WidgetButton`, 18 ключей `settings.vals`: `contentText`, `link` (AST), `action`…). Общий вид пунктов (цвет, hover, отступы `paddings`, выравнивание `align`) — в `settings.vals` самого меню.
- `action` пункта: `link` — в том же окне (проверено: `target=_self`), `linknew` — в новом окне (по умолчанию в шаблонах, `target=_blank`; для якорей `#…` нужен `link`). Остальные значения шаблонов (`none`, `modal`, `order`, `send`, `_blank`) — **[?]**.
- `WidgetHamburger`: встраивания `container` (меню для широких экранов — проверено: на десктопе показано, значок-гамбургер скрыт) и `xscontainer` (телефон), `expanded`. Мобильный вид на сайте не проверялся **[?]**.
- Меню 2–8 (другие цвета/стили) в помощник не вынесены — берутся из панели.

### Видео — `WidgetVideo`, `WidgetVideoButton` · `video(url)`, `video_button(url, size, align, color_hex)`

- `WidgetVideo.settings.vals`: `videoService` (`youtube|vimeo`), `videoYoutubeSrc`/`videoVimeoSrc` (AST), `videoYoutubeRel`, `videoYoutubeLogo`, `videoAutoplay`, `videoLoop`, `align`, `width` (строка px). На сайте — плейсхолдер `video-placeholder width-480 align-center` с iframe YouTube.
- `WidgetVideoButton`: кнопка-превью (`cr-video-button`) + `data.modal` с `WidgetVideo` в `modal.embeds.container.sources[0]`. Проверено: клик открывает окно (`cr-modal-root`) с iframe YouTube. Настройки (`variables`): `color`, `btnsize`, `align`. Видов 8 (`videobtn1…8`) — помощник только для первого.

### Сервисы — `WidgetSocials`, `WidgetSocial` · `socials(links, variant, size)`, `share(networks, variant, size)`

- Панель «Сервисы» — это **соцсети**: «Ссылки на социальные сети» (`WidgetSocials`, 4 вида) и «Кнопки «поделиться»» (`WidgetSocial`, 4 вида). Таймеры (`WidgetCountdown`), карты, сторис, хлебные крошки, Notion — другие панели («Счётчики», «Карты» …).
- `settings.vals.variables`: у ссылок `[{"link","type"}]`, у «поделиться» `[{"type"}]`; сети `tw` (X), `vk`, `fb`; `action` (`_blank`), `bg` (`color|transparent|white`), `size`, `inner_paddings`, `border*`. Виды: 1 квадраты, 2 круги, 3 без фона, 4 контур. Проверено на сайте: ссылки ведут на нужные хосты, открываются в новой вкладке. Другие названия сетей — **[?]**.

### Не проверено

Мобильный режим гамбургера; («Меню 2–8», `videobtn2…8`, `WidgetSliderGallery` — проверены в гл. 36, значения `action` — гл. 41, «Экспорт по номеру» исключён); `cr-*` в своих компонентах; Таймеры/Карты/Сторис/Хлебные крошки (отдельные панели, в этой задаче не брались).

## 18. Нативные «Текст», «Картинки», «Кнопки» в обычных секциях — и чем они отличаются от зеро-блока

Проверено 11 ноября 2026: виджеты вставлены в тестовую страницу перетаскиванием из верхней панели, экспортированы из редактора, сверены с шаблонами скилла (`assets/widgets/text|image|button.json`, экспорты пользователя) и с зеро-образцами `samples/zero/`; настройки пройдены по панелям; страница опубликована, значения проверены на сайте.

### Что есть в панелях

- **Текст:** «Простой текст», «Полупрозрачный текст», заголовки H1–H4 (H3 капсом), «Оформление» (цитата с полоской и др.), «Список», «Код с подсветкой синтаксиса», «Markdown», «Верстка из Notion». Все простые — `WidgetText` с разным `tag`/размером.
- **Картинки:** три картинки (широкая «Простая», «Простая» вертикальная, «Круглая») — один `WidgetImage`, различаются `type`; блок «Эффект»: «Иконка», «Иконка с текстом», «Сравнение до/после», «Галерея».
- **Кнопки:** «Кнопка с окном» (9 видов: заливка, контур, скруглённые), «Кнопка-ссылка» (3), «Кнопка-картинка» (1) — все `WidgetButton`.

### Совпадение с шаблонами пользователя

- **Кнопка:** экспорт нативной кнопки из панели **побайтно совпал** с `button.json` (91515 байт; сравнение без `uid` — `True`). Кнопка в контейнере зеро-блока (`samples/zero/zero-section-button.html`) — тот же `WidgetButton`, идентичный нативному. Отличий нет.
- **Картинка:** экспорт нативной картинки совпал с `image.json` (отличий нет).
- **Текст:** `data.text` нативного H2 отличается от `text.json` только тюнингом: интервал 1.2 вместо 1.1 и без `xs.align:"center"`. Объект `text` слоя зеро-текста **тот же**, что `data.text` у `WidgetText` (проверено сравнением `p`: различий нет).

### Различия с зеро-блоком

| | Зеро-блок | Обычная секция |
| --- | --- | --- |
| Текст | слой `type:"text"` с `text` + геометрия `lg/md/sm/xs` (x, y, width, height…) | `WidgetText`, ширина/положение — потоком секции; тот же объект `text` |
| Картинка | `LayerImage` (`data.image.vals`): `src`, `action`, `group`, `href` (строка), `newtab`, `nofollow`, `alt`/`title` (строки), `decor`, `decorRadius`, `scale`, тень | `WidgetImage` (`data.settings.vals`): `type`, `align_x_*`, `size_x_*` (%), `height_x_*`, `normalradius`/`roundradius`, `link`/`alt`/`title` (AST), `download`, `effect*`; рамки и отступы — в `style` |
| Кнопка | своего слоя нет: контейнер → обычный `WidgetButton` | `WidgetButton` напрямую |
| Размеры | пиксели по брейкпоинтам | % от колонки, адаптив `_x_md/_sm/_xs` |
| Цвет текста по умолчанию | контраст к фону *секции* (не плашки) | контраст к фону секции/родителя |

Главное практическое отличие — **картинка**: разные модели (`LayerImage` против `WidgetImage`), ключи не переносятся между ними.

### Панели настроек ↔ JSON (проверено экспортом)

**Текст** — панель сверху при выделении: «Тег» → `tag`; «Выравнивание» → `lg.align`; «Шрифт» (`Для заголовков` / `Для текста`) → `lg.font` (`font-header`/`font-text`); «Толщина» (100–900) → **`lg.weight`**; «Размер» → `lg.size`; «Цвет» + непрозрачность → `lg.color` (`opacity`); «Интервалы» (межстрочный ↕, межбуквенный ↔) → `lg.intervals.leading/tracking`; «Колонки» («Количество колонок») → **`lg.columns {count, gap:20}`**; «</>» — код. Брейкпоинты `md/sm/xs` переопределяют через `override`. Проверено: толщина 700 и 2 колонки дали ровно `lg.weight:700`, `lg.columns:{count:2,gap:20}`; на сайте `font-weight:700`, `column-count:2`, `column-gap:20px`, шрифт заголовков.

**Картинка** — вкладки панели: «Картинка» (источник «Загруженное», имя файла, качество → `src`); «Вид» (**`type`**: Обычная `normal` / Вписанная / Круглая `round` / С эффектом; выравнивание → `align_x_all`; «Размер %» → `size_x_all`; «Высота» → `height_x_all`; радиус скругления → `normalradius`/`roundradius`; у «С эффектом»: тип эффекта `effectType` (Vega), цвет подложки `effectColor`, непрозрачность `effectAlpha`, радиус `effectRoundradius`, «Использовать анимацию уменьшения» `effectScale`); «Действие» (**`action`**: `none` «Нет» / `open` «Увеличить картинку» / «Открыть ссылку» — ссылка `link` AST, «В новой вкладке» `newtab`, `rel="nofollow"` `nofollow`; у увеличения — «Показывать кнопку «Скачать»» `download` и «Группа картинок» `group`); «SEO» (`title`, `alt`). Проверено на сайте: круглая картинка = `a.round.fancybox` с `border-radius:50%` (увеличение через fancybox). Значение `type` для «Вписанная» и `action` для «Открыть ссылку» не снимались **[?]**.

**Кнопка** — вкладки «Содержимое» (тип: Текст / Иконка / Текст + Иконка / Картинка — `contentType`; «Текст или HTML-код» → `contentText`), «Вид» («Стандартные настройки» / «С редактируемым кодом» — `viewType`; блоки «Цвета», «Текст», «Отступы», «Обводка», «Углы», «Эффекты», «Тень», «Подробные настройки»), «Положение» (положение кнопки: слева/по центру/справа/на всю ширину → `align_x_*`; положение текста → `alignText_x_*`), «Действие», «Цели» (Яндекс.Метрика `ym_goal`, Google Analytics категория `ga_category` и действие `ga_action`).

**Действие кнопки — все значения (снято экспортом, ключ `settings.vals.action`):**

| Пункт списка | `action` |
| --- | --- |
| Открыть окно | `modal` |
| Открыть боковое меню | `sidemenu` |
| Показать всплывающую панель | `popover` |
| Закрыть окно, меню или панель | `close` |
| Прокрутить к форме | `formscroll` |
| Отправить форму или перейти к следующему шагу | `send` |
| Открыть страницу | `link` (в том же окне) |
| Открыть страницу в новой вкладке | `linknew` — **значение по умолчанию, в экспорте ключа нет**; `link` — поле ссылки |
| Добавить товар в корзину | `addtocart` |
| Выполнить Javascript | `js` (код в `settings.vals.js`) |
| Перейти к следующему слайду, вкладке или шагу | `slidenext` |
| Вернуться к предыдущему слайду, вкладке или шагу | `slideprev` |
| Выйти из аккаунта | `logout` |
| Ничего не делать | `none` |

Это же словарь для пунктов меню (`menu()` использует `link`/`linknew`). У шаблона кнопки в `js` лежит демо-`alert` — `button()` его очищает.

### Помощники

`text(..., weight=600, columns=2)`; `image(src, size, width=…, shape="round", zoom=True, align="center")` — проверены импортом и обратным экспортом: ключи `lg.weight`, `lg.columns`, `type:"round"`, `action:"open"` вернулись из редактора без изменений. `button()` — как в главе 6; действие кнопки по-прежнему выбирает пользователь (правило скилла), список значений выше — для справки и для `menu()`.

## 19. Панель форматирования выделенного текста

Проверено 11 ноября 2026 в редакторе (двойной клик по слову в нативном `WidgetText` → всплывающая панель под выделением), результат прочитан из DOM редактора и из экспорта виджета; сборка помощниками импортирована и отрисована.

Редактор текста — **Froala Editor 2.3.5** (jQuery-плагин, классы `fr-*`). Это отдельно от панели над страницей (тег, выравнивание, шрифт, толщина… — глава 18): та задаёт стиль **всего** виджета (`lg.*`), а всплывающая панель форматирует **фрагмент** внутри текста и кладёт в AST обычный HTML.

### Формат: AST текста = HTML-строки + узлы `Variable`

`data.text.html.children` — список узлов двух типов:

- `{"type":"Code","code":"…"}` — **строка с inline-HTML** (теги ниже);
- `{"type":"Variable","variable":{"target":"string","source":"variable-site","id":"system-year"}}` — переменная ({x}).

Текст между узлами склеивается в одну строку на странице. Поэтому в `text("…")` и `ast("…")` можно передавать строку с тегами или список частей: `text(['© ', site_var('system-year')], 'p')` (помощники `ast()`, `site_var()`, `gcolor()`).

### Панель: кнопки (подсказки Froala) и что кладут в разметку

Первая строка: **B, I, U, S, ссылка, смайлы, неразрывный пробел, {x}, ластик, «…»**; «…» («Больше кнопок») раскрывает вторую строку: **X₁, X¹, цвет, размер, шрифт, картинка**. Позиция панели следует за выделением (у левого края её прижимает).

| Кнопка (подсказка) | Результат в HTML/AST | Примечание |
| --- | --- | --- |
| Жирный (B) | `<strong>…</strong>` | |
| Курсив (⌘I) | `<em>…</em>` | горячие клавиши работают: ⌘I, ⌘B, ⌘U |
| Подчёркнутый (U) | `<u>…</u>` | |
| Зачёркнутый (S) | `<s>…</s>` | повторное нажатие снимает |
| Индекс / Верхний индекс | `<sub>…</sub>` / `<sup>…</sup>` | |
| Вставить ссылку | `<a href="/" target="_blank">…</a>` | окно: «URL», «Текст», «Открывать в новой вкладке» (`target="_blank"`), «Вставить»; значок лупы открывает список страниц сайта («Главная страница», «Страница 404», «Политика конфиденциальности»…), выбор подставляет **относительный путь** (`/`). У готовой ссылки при клике — мини-панель: открыть / изменить / убрать ссылку |
| Emojis | **заменяет выделенный текст** символом Unicode (`😀`) | категории смайлов в окне; картинок нет — обычный символ |
| Неразрывный пробел | **заменяет выделение** на `<span>&nbsp;</span>` | |
| Переменная {x} | узел `Variable`, **заменяет выделение** | окно: «Источник данных» (Карточка товара, Переменные сайта, Адресная строка, Формула, Данные пользователя), «Переменная» (у «Переменных сайта»: Текущий год `system-year`, Текущий месяц (01-12), Текущий день месяца (01-31), Адрес сайта, Метка времени (строка/число)), «Модификатор» (Не используется, URL, Компонент URL, Нижний регистр, Верхний регистр, HMAC SHA-256) |
| Удалить форматирование | снимает теги форматирования с выделения (проверено: `<strong>` убран) | |
| Цвет | вкладки **«Текст»** → `<span style="color: rgb(r, g, b);">`; **«Фон»** → `<span style="background-color: rgb(…);">` | сетка цветов, ластик (сброс) и «Глобальные цвета страницы» — оттенки цвета палитры |
| Цвет из «Глобальных цветов страницы» | `<span style="color: globalcolor(0, 0);">` | `globalcolor(id цвета палитры, сдвиг светлоты)`: центр полосы — `0`, самый тёмный — `-0.95`, к светлому — до `+0.95`. Привязан к палитре сайта (глава 16): смена цвета в «Страница → Цвета» перекрашивает текст. В DOM редактора для показа подставляется `rgb(…)`, в AST остаётся `globalcolor(…)` |
| Размер шрифта | `<span style="font-size: 70%;">` | список в процентах от размера виджета (50%, 60%, 70%, 80%, 90%, 100%…) |
| Шрифт | `<span style="font-family: Georgia, Palatino, serif;">` | список — шрифты страницы (глава 16), в `font-family` подставляется их `names` |
| Вставить картинку | `<img class="fr-dib fr-draggable" src="…" style="width: 300px;">` **внутри текста** | окно: загрузка файла (перетащить / нажать), «по URL», выбор из файлов (папка). Проверено «по URL» |

### Помощники и проверка

`text(...)` и `ast(...)` принимают строку с inline-HTML или список частей; `site_var("system-year")` и `gcolor("текст", 0, -0.5)` (цвет палитры со сдвигом светлоты). Пример — `examples/rich_text.py`. **Проверено:** секция с `strong/em/u/s/sub/sup`, ссылкой, двумя оттенками цвета сайта, маркером `background-color`, `font-size: 70%` и `Variable system-year` импортирована в редактор и отрисована без ошибок (год подставился как 2026; оттенки `globalcolor(0,0)` и `(0,-0.5)` получили синий и тёмно-синий цвет палитры).

### Не проверено

Загрузка файла и выбор из «файлов» в окне картинки; источники «Карточка товара», «Данные пользователя» и действие «Модификаторов» («Адресная строка» и «Формула» — проверены в гл. 20, 25, 44); вставка переменных в нативные тексты вне таблиц на сайте после публикации; светлые оттенки `globalcolor` (положительный сдвиг); ограничения панели в других виджетах (заголовки, кнопка, ячейки таблиц).

## 20. Формулы в тексте: источник данных «Формула»

Проверено 11 ноября 2026 в редакторе и на опубликованной странице; подключённая тестовая таблица «Товары» (4 строки на сайте, 2 демо-строки в превью редактора). Синтаксис формул описан в документации Cremax: https://docs.cremax.ru/formuly (типы, операторы, функции, комментарии, переменные `a = 1; b = 2; a * b`). Эта глава — что проверено в Креатиуме и чем он отличается от документации.

### Где и как формула попадает в JSON

В всплывающей панели текста кнопка **{x}** → «Источник данных» → **«Формула»** → поле формулы (редактор кода с подсветкой, значок fx) + «Модификатор». Список источников: «Карточка товара», «Переменные сайта», «Адресная строка», **«Формула»**, «Данные пользователя», «Таблицы → <имя таблицы>». В AST текста — узел `Variable`:

```json
{"type": "Variable", "variable": {"target": "string", "source": "formula", "id": "x", "formula": "upper(table.current.name_item) & \" ₽\""}}
```

- `id` у формулы не используется (редактор оставляет прежний — `system-year` и т. п.; с `"x"` работает). Помощник `formula_var("…")`; в тексте — `text(["Цена: ", formula_var("table.current.price_item * 2"), " ₽"])`.
- Остальные источники: `variable-table` (`source_id` = ID таблицы, `id` = ключ колонки), `variable-site` (`system-year`…), `get-parameter` (`id` = имя параметра адресной строки, `fallback`).
- **Редактор считает формулу сразу** и подставляет результат в текст; ошибка показывается красным «?». На сайте текст с ошибочной формулой выводит «Ошибка сборки страницы» (затрагивает только этот текстовый виджет). Результаты в редакторе и на сайте совпали во всех проверенных формулах.
- В полях запроса таблицы (`cells.query.where.filters[i]`, `order[i]`) тоже есть ключ `"formula": ""` — **[?]** не проверялся.

### Данные таблицы в формулах

Таблица доступна как переменная **`table`** (имя из `cells.variable`):

| Выражение | Что даёт |
| --- | --- |
| `table.current.<ключ>` | поле текущей записи (`table.current.name_item`, `table.current.price_item`); типы сохраняются: цена — `number`, название — `string`; у записи 8 колонок |
| `table.rows` | массив всех записей выборки; `table.rows[0].name_item`, `table.rows[-1].price_item` |
| `table.index` | номер текущей записи с 0 |
| `table.count` | число записей в выборке (на сайте 4, в превью редактора 2) |

Голое `name_item`, `table.name_item`, `row.…`, `item.…`, `current.…` — **не работают** (`?`). `table.length/total/first/items/list/all`, `table.current.id/_id`, `user`, `site`, `get` — не определены.

Агрегаты по всей выборке работают: `sum(map(table.rows, item.price_item))` → 300 (на сайте 21500), `max(map(table.rows, item.price_item))`, `join(map(table.rows, item.name_item), ", ")`, `join(map(filter(table.rows, item.price_item > 150), item.name_item), ", ")`, `join(map(sort(table.rows, item.price_item), item.name_item), ", ")`. Соседняя запись: `table.rows[table.index + 1].name_item ?? "—"`; «1 из 4»: `toString(table.index + 1) & " из " & toString(table.count)`.

### Что подтверждено (результат формулы)

**Типы и литералы:** числа, строки в `"…"` и `'…'`, `true/false`, `null`, массивы `[1,2]`, объекты `{a: 1, "b c": 2}` (доступ `.a`, `["b c"]`), даты `#2022-04-22#` (`toString` → `2022-04-22T00:00:00.000Z`, время в UTC; смещение `#2022-04-22 14:30 +05#` → `09:30Z`). `type()` → `number/string/boolean/array/object/null/date`. Комментарии `/* */` и `//`, переменные `a = 4; b = 3; a * b` → 12, `let({a: 2, b: 3}, a * b)` → 6.

**Операторы:** `+ - * / %`, `== != > >= < <=`, `and or`, **`&` — склейка** (`"a" & 1 & 2` → `a12`; `"a" + "b"` — ошибка), `??` (значение по умолчанию: `table.current.nonexistent ?? "нет"` → «нет»), `in` (`2 in [1,2,3]`), `not()`, `5 ?` → 5. Приоритет `and/or` обычный (`1<2 and 3<4 or false` → true). Строки сравниваются (`"a" < "b"`).

**Математика:** `sum, multiply, min, max, abs, round, trunc, ceil, pow, sqrt, log(x, base), exp, random, sin, cos`: `round(2.567, 1)` → 2.6; `trunc(2.567, 1)` → 2.5; `round(1234.5678, -2)` → 1200; `round(2.5)` → 2 и `round(-2.5)` → -2 (округление к чётному **[?]**); `log(100, 10)` → 2; `1 / 3` → `0.3333333333333333`.

**Текст:** `length("Привет")` → 6 (**только строка**: `length(12345)` — ошибка, нужен `toString`), `locate("Hello, world", "world")` → 7 (**с нуля**, не найдено → `-1`, третий аргумент — позиция начала), `substr("Hello", 1, 3)` → `ell` (**старт с нуля**, `substr(s, 2)` — до конца, **отрицательный старт — ошибка**), `join`, `split`, `trim`, `replace` (первое вхождение), `replaceAll`, `lower`, `upper` (кириллица работает). Точечная форма `"Hello".upper()`, `table.current.name_item.upper()`.

**Массивы:** `count`, `range(1,5)` → 1,2,3,4 (**конец включительно**), `range(0,10,3)`, `merge`, `reverse`, `slice(a, 1, 2)`, `unique`, `sort`, `indexOf([10,20,30], 20)` → 1 (**ищет значение, с нуля**), `a[1]`, `a[-1]`. Выражения в `map`, `filter`, `sort`: **текущий элемент — `item`** (`map([1,2,3], item * 2)` → 2,4,6; `filter([1,2,3,4], item > 2)`; `sort([3,1,2], -item)`; `map(rows, item.n)`). В `reduce` — `item` (элемент) и **`value`** (накопленное): `reduce([1,2,3], item + value, 0)` → 6. `_`, `x`, `$`, `it`, `acc`, `accumulator`, `total`, `result`, `prev` и индекс (`index`, `i`) **не определены**.

**Объекты:** `arrayToObject([["x",1],["y",2]]).y` → 2 (вход — пары `[ключ, значение]`; `[{key,value}]` — ошибка), `objectToArray({x:1})` → массив объектов **`{k, v}`** (`item.k`, `item.v`; `.key/.value/[0]` — ошибка); `count(objectToArray(table.current))` → 8.

**Даты:** `now()`, `type(now())` → `date`, `toDate("2022-04-22")`, `dateAdd(d, "day", 3)`, `dateSubtract(d, "month", 1)`; единицы (проверены): **`second`, `minute`, `hour`, `day`, `week`, `month`, `year`** (единственное число; `"days"` и `"ms"` — ошибка). Сравнение дат `>` работает; `date - date` — ошибка, но `toNumber(date)` — миллисекунды (`toNumber(#2022-04-23#) - toNumber(#2022-04-22#)` → 86400000), `date + число` — сдвиг в мс (`+ 86400000` → +1 день). Год из даты: `substr(toString(now()), 0, 4)` → `2026`. Результат `toString(date)` — ISO в UTC.

**Логика и преобразования:** `if(c, a, b)` и вложенные `if`, `exists(null)` → `true`/`exists(null.x)` → `false` (**[?]** семантика `exists` неочевидна), `toNumber("12.5")`, `toBoolean("true")`, `toString(12)`, `toString(null)` → пустая строка. **`toString` объекта и массива — ошибка** (`toString(table.current)`, `toString([1,2])` → `?`): склеивай поля вручную или через `join(map(…))`.

### Грабли

- Одна ошибка в формуле = ошибка всего узла; формулы с `?` выводят «Ошибка сборки страницы». Проверяй формулу в редакторе (красное «?») до публикации.
- Типографские кавычки в формуле не принимаются; кавычки внутри строки JSON экранируй `\"`.
- Ограничение выборки (`cells.query.limit`) и фильтры влияют на `table.rows/count`: в превью редактора таблица показывает 2 демо-записи, на сайте — реальные.
- **Модификаторы {x} — проверено на сайте 12.11.2026** (переменная «Адресная строка» `q`, запрос `?q=Привет Мир/a?b&c`): без модификатора `Привет Мир/a?b&c`; `"modifier": "uri"` (URL) → `%D0%9F…%20%D0%9C%D0%B8%D1%80/a?b&c`; `"uricomponent"` (Компонент URL) → `…%2Fa%3Fb%26c` — для подстановки значения в ссылку; `"lowercase"` / `"uppercase"` → `привет мир…` / `ПРИВЕТ МИР…`; `"hmacsha256"` + `"secret": "<ключ>"` («Секретный ключ») → hex HMAC-SHA256(ключ, значение) — совпал с расчётом `hmac.new(b"testkey", b"abc", sha256)`. Всё считается **на сервере**; в редакторе вместо значения адреса — значение из «Данные → Адресная строка», вместо HMAC — заглушка `example4967…example`. Без параметра подставляется `fallback` («Значение по умолчанию»), модификатор применяется и к нему. Скрипт: `url_param("q", "нет", modifier="uricomponent")`.
- **Какие источники есть в окне {x}** (по коду): «Загруженное» (только картинки), «Карточка товара» (`inline-card` — только внутри блока-карточки с ролью товара), «Переменные сайта» (`variable-site`), «Адресная строка» (`get-parameter`), «Формула», «Шаблонная страница» (`variable-dynamic` — если к странице подключена таблица), «Данные пользователя» (`variable-member` — только если на сайте включены аккаунты пользователей), «Переменные формы» (`variable-form` — внутри формы), таблицы страницы (`variable-table`), «Сквозной блок» (`variable-common` — переменные сквозной секции, гл. 21) и «Синхронный блок» (`inline-mirror`). Живьём не проверены «Карточка товара», «Данные пользователя», «Переменные формы» **[?]**.


## 21. Сквозные секции

Источник: https://creatium.academy/help/through-sections (прочитано 11 ноября 2026) и проверка в редакторе на тестовой странице 11 ноября 2026 (секцию создавали и сразу отключали, без публикации).

**Что это.** Любая секция может стать «сквозной»: одна общая секция на нескольких страницах сайта. Правишь на одной странице, публикуешь — она обновляется на всех страницах, где подключена. Число сквозных секций не ограничено. В шаблонах страниц шапка и подвал уже сквозные. В редакторе сквозные секции подсвечены оранжевым, а их панель называется «Секция (сквозная: <название>)».

### Как сделать секцию сквозной

1. На синей панели секции нажми значок **скрепки** (третий слева: ✕, ⧉, скрепка, ↑, ↓).
2. Во всплывающем окне кнопка **«Сделать секцию сквозной»** (подсказка: «Если секция «сквозная», то ее можно будет добавить на любую другую страницу сайта. Если вы измените сквозную секцию на одной странице, она изменится на всех»).
3. Появится **системный диалог (prompt) с запросом названия** секции. Он блокирует вкладку: расширение браузера и CDP после этого не отвечают (проверено), диалог закрывает пользователь вручную. Автоматически этот шаг не пройти: заранее попроси пользователя ввести название и нажать OK. Название должно быть уникальным и по смыслу («Шапка», «Подвал», «О нас», «Где мы находимся»). Редактор не проверяет уникальность: можно создать вторую секцию с тем же названием.
4. Панель станет оранжевой. Страницу нужно **опубликовать**, чтобы сквозная секция была доступна на других страницах.

### Меню скрепки у сквозной секции

Две вкладки: «Секция» и «Переменные».
- **«Секция»:** кнопки **«Отключить режим сквозной секции»** (секция снова обычная; диалога подтверждения нет, проверено) и **«Переименовать сквозную секцию»**, поле **«Глобальный цвет сквозной секции»** (по умолчанию случайный, например `rgb(22, 102, 241)`; это глобальный цвет самой секции).
- **«Переменные»:** выпадающий список «Добавить переменную» — глобальные переменные сквозной секции (статья «Глобальные переменные в сквозных секциях»). Они нужны, чтобы цвета, шрифты и значения были общими на всех страницах.

### Как подключить на другие страницы

- Автоматически на другие страницы секция **не попадает**. На каждой нужной странице добавь её вручную и опубликуй страницу.
- Внизу редактора, в панели **«Добавить секцию»**, последний пункт **«Сквозные секции»** (значок со скрепкой). Он открывает окно: «Сквозные секции — это секции, которые можно разместить сразу на нескольких страницах. Если вы измените сквозную секцию на одной странице, она изменится на всех. Чтобы удалить секцию из этого списка, нужно удалить или отключить ее на всех страницах». Плитки списка: название, «Не используется на этой странице» / «Используется на этой странице» (синяя ссылка) и «Используется еще на N страницах». Клик по плитке добавляет секцию. То же через кнопку «+» на панели секции.
- Дальше правки на любой из страниц обновляют секцию везде после публикации.
- **Проверено 12.11.2026** (на тестовой странице «Зероблок», подключили «Подвал» со страницы «Корзина» и удалили): список содержит 6 секций (3 «Шапка» + 3 «Подвал» с других страниц), у каждой плитки «Не используется на этой странице» и «Используется еще на 1 странице». Клик по плитке добавляет секцию сразу, оранжевая панель «Секция (сквозная: Подвал)», кнопка «Настройки секции». Меню ⧉ у неё такое же, как у обычной секции (в том числе «Дублировать», «Экспорт», «Конвертировать в Зеро-блок»). Удаление ✖ со страницы — **без диалога**, общая секция при этом остаётся на других страницах.

### Как это хранится

- **В экспорте секции (⧉ → «Экспорт»)** сквозная секция остаётся обычной `SectionClear` и получает в корне **ссылку `"common": "<uid>"`**. Пример корня: `{"uid":"…","className":"SectionClear","data":{…},"redactor":"4.4","common":"umwc1igmv4t7wgm5kwm","variants":[],"multilandings":[],"virtualHeight":{…}}`. Внутри `data` добавляется `"common":{"handlers":"common","vals":{"commonColor":{"datamix":{"color":"4.4"},"data":[r,g,b]}}}` (глобальный цвет, значения 0–1, HSL) и `datamix.sectioncommon: "4.4"`.
- **Содержимое** сквозной секции живёт отдельно: массив **`App.page.commons`** (в консоли редактора). Элемент: `uid`, `name`, `redactor`, `redactor_patch`, `development` (сам `SectionClear` с содержимым), `is_header`, `is_footer` (1 у шапки и подвала шаблона), `on_pages` (список `{id, path, title}` страниц, где секция используется). Во время сессии `commons` показывает сквозные секции других страниц сайта; новая появляется после сохранения страницы.
- **Подключённый экземпляр (проверено 12.11.2026):** у секции, добавленной на вторую страницу, **новый собственный `uid`**, а `common` указывает на `uid` общей секции (`uid` ≠ `common`); экспорт полный — 153 КБ (весь контент секции, не ссылка). `App.page.commons[].on_pages` после добавления и «Сохранено» **не обновился** (там осталась только исходная страница): список страниц меняется после публикации.
- **Глобальный цвет сквозной секции** хранится в `data.common.vals.commonColor.data` как **HSL (0–1)**, а не RGB: `[0.606, 0.887, 0.516]` = `rgb(22, 102, 241)`, как показано в поле панели. (Выше в описании было «[r, g, b]» — это неточно.)
- **Вкладка «Переменные»:** выпадающий список «Добавить переменную» содержит три типа — **«Текст», «Цвет», «Картинка»** (проверено; переменную не добавляли, чтобы не менять общую секцию).
- **Следствие для импорта JSON:** корневое поле `common` — ссылка. Чтобы создать сквозную секцию, импортируй обычную секцию и включи сквозность через скрепку; готовый JSON со сквозностью без `commons` не собирай.

### Нюансы

- **Цвета и шрифты.** У сквозных секций свои глобальные настройки цвета и шрифтов, не связанные с палитрой текущей страницы, поэтому цвета после включения сквозности могут измениться. Общие значения делай через «Переменные» в меню скрепки. Палитра страницы (глава 16) на сквозные секции **не действует**: у них свои внутренние глобальные цвета, они задаются в настройках самой сквозной секции (по сообщению пользователя). Не ссылайся в сквозной секции на цвета палитры страницы, а задавай цвета в её собственных настройках.
- **Безопасное редактирование.** Правки кода элементов (особенно HTML/JS-секции и компонентов) могут схлопнуть секцию и сделать её нередактируемой; ломается она на всех страницах. Перед серьёзными изменениями возьми запасной код: **Shift + клик по капельке «Настройки секции»** на панели сквозной секции копирует код секции, его сохраняют в блокнот. Для JSON подойдёт также «Экспорт» из меню ⧉.
- **Шапка и подвал шаблона — не одна секция на сайт.** Каждая страница, созданная из шаблона, получает **свою** сквозную шапку и свой подвал (в списке «Сквозные секции» — по экземпляру «Шапка»/«Подвал» с каждой страницы, «Используется еще на 1 странице»; проверено 12.11.2026, то же видел агент Hermes). Правка шапки на одной странице другие страницы **не меняет**, кнопки «на весь сайт» нет. Нужна общая шапка — на остальных страницах удали их собственную и подключи одну и ту же через «Добавить секцию» → «Сквозные секции», затем опубликуй каждую страницу. Иначе правь шапку на каждой странице отдельно.
- **Импорт в сквозную секцию** заменяет содержимое сразу на всех страницах: не используй её для экспериментов. Сначала отладь обычную секцию, потом включай сквозность.
- Изменения видны на сайте только после публикации; новые подключения — после публикации каждой страницы.

### Как поступать агенту

- Шапка, подвал, баннеры, контакты и формы, повторяющиеся на нескольких страницах, — кандидаты в сквозные. Предложи сквозность, если секция явно повторяется; сам не включай без просьбы.
- Собирая многостраничный сайт: доведи секцию до финала на одной странице, попроси пользователя нажать скрепку и ввести название (диалог блокирует автоматизацию), опубликуй страницу, затем подключи секцию на остальные через «Добавить секцию» → «Сквозные секции».
- Тест в редакторе: создал сквозную секцию — отключи её кнопкой «Отключить режим сквозной секции» и удали секцию, иначе она останется в списке «Сквозные секции» и на других страницах.


## 22. Секция «Глобальные переменные»

Проверено 11 ноября 2026 в редакторе и **на опубликованной странице**: на сайте текст «Сумма цен всех товаров: {total}» выводит 21500 (как в редакторе), ошибок сборки нет; сама секция «Глобальные переменные» на сайте **не отображается**.

**Что это.** Служебная секция («Добавить секцию» → «Глобальные переменные», предпросмотр: две формулы `var1 = 4`, `var2 = 8`). Она не рисуется на сайте: хранит набор переменных, которые считаются один раз и доступны **формулам и текстам всей страницы по имени**. Секция нужна для запросов к таблицам и вычислений: «Запрос к базе данных» один раз, а формулы по его результату используются в любом месте страницы. Это не то же самое, что «Глобальные переменные в сквозных секциях» (вкладка «Переменные» в меню скрепки, глава 21).

### Панель
- Панель секции: ✕, ⧉, ▲, ▼, название «Глобальные переменные», кнопка **«+ Добавить переменную»** (новая переменная получает тип «Запрос к базе данных» и имя `table`; два одинаковых имени дают значок ⚠).
- Каждая строка (виджет «Переменная») показывает тип, описание, имя и **значение в редакторе** (`var1: 4`). Панель строки: гаечный ключ (настройки), ⧉, ✕.
- Настройки переменной: «Название переменной», «Описание переменной», «Тип переменной» (**«Запрос к базе данных»** или **«Формула»**).
  - **«Запрос к базе данных»:** «Подключение к таблице» (список: «Не выбрано», «Формула» и таблицы сайта, например «Товары»). После выбора таблицы три вкладки: **«Запрос»** (кнопки «Добавить фильтр» и «Добавить сортировку», поля «Количество записей» по умолчанию 10 и «Пропуск записей» 0, кнопки «Применить» и «Отменить»), **«Результат (N)»** (таблица записей; в редакторе грузится не больше 20 записей), **«Переменная: <имя>»** (дерево JSON: `table.rows[i].<колонка>`).
  - **«Формула»:** поле формулы (значок fx) и «Предпросмотр».
- **Результат считается после снятия фокуса с поля** (клик мимо поля): пока курсор в поле формулы, предпросмотр показывает `null`, а строка с переменной обновляется после blur. Строка с ошибкой подсвечивается красным.

### Что внутри переменной запроса
Значение — объект `{ "rows": [ … ], "count": 4, "totalCount": 4 }`. `rows[i]` содержит колонки таблицы по ключам (`title`, `name_item`, `price_item`, …). `count` — сколько записей вернул запрос (с учётом лимита), `totalCount` — сколько всего.

### Формулы и порядок
- В формуле доступны **другие переменные секции по имени**: `var2 = var1 * 2` → 8, `total = table.count` → 4. Имя переменной запроса — это и есть `table` из главы 20, но здесь им управляет пользователь (не `table.current`: «текущей записи» в секции нет, только `table.rows`).
- Агрегаты из главы 20 работают на `rows`: `sum(map(table.rows, item.price_item))` → **21500** (100 + 200 + 20000 + 1200, все 4 записи таблицы «Товары»), а не 300 из превью-выборки в блоках.
- Порядок строк неважен для результата: `var2` в первый момент показал `null` и пересчитался в 8 после создания `var1`.

### Использование в тексте
Любой текст страницы: в панели форматирования **«Переменная»** ({x}) → «Источник данных» → **«Формула»** → в поле формулы имя переменной (`total`). Источники в списке: «Карточка товара», «Переменные сайта», «Адресная строка», «Формула», «Данные пользователя»; **глобальные переменные отдельного источника не имеют, берутся через «Формула»**. Кнопка «Переменная» может быть скрыта в узком окне редактора (панель обрезается); её можно нажать программно: `document.querySelector('button.fr-command[title="Переменная"]')` (`mousedown`, `mouseup`, `click`; фокус остаётся в тексте).

AST узла в тексте — как в главе 20, формула просто ссылается на переменную: `{"type":"Variable","variable":{"target":"string","source":"formula","id":"system-year","formula":"total"}}` (`id` у формулы не используется).

### JSON секции (экспорт)
```json
{"uid":"…","className":"SectionVariables","data":{"datamix":{"sectioncommon":"4.4"},
 "common":{"handlers":"common","vals":{"commonColor":{"datamix":{"color":"4.4"},"data":[0,0,0,1]}}},
 "cells":{"cont":{"datamix":{"cont":"4.4"},"sources":[
  {"uid":"…","className":"WidgetVariable","data":{"settings":{"handlers":"settings",
    "vals":{"type":"formula","about":"Складываем 2 + 2","formula":"2 + 2"},"tabs":{"primary":"main"}},
    "datamix":{"repeater":"4.4"},"cells":{"query":{},"variable":"var1"}},"redactor":"4.4"},
  {"…":"запрос: vals {\\"type\\":\\"query\\",\\"about\\":\\"\\",\\"formula\\":\\"\\"}, cells {\\"query\\":{\\"from\\":\\"<ID таблицы>\\"},\\"variable\\":\\"table\\"}"}
 ]},"datamix":{}}},"redactor":"4.4","variants":[],"multilandings":[],"virtualHeight":{…}}
```
- Переменная — `WidgetVariable`: `cells.variable` = имя, `settings.vals.type` = `formula` | `query`, `settings.vals.formula` = текст формулы, `about` = описание, `cells.query` = `{}` у формулы и `{"from": "<ID таблицы>"}` у запроса (ID таблицы сайта, например `6af2f94d6d042cdefb037d93` для «Товары»; фильтры, сортировка, лимит добавляются в `cells.query` как в главе 15/20 **[?]** — лимит 10 по умолчанию в JSON не пишется).
- Секцию можно собрать скриптом и вставить через «Импорт», но ID таблицы нужно взять из экспорта запроса, подключённого в редакторе.

### Как использовать
1. Нужна выборка или итог по таблице вне блока записей (сумма, число, минимум и максимум, список названий) → создай «Глобальные переменные», в ней запрос к нужной таблице, затем формулы поверх `table.rows`.
2. Вставь переменную в текст через {x} → «Формула» → имя переменной.
3. Имена делай понятными и уникальными; не повторяй `table` дважды.


## 23. Настройки страницы («Страница» и соседние меню)

Проверено 11 ноября 2026 в редакторе и на опубликованной тестовой странице (все значения включены, опубликованы, проверены в HTML сайта и возвращены обратно). Хранятся в **`App.page.globals`** (консоль редактора) и попадают в экспорт страницы («Трансфер», глава 14).

### Верхняя панель редактора
`A / B` · «Страница ▾» · «Данные ▾» · «Помощь ▾» · переключатель устройств (телефон, планшет, ноутбук, десктоп) с меню «Адаптивность» · статус сохранения · откат/возврат · предпросмотр · «Опубликовать» · закрыть.
- **A / B:** если тест не включён, окно «Ошибка: A / B тест не включен» (закрывается OK). **Чтобы A/B-тест работал, его нужно дополнительно включить в личном кабинете** (по сообщению пользователя); кнопка в редакторе сама тест не запускает.
- **«Помощь»:** справка (чат, почта, ссылки на Базу знаний и Академию) и «Версия редактора: 4.4».
- **«Адаптивность»** (стрелка справа от значков устройств): ширины экранов `globals.screenSizes` (`xs` 290, `sm` 738, `md` 962, `lg` 1170 px по умолчанию), «Отступы по бокам на телефонах» `globals.screenXsPadding` (15 px), `globals.screens` = `"screens-xs-sm-md-lg"`.

### «Адаптивность»: `screenSizes` и `screenXsPadding` (проверено на сайте 11 ноября 2026)
Меню открывается стрелкой справа от значков устройств: на рисунках телефона, планшета, ноутбука и монитора **редактируемые поля ширины** (`xs`, `sm`, `md`, `lg`), ниже «Отступы по бокам на телефонах: N px». Поля сохраняются при уходе с них (Tab). Хранится: `globals.screenSizes = {"xs":290,"sm":738,"md":962,"lg":1170}`, `globals.screenXsPadding = 15`, `globals.screens = "screens-xs-sm-md-lg"`.

Тест: `lg 1300, md 1000, sm 800, xs 290`, отступ `40` → публикация → CSS сайта. Что получилось (и что было при значениях по умолчанию):

| Режим | Что меняется на сайте | По умолчанию (1170/962/738) | Тест (1300/1000/800) |
| --- | --- | --- | --- |
| `.screen-lg` | `min-width` и `.container{width}` | 1200 / 1140 | 1270 / 1270 (**размер − 30**) |
| `.screen-md` | то же | 960 / 940 | 978 / 978 (**размер − 22**) |
| `.screen-sm` | то же | 720 / 720 | 782 / 782 (**размер − 18**) |
| `.screen-xs` | `.container{max-width; padding}` | 737 / `0 15px` | 799 / `0 40px` (**sm − 1**, отступ = `screenXsPadding`) |

- В редакторе контейнер на десктопе стал 1270 px (было 1140): значит поле `lg` задаёт ширину холста.
- **Пороги режима по ширине окна** (страница в iframe разной ширины): при тесте `lg 1300 / md 1000 / sm 800`: ширина **> 1300** → `screen-lg`; **> 1000** (до 1300 включительно) → `screen-md`; **> 800** → `screen-sm`; **≤ 800** → `screen-xs`. То есть значение каждого поля — верхняя граница нижнего режима (`sm` отделяет телефон от планшета, `md` — планшет от ноутбука, `lg` — ноутбук от десктопа). Поле `xs` (290) на пороги и CSS не повлияло, это ширина превью телефона в редакторе **[?]**.
- Медиазапросы CSS при этом не меняются (`max-width:767px`, `min-width:768px`, `max-width:500px`…): режим выставляет скрипт классом на `body.area` (`screen-lg|md|sm|xs`), а не `@media`.
- Для телефона (`screen-xs`) контейнер 100% ширины с боковыми полями `screenXsPadding`.
- Вернул 1170/962/738/15 и опубликовал: CSS сайта снова 1200/1140, 960/940, 720/720, 737 и `0 15px`.
- Зеро-секции при другом `screenSizes` не меняются: холст остаётся 1200 / 960 / 720 / 320 (проверено, гл. 42).

### Меню «Страница» — 8 вкладок

| Вкладка | Что настраивается | Ключ в `globals` / `App.page` |
| --- | --- | --- |
| **Шрифты** | шрифт текста и заголовков, список используемых шрифтов | `globals.fonts` (глава 16) |
| **Цвета** | палитра страницы (9 ячеек) | `globals.colors` (глава 16) |
| **Мультилендинг** | «Параметр URL», «Условие», «Варианты» | `App.page.multilandings` (ниже) |
| **Прокрутка** | флажок «Режим презентации при прокрутке» | `globals.scroll.snapping` |
| **Загрузка** | флажок «Поздняя загрузка скрытого содержимого» | `globals.loading.cuts` |
| **Язык** | «Язык страницы» (20 языков) | `globals.language` |
| **JSON-LD** | микроразметка | `globals.jsonld` |
| **Трансфер** | перенос всей страницы | — |

**Все поля сохраняются после снятия фокуса** (клик мимо поля). Флажки и списки пишутся сразу.

### Прокрутка — «Режим презентации при прокрутке»
«Страница будет вести себя как большой вертикальный слайдер секций». `scroll: {"snapping": true}`. На сайте: `.area-wrapper` получает класс `scroll-snap` (`scroll-snap-type: y mandatory`), каждая секция — `scroll-snap-align: start` (проверено: 4 секции страницы). Секция «Глобальные переменные» на сайте не отображается (глава 22) и в слайдер не входит. Секции выше экрана при `mandatory` могут не прокручиваться целиком — для длинных секций режим не включай **[?]**.

### Загрузка — «Поздняя загрузка скрытого содержимого»
«Если на сайте много слайдеров, вкладок и спойлеров, это ускорит загрузку. При этом поисковые системы могут хуже индексировать скрытое содержимое». `loading: {"b64img": true, "cuts": false}`: `cuts` — этот флажок; `b64img` (по умолчанию `true`) в интерфейсе не выводится, на сайте 4 из 5 картинок страницы стояли как `data:` URI **[?]**.

**Проверено на опубликованной странице 11 ноября 2026** (секция: вкладки «Вкладка 1/2/3» с текстом «СКРЫТЫЙ ТЕКСТ ВКЛАДКИ ДВА» во второй вкладке и спойлер с текстом «СКРЫТЫЙ ТЕКСТ СПОЙЛЕРА»; искали эти строки в исходном HTML, который отдаёт сайт, `fetch` страницы):

| Что | `cuts: false` | `cuts: true` |
| --- | --- | --- |
| Текст неактивной вкладки 2 в исходном HTML | есть | **нет** |
| Клик по «Вкладка 2» на сайте | показывает текст | показывает текст (подгружается при клике) |
| Текст свёрнутого спойлера (`is-collapsed`) | есть | **есть** (спойлер не режется) |
| Размер исходного HTML (спойлер развёрнут / свёрнут) | 80321 / 80562 символа | 80151 / 80394 символа (разница небольшая, ~170) |

Вывод: `cuts` убирает из исходного HTML **содержимое неактивных вкладок** (подгружается при клике), **свёрнутые спойлеры остаются в HTML**. Слайдеры не проверялись **[?]**; где хранятся данные подгружаемых вкладок (отдельный запрос или закодированная строка в странице) — не исследовано **[?]**. Для SEO-важного текста во вкладках флажок лучше не включать: поисковики видят только активную вкладку. При проверке JS/текста во вкладках учитывай это: DOM неактивных вкладок создаётся после клика.

**Как собрать тест (по этому опыту):** «Вкладки» и «Спойлеры» на верхней панели виджетов: клик по пункту открывает список шаблонов, виджет вставляется перетаскиванием (`left_click_drag`) в секцию. Свернуть спойлер в редакторе: клик по переключателю (`[cr-spoiler-toggle]`), значок шеврона. В панели настроек спойлера («Выбрать дизайн», «Цвет фона», «Размер тени») флажка «развёрнут» нет.

### Язык
«Эта настройка меняет язык в счётчиках и системных всплывающих сообщениях». Список: Русский (`ru`), Английский (`en`), Португальский (Бразилия), Испанский, Китайский упрощенный, Немецкий, Итальянский, Французский, Польский, Латышский, Болгарский, Чешский, Иврит, Греческий, Грузинский, Румынский, Казахский, Украинский, Киргизский, Узбекский. Коды, кроме `ru` и `en`, не снимались. **На сайте** ставится `<html lang="en">`; интерфейс редактора не меняется (`body.l10n-ru`).

### JSON-LD
«Это формат описания данных» (ссылка на Яндекс Справку). Вкладки «Редактирование» (редактор кода с подсветкой, битый JSON подсвечивается красным; значок fx только оформление) и «Предпросмотр» (тот же JSON с отступами). Значение — строка в `globals.jsonld`, по умолчанию `"{\n  \n}"`. На сайте превращается в `<script type="application/ld+json">`, тело перепечатывается с отступами. **Формулы `{…}` внутри не вычисляются**: `"name": "Тест {1 + 1}"` вышло буквально. Пустое поле — тега нет. Закрывающие скобки редактор не добавляет сам (ввод `{…` без `}` остаётся красным).

### Мультилендинг (подмена содержимого по параметру адреса)
**Проверено на сайте 11 ноября 2026: работает.** Два уровня.
1. **Страница → «Мультилендинг»:** поле «Параметр URL» (имя параметра адреса), «Условие» (`full` «Равняется», `part` «Содержит», `begin` «Начинается на», `end` «Заканчивается на»), список «Варианты» (имя варианта; «Добавить вариант», ✔/⊘, у строки ✎ и ✖). Хранится как `App.page.multilandings = {"options": {"urlparameter": "ml", "condition": "part"}, "list": [{"id": 1794401114294, "name": "promo"}]}`. **Имя варианта и есть значение, которое ищется в параметре** (условие по умолчанию «Содержит»).
2. **Секция → кнопка «Мультилендинг»** на синей панели: вкладка «Варианты секции» («Базовый вариант» и «+ Добавить вариант секции», у варианта ✎, дублировать, ✖) и вкладка «Условия мультилендинга» («Условие: Параметр URL «ml» содержит «promo»» и список «Показывать вариант»: «Базовый вариант» или вариант секции; значение списка — числовой id варианта секции).
   - **Как править вариант:** клик по названию варианта в «Вариантах секции» включает режим редактирования варианта (секция и панель становятся **зелёными**, на кнопке «Мультилендинг: <имя варианта>»). Правки в этом режиме относятся только к варианту. Вернуться к базе — клик по «Базовый вариант».
   - **Привязка:** во вкладке «Условия» выбери в «Показывать вариант» этот вариант секции (иначе вариант не подключается к значению параметра).
3. **Экспорт секции** (⧉ → «Экспорт»): в режиме варианта это отдельная секция с полями **`variantName`** (имя варианта секции) и **`multilandings: [<id варианта страницы>]`** (id из `App.page.multilandings.list`, здесь `[1794401114294]`); у базовой секции `variants` и `multilandings` пустые.

**Результат на сайте (страница с параметром `ml`, вариант «promo» меняет заголовок секции):**
| Адрес | Что показано |
| --- | --- |
| `/zero` | базовая секция |
| `/zero?ml=promo` | вариант «Секция для promo» |
| `/zero?ml=my-promo-2` | вариант (условие «Содержит») |
| `/zero?ml=other` | базовая секция |

- **Метки `utm_*` на тестовом домене не сработали.** Документация (https://creatium.academy/help/multilanding-setup) строит пример на `utm_campaign` (`/multilending/?utm_campaign=msk`, домен `creatium.site`). На тестовой странице `*.creatium.work` (11 ноября 2026) метка не сработала ни без слэша (`/zero?utm_campaign=msk`), ни со слэшем (`/zero/?utm_campaign=msk`, как требует документация): сайт делает редирект (1-2 шага) на `/zero` и **вырезает `utm_*` из адреса**, показывается базовый вариант. Обычный параметр (`ml`) работает. Вывод: на `*.creatium.work` используй свой параметр; работает ли `utm_*` на подключённом домене или на `*.creatium.site` — не проверено **[?]**.
- Варианты читаются при загрузке страницы (на стороне сайта), не скриптом после загрузки: в HTML опубликованной страницы вариант подставляется вместо базы.
- Удаление варианта (страницы или секции) подтверждения не требует.

**Нюансы из документации Креатиума** (https://creatium.academy/help/multilanding-setup), сверено с редактором:
- **Порядок работы:** сначала доведи **базовую** страницу (общее предложение); затем в каждой секции, где нужны отличия, добавь по варианту под каждую аудиторию и поменяй их содержимое; затем «Страница → Мультилендинг» (параметр и варианты страницы); затем в каждой секции с вариантами во вкладке «Условия» выбери, какой вариант секции показывать; публикация.
- **Что можно называть параметром и значением:** только **латиница в нижнем регистре, цифры и подчёркивание** (`utm_campaign`, `target`, `ydirect`, значения `msk`, `spb`). **Нельзя** русские буквы, пробелы, кавычки, скобки и прочие спецсимволы, **заглавные буквы**. Это относится к имени параметра и к именам вариантов страницы (они же значения параметра); имена вариантов секций («Секция msk») могут быть любыми.
- **Поведение «Условия»** (пример `utm_campaign`, варианты `msk` и `spb`):
  - **«Равняется»** — вариант только при точном совпадении (`utm_campaign=msk`); иначе базовый;
  - **«Содержит»** — достаточно, чтобы значение содержало слово (`yandexmsk`, `spbgoogle`). По умолчанию, подходит для нескольких кампаний с разными, но содержащими слово, метками (проверено: `my-promo-2` содержит `promo` → вариант);
  - **«Начинается»** — слово в начале значения (`spbgoogle`);
  - **«Оканчивается»** — слово в конце (`googlespb`).
  Без метки или с неподходящим значением показывается **базовый вариант** (проверено).
- **Адрес:** по документации перед `?` должен быть слэш: `https://сайт/страница/?utm_campaign=msk`; у главной слэш уже есть (`https://сайт/?utm_campaign=msk`). Мои проверки со своим параметром работали и без слэша (`/zero?ml=promo`).
- **Реклама:** в объявлении (например, в Яндекс.Директе) в «Ссылка на сайт» указывай ссылку с нужной меткой; без метки посетитель увидит базовый вариант.

### Трансфер
«Перенос содержимого страницы»: кнопка «Скопировать текущую страницу целиком» и подсказка «Нажмите Ctrl+V (или Cmd+V на MacOS), чтобы заменить текущую страницу скопированной». Вставка заменяет всю страницу, делай только на тестовой странице и с согласия пользователя (см. `editor-workflow.md`). Кнопка пишет в буфер обмена пользователя, нужно его согласие.

### Меню «Данные» (вкладки)
«Шаблонная страница» (поле «Название переменной», `globals.pageItemVariable`, по умолчанию `pageItem`; подсказка «Таблица не подключена: подключите её в настройках страницы в личном кабинете»), «Адресная строка» (`globals.url`, например `max_price` со значением по умолчанию), «Сессия», «Пользователь», «Состояние» (`globals.state.constants` и `variables`). Подробно «Адресная строка», «Состояние» и «Шаблонная страница» — глава 25; «Сессия» и «Пользователь» не описаны **[?]**; источники данных переменных — глава 20.

### Что не нашлось в редакторе
Баннер cookie (`globals.cookie`: `show`, `text`, `button`) и SEO-поля страницы (заголовок, описание, favicon) в редакторе не настраиваются — они в кабинете (гл. 31).

### Как использовать
- Язык счётчиков и системных окон → «Язык»; режим слайдера секций → «Прокрутка»; SEO-микроразметку → «JSON-LD» (готовый валидный JSON, без формул).
- Перед проверкой настроек на сайте публикуй тестовую страницу с согласия пользователя и возвращай значения обратно.


## 24. «Карточка товара» в настройках блока

Проверено 11 ноября 2026 в редакторе и на опубликованной странице (каталог из таблицы «Товары», кнопка «Подробнее» в карточке с действием «Добавить товар в корзину»). Результаты на сайте — в разделе «Как работает на сайте».

**Где.** Выбери блок (`WidgetElement`, виджет «Блок» или блок записи в «Секции с блоками») → гаечный ключ на его панели. Без включения в панели два флажка: **«Карточка товара»** и **«Ссылка»**. После включения «Карточка товара» панель блока называется «Карточка товара» и добавляет поля:
- **«Название товара»** и **«Цена товара»** — однострочные поля текста с кнопкой **{x}** (можно писать обычный текст, цифры и вставлять переменные);
- **«Изображение товара»** — выбор картинки (по умолчанию «Источник: Загруженное», файл шаблона `aibo.jpg`, «Качество: 8»; источники те же, что у виджета «Картинка», в том числе таблица);
- **«Не добавлять изображение в корзину»** (`image_ignore`);
- **«Ссылка»** (`link`, `link_href`, `link_newtab`, `link_nofollow`) — вся карточка становится ссылкой (см. «Флажок «Ссылка»» ниже).

Назначение: блок становится товаром для корзины (кнопка «в корзину» внутри него берёт название, цену и картинку отсюда) — по роли `role`. **Чтобы кнопка работала, у неё в «Действие» должно быть «Добавить товар в корзину»** (по умолчанию «Открыть окно»); кнопка должна стоять внутри блока с флажком «Карточка товара». Проверено на сайте.

### Что хранится (`settings.vals` блока)
```json
{"role": true,
 "name":  {"datamix": {"ast": "4.4"}, "children": [{"type": "Code", "code": "Название товара"}]},
 "price": {"datamix": {"ast": "4.4"}, "children": [{"type": "Code", "code": "0 руб."}]},
 "image": {"datamix": {"img": "4.4"}, "legacy_pack": "icons-round-commerce", "file": "//static.creatium.app/nodes/SectionShop/1/aibo.jpg", "size": [650, 650]},
 "image_ignore": false, "link": false,
 "link_href": {"datamix": {"ast": "4.4"}, "children": [{"type": "Code", "code": "https://"}]},
 "link_newtab": false, "link_nofollow": false}
```
- `role: true` — признак «Карточка товара» (флажок). `name` и `price` — **AST текста** (как в главе 19/20): статические значения — узлы `Code`, динамические — узлы `Variable`.
- **Цена — просто текст:** можно писать числом (`"250"`) или текстом (`"0 руб."`, `"от 100 ₽"`). По умолчанию в шаблоне `"0 руб."`. Для цены-переменной из таблицы (`100`) в корзину уходит `"100"`; цена-текст «от 200 ₽» в корзине показывается текстом без расчёта сумм, в заявке превращается в число (проверено, гл. 28).

### Статика и динамика
- **Статичное значение:** вводишь текст в поле (`Статичный товар`, `250`) — в JSON узел `Code`.
- **Динамическое значение:** кнопка **{x}** в поле → «Источник данных»: «Карточка товара», «Переменные сайта», «Адресная строка», «Формула», «Данные пользователя» и (внутри блока, привязанного к таблице) **«Таблица «Товары»»** с колонками (Title, Название товара, Цена товара, Фото товара, ЧПУ, SEO Title, Описание товара, Ссылка…).
  - Блок записи в «Секции с блоками» (таблица подключена): {x} по умолчанию «Таблица «Товары»» → «Переменная» (колонка). Для названия «Название товара» получаем JSON `{"type":"Variable","variable":{"target":"string","source":"variable-table","source_id":"<ID таблицы>","id":"name_item"}}`. В редакторе значение берётся из текущей записи («Сумка»).
  - Источник **«Формула»** — `{"type":"Variable","variable":{"target":"string","source":"formula","id":"system-year","formula":"1 + 1"}}` (в поле «Название» отобразилось «2»); работает любая формула из главы 20. Формула, которую редактор не может вычислить (например, ссылается на отсутствующую переменную), показывается красным «?» и **не сохраняется в JSON**.
  - Источник **«Карточка товара»** (используется во вложенных виджетах: текст, кнопки и т. д.): «Переменная» = «Название товара» / «Цена товара» — подставляет значение из настроек карточки (статика «Статичный товар» подставилась в текст внутри блока, цена «0 руб.» тоже).
- **Глобальные переменные** (секция «Глобальные переменные», глава 22) в поле карточки доступны через «Формулу», если секция есть на странице. (Мой промежуточный вывод «глобальные переменные в карточке недоступны» был ошибкой: секция была удалена пользователем.)

### Выбор из переменных (проверено в блоке секции «Каталог», таблица «Товары»)
Кнопка **{x}** у «Названия» и «Цены» открывает окно: «Источник данных» → «Переменная» → «Модификатор». Источники (в блоке записи): **«Карточка товара», «Переменные сайта», «Адресная строка», «Формула», «Данные пользователя», «Таблицы → Товары»**; по умолчанию в блоке записи выбран «Таблица «Товары»» (колонки: Title, Название товара, Цена товара, Фото товара, ЧПУ, SEO Title, Описание товара, Ссылка…). Для «Переменных сайта» по умолчанию «Текущий год».
- **Можно смешивать текст и переменные.** Пример цены: `250` + «Текущий год» → `[{"type":"Code","code":"250"},{"type":"Variable","variable":{"target":"string","source":"variable-site","source_id":"<ID таблицы>","id":"system-year"}}]`.
- **Название из таблицы:** `{"type":"Variable","variable":{"target":"string","source":"variable-table","source_id":"<ID таблицы>","id":"name_item"}}`; цену берут так же из колонки `price_item`. Значение берётся из **текущей записи** (первый блок «Сумка», второй «Кошелёк»): шаблон блока один на все записи.
- Значения полей **сохраняются в блоке, даже если снять флажок «Карточка товара»** (`role` станет `false`, `name`/`price`/`image` остаются), и появляются снова при повторном включении.

### Выбор фото товара (для корзины)
Поле «Изображение товара» показывает превью, «Источник», «Имя файла» и «Качество». Клик открывает окно с вкладками **«Изменить»**, **«Настроить»** и **«Pixabay.com»**.
- **«Изменить» → «Источник»:** «Загруженное» (список загруженных файлов сайта с флажками, «Выбрать все»), «Карточка товара», «Переменные сайта», «Формула», «Данные пользователя», «Таблицы → Товары». Для «Товары» показываются колонки типа «Картинка» (**«Фото товара»**, превью текущей записи) и кнопки «Загрузить с компьютера», «Загрузить по ссылке».
- **«Настроить»:** «Название файла» (кнопка «Изменить», создаёт копию с новым именем), «Качество картинки» 1–10 (по умолчанию 8), флажок «Размытый предпросмотр» (размер предпросмотра 16 по шкале 1–20), флажок «Умное масштабирование» (картинка загружается в том размере, в котором используется).
- **JSON:** для фото из колонки таблицы `image` получает `"source":"variable-table","source_id":"<ID таблицы>","variable_id":"photo_item"` (рядом остаётся старый `file` шаблона):
```json
"image": {"datamix": {"img": "4.4"}, "source": "variable-table", "legacy_pack": "icons-round-commerce",
          "source_id": "6af2f94d6d042cdefb037d93", "variable_id": "photo_item",
          "file": "//static.creatium.app/nodes/SectionShop/1/aibo.jpg", "size": [650, 650]}
```
  Для «Загруженного» `source` нет, только `file` и `size`.
- Флажок **«Не добавлять изображение в корзину»** (`image_ignore: true`) убирает фото из корзины. С флажком в корзине нет картинки (проверено, гл. 28); без флажка фото уходит в корзину (см. «Как работает на сайте»).

### Нюансы интерфейса (из эксперимента)
- **Перед записью в «Название товара» и «Цена товара» проверь, что поле пустое** (правило пользователя): иначе новый текст дописывается к старому и в значении получаются два текста. Порядок: клик в поле → `cmd+a` → `Delete` → убедиться, что поле пустое (скриншот или экспорт), и только потом вводить значение или вставлять {x}. Значения по умолчанию («Название товара», «0 руб.») тоже надо стереть; помни, что поля хранят прежние значения даже при снятом флажке.
- Поля панели карточки **сохраняются при уходе в другое поле панели** (клик в «Цену» после правки «Названия»). Закрытие панели Escape или кликом вне, пока поле с переменной не потеряло фокус, может не записать изменение: после правки перейди в соседнее поле и проверь «Экспорт» (⧉ секции).
- Окно переменной ({x}) закрывается кликом по другой подписи панели; Escape его отменяет.
- Блок записи в «Секции с блоками» (с привязкой к таблице) не имеет кнопки ⧉ в своей панели; экспорт брать у секции.
- Клик по «Карточка товара» в панели случайно снимает флажок, не кликай по подписи в области флажка. Поле «Цена товара» может сохранять отображение прежнего содержимого при переключении блоков (брать значение из «Экспорта»).

### Как использовать
- Для каталога из таблицы: на блоке записи включи «Карточка товара», «Название товара» и «Цена товара» привяжи к колонкам (`Таблица «Товары»` → «Название товара», «Цена товара»), изображение — к колонке «Фото товара».
- Для одиночного товара вручную: обычный блок → «Карточка товара» → статичные название и цена (цена числом или текстом), картинка.
- Кнопке внутри карточки поставь «Действие» → «Добавить товар в корзину». Остальные карточки каталога используют тот же шаблон, поэтому настройка делается один раз.
- Публикуй страницу только с согласия пользователя.

### Как работает на сайте (проверено на опубликованной странице)
- **Действие кнопки:** в списке «Действие кнопки» пункт «Добавить товар в корзину» стоит далеко вниз списка; список обрезается окном, в автоматизации пункт ищется по тексту (`<a>`) и нажимается через JS.
- **Что происходит по нажатию:** всплывает окно «Добавлено в корзину!» со ссылкой «Открыть корзину» и кнопкой «ОК». Ссылка ведёт на страницу `/cart` («Корзина — оформление заказа»): список товаров с фото, названием, ценой, счётчиком количества (− / +) и кнопкой удаления. Виджет «Корзина» на текущей странице для этого не нужен.
- **Где хранится корзина:** в `localStorage` ключ `cart` (в браузере посетителя, не на сервере). Формат — массив товаров, каждый товар — массив полей:
```json
[[{"name":"Название товара","type":"title","value":"Кошелек"},
  {"name":"Цена товара","type":"price","value":"100"},
  {"name":"Изображение товара","type":"photo","value":"https://img2.creatium.app/.../product1.png#{\"size\":[900,900],\"quality\":8}"},
  {"name":"Количество","type":"amount","value":1}]]
```
  Цена — строка (`"100"`), у фото в адресе после `#` JSON с размером и качеством.
- **Название, цена и фото из таблицы:** у каждой карточки каталога в корзину уходят свои значения (Кошелек 100, Телефон 20000) — берётся запись таблицы, к которой относится карточка.
- **Повторное добавление:** тот же товар не дублируется, а увеличивает `Количество` (1 → 2).
- `image_ignore: true`, цена-текст и оформление заказа на `/cart` проверены в гл. 28.

### Флажок «Ссылка»: вся карточка — ссылка (проверено на сайте)
Флажок «Ссылка» в панели блока делает кликабельной **всю карточку** (например, переход на шаблонную страницу товара). После включения в панели появляются:
- **поле адреса** (`link_href`, по умолчанию `https://`, справа {x}): очисти поле перед записью, как и название/цену; адрес можно задать текстом или переменной ({x} → «Таблица «Товары» → «Ссылка»» подставляет адрес из колонки, в редакторе виден как `https://example.com/wallet`);
- **«В новой вкладке»** (`link_newtab`) → `target="_blank"`;
- **«Атрибут rel="nofollow"»** (`link_nofollow`) → `rel="nofollow"`.
JSON тот же, что в разделе «Что хранится»: `"link": true`, `"link_href": <AST>`, `"link_newtab"`, `"link_nofollow"`.

**На сайте** (опубликовано, каталог из таблицы):
- Весь блок оборачивается в `<a href="…" target="_blank" rel="nofollow">`, внутри остаются фото, название, цена и кнопка. Адрес у каждой карточки свой из колонки таблицы (Кошелек → `https://example.com/wallet`, Часы → `https://example.com/watch`).
- Если в колонке таблицы адрес пустой, ссылка всё равно рисуется, но с пустым `href` (Телефон, Сумка): заполняй колонку у всех товаров или не включай флажок.
- **Кнопка с действием «Добавить товар в корзину» внутри карточки-ссылки работает**: по нажатию товар добавляется в корзину, ссылка не открывается (проверено). Клик по остальной карточке (фото, текст) открывает ссылку в новой вкладке.
- **Ссылка на шаблонную страницу товара:** адрес шаблонной страницы товара на сайте — **`/<ЧПУ>`** (например `https://<сайт>/chasy`, подсказка пользователя, проверено curl: `/chasy`, `/telefon`, `/sumka` → 200). Поэтому в поле адреса блока пиши `/` + {x} → «Таблица «Товары» → ЧПУ» (или полный адрес с доменом). Короткий путь без домена в `href` карточки не проверялся на сайте; ранее на сайте проверена связка `/hermes-test?model=` + ЧПУ (`<a href="/hermes-test?model=telefon">`, у каждой карточки свой ЧПУ). Подробнее — глава 25.


## 25. Меню «Данные»: «Адресная строка», «Состояние», «Шаблонная страница»

Проверено 11 ноября 2026 в редакторе. Меню «Данные» (верхняя панель, рядом со «Страница» и «Помощь») — панель из 5 вкладок: «Шаблонная страница», «Адресная строка», «Сессия», «Пользователь», «Состояние». «Сессия» и «Пользователь» пока не описаны **[?]**.

### Зачем нужно
Страница на сайте часто зависит от данных, которых в редакторе нет: параметров адреса (`?max_price=150`), текущей записи шаблонной страницы, пользователя. В редакторе их **подставляют вручную**, чтобы проверять, как страница выглядит при разных значениях. Эти значения работают **только в редакторе** и не меняют опубликованный сайт; на сайте параметры берутся из реального адреса.

### «Адресная строка» (`App.page.globals.url`)
Список тестовых GET-параметров (`имя = значение`). Над списком показывается собранный запрос (`?max_price=150&test_a=...`).
- **Изменить значение:** поле справа от `=`; после ухода фокуса применяется сразу, **страница перерисовывается**.
- **«Добавить параметр»:** открывает системное окно (prompt) «Название параметра адресной строки». Новый параметр получает значение по умолчанию «Тут значение». **Окно блокирует вкладку для автоматизации: попроси пользователя ввести имя и нажать ОК.**
- **Крестик справа в строке** удаляет параметр.
- **«Очистить параметры»** удаляет все параметры сразу.
- **«Ввести адрес целиком»:** тоже системное окно «Адрес страницы с параметрами»; вводят строку вида `?max_price=1000&test_b=5`: старые параметры заменяются на заданные (проверено: `max_price=1000`, `test_b=5`). Это самый быстрый способ задать набор параметров и тоже требует ручного ввода пользователем.
- **Хранение:** `App.page.globals.url` = `{"max_price":{"value":"1000"}}` (значение — всегда строка, пустой набор — `{}`). Хранится в странице вместе со значениями, поэтому остаётся после перезагрузки редактора; не забудь вернуть исходные значения перед публикацией.
- **Как используется в секциях:** переменная с источником «Адресная строка» (в JSON `"source":"get-parameter","id":"max_price","fallback":""`, подробнее в главах 17/20). Пример (проверено на каталоге): условие фильтра таблицы «`price_item` меньше или равно `max_price`» (`cells.query.where.filters`, `type: "lower than or equal"`, `ignore_empty: true`). Результат в редакторе:
  - `max_price=1000` → товары до 1000 (в тесте 2 из 4: Сумка 200, Кошелек 100);
  - `max_price=150` → остаётся только Кошелек (100);
  - параметров нет → фильтр не применяется (`ignore_empty`), показаны все 4 товара.
  Ссылки-«чипсы» на странице (`<a href="?max_price=150">`) на сайте меняют адрес и перезагружают страницу, в редакторе их работа заменяется ручным вводом параметров.

### «Состояние» (`App.page.globals.state` и итоговый JSON)
Вкладка **только для чтения**: показывает JSON со всем, что страница «знает» сейчас. **Клик по имени ключа копирует его путь в буфер обмена** (всплывает подсказка «Скопировано: url.params.max_price»): так получают точное имя переменной для формул и условий, например `url.params.max_price`, `member`, `pageItem`.
```json
{"url": {"href": "https://<сайт>.creatium.work/zero", "host": "<сайт>.creatium.work", "path": "/zero",
         "query": "", "params": {"max_price": "1000"}},
 "memberId": 0, "member": null, "pageItem": null}
```
- `url.params` — значения вкладки «Адресная строка» (после правки обновляются сразу); `url.href/host/path` — адрес опубликованной страницы; `url.query` в редакторе остаётся пустым даже при заданных параметрах.
- `memberId`, `member` — данные пользователя (вкладка «Пользователь», в тесте `0` и `null`).
- `pageItem` — текущая запись шаблонной страницы (`null`, пока таблица не подключена).
- Отдельно в данных страницы лежат `globals.state = {"constants": [], "variables": []}`: константы и переменные состояния страницы **[?]** (как их задавать, не выяснено: в интерфейсе вкладка «Состояние» их только показывает).
Используй вкладку, чтобы убедиться, что страница получила нужные параметры (отладка условий и фильтров).

### «Шаблонная страница» (`globals.pageItemVariable`)
Шаблонная страница — одна страница, которая показывает разные записи таблицы (например, карточка товара). **Таблица и параметр адреса подключаются в личном кабинете** (в редакторе и его данных их нет); на странице без таблицы вкладка пишет «Таблица не подключена: подключите её в настройках страницы в личном кабинете» и показывает поле «Название переменной». Проверено на странице `/hermes-test` (таблица «Товары»).

**Вкладка с подключённой таблицей:**
- заголовок «Таблица: <имя>» и **список записей** (колонки: Title, Название товара, Цена товара, Фото товара, ЧПУ, SEO Title…), кликом выбирают **текущую запись для редактора**;
- «Загрузить ещё записи (если есть)» — подгружает следующие записи;
- «Загрузить по идентификатору» + поле — загружает запись по `Title` (идентификатору);
- **«Название переменной»** (`globals.pageItemVariable`, по умолчанию `pageItem`) — имя, под которым запись доступна в формулах и переменных страницы.
- Выбранная запись подсвечена; в тесте в списке было 3 записи из 4 таблицы (Сумка, Телефон, Часы), «Кошелек» в списке не было, и на сайте его адрес давал 404 (почему запись исключена, не выяснено **[?]**: вероятно, условие подключения в кабинете).

**Что меняется при выборе записи** (вкладка «Состояние»):
- `pageItem` получает всю строку: `title`, `name_item`, `price_item`, `photo_item` (адрес картинки), `url_item` (ЧПУ), `seo_title`, `description_item`, `link_item`;
- в `url.params` добавляется параметр шаблонной страницы (в тесте `model`) со значением ЧПУ записи (`"model": "telefon"`), то есть шаблонная страница определяет запись по ЧПУ из адреса.
Выбор записи действует только в редакторе; значения возвращай (в тесте выбрана «Сумка»).

**На сайте** (проверено):
- **Адрес записи на сайте — `/<ЧПУ>`**: `https://<сайт>/chasy`, `/telefon`, `/sumka` открывают шаблонную страницу с данными своей записи (проверено). Это основной вид ссылки.
- Дополнительно работает и `/<путь страницы>?<параметр>=<ЧПУ>` (`/hermes-test?model=telefon`), где `model` — параметр, который кабинет подставляет в `url.params`. Служебный путь страницы (`/hermes-test`) без параметра — **404**.
- Неизвестный ЧПУ (`/nosuch`) — **404**; запись, которой нет в списке шаблонной страницы (`/koshelek`), тоже 404.
- Заголовок страницы берётся из SEO Title записи (`Телефон — купить за 20 000 ₽`, `Часы — купить за 1200 ₽`, `Сумка — купить за 200 ₽`).
- Ссылку с каталога делают так: в блоке карточки флажок «Ссылка» с адресом `/` + переменная «ЧПУ» (глава 24).
- Адрес вида `/hermes-test/telefon` (путь страницы + ЧПУ) не работает (404).

### Нюансы автоматизации
- Оба окна ввода («Добавить параметр», «Ввести адрес целиком») — `prompt()`: вкладка перестаёт отвечать (клик возвращает ошибку тайм-аута), пока пользователь не нажмёт ОК/Отмена; для ввода нужен пользователь.
- Изменение значения в поле применяется при потере фокуса (как в других панелях): после ввода кликни по заголовку панели.
- Вкладки «Сессия» и «Пользователь» не изучались **[?]**.


## 26. Готовые шаблоны секций библиотеки Creatium

> **Правило использования.** Готовые шаблоны библиотеки использовать **только когда клиент явно просит собрать страницу из шаблонных секций библиотеки Креатиума**. По умолчанию секции собираются своим JSON (главы про `SectionMetaHtml`, нативные виджеты и т. д.): шаблоны тяжёлые (300 КБ и больше на секцию), содержат чужие тексты, картинки и формы, и их нужно переделывать.

Проверено 11 ноября 2026 в редакторе (добавлены и сразу отменены варианты «Подвал №1» и «Таблица цен №1», страница не публиковалась).

### Где и как брать
- **Панель «Добавить секцию»** внизу страницы состоит из двух групп. Верхняя — **типы секций** (пустая, с блоками, разделённая, слайдер, HTML, зеро, карта, всплывающее окно, прелоадер, боковая навигация, сторисы, панели, Notion, глобальные переменные). Нижняя — **семейства готовых шаблонов** (ниже), плюс «Сквозные секции» (глава 21).
- **Клик по семейству** открывает галерею плиток-вариантов (прокручиваемое окно; закрывается Escape). Клик по плитке **добавляет секцию в конец страницы** (перед служебным `SectionHelper`, с анимацией появления) и дальше это обычная редактируемая секция. Признака «из какого шаблона» в JSON секции нет.
- **Имена вариантов** = ключи `Sources.sections`: плитки имеют класс `screen-sprite <семейство><номер>` (`firstscreen1…firstscreen52`, `quote1…quote34`). Всего **744 ключа**; сам `Sources.sections` — только карта ключей (значения `null`), содержимое подгружается при добавлении. Номер плитки = её порядковый номер в галерее.
- **Убрать тестовую секцию:** кнопка отмены (стрелка влево вверху справа) или крестик на панели секции; отмена удобнее (без диалога).

### Семейства (название в панели → ключ → число вариантов)
Текст `text` 27 · Описание `description` 84 · **Обложки** `firstscreen` 52 (это «первый экран») · Преимущества `advantage` 58 · **Форма** `calltoaction` 37 · Видео `video` 21 · Шапка `header` 14 · Подвал `footer` 24 · Цифры `numbers` 31 · Вопросы и ответы `answers` 17 · Каталог товаров `goods` 30 · Карточка товара `product` 15 · Таблица цен `prices` 32 · Галерея `gallery` 35 · Отзывы `reviews` 49 · **Цитата** `quote` 34 (иконка пункта у «Цитаты» ошибочно `reviews`, плитки `quote*`) · Шаги `steps` 23 · Расписание `schedule` 17 · Контакты `contact` 11 · Партнёры `partners` 12 · Акция `sales` 19 · Команда `team` 27 · Калькулятор `calculator` 6 · Пошаговая форма `quiz` 2.
Типы секций с тем же списком ключей: пустая `clear` 3, с блоками `blocks` 10, разделённая `split` 28, слайдер `slider` 3, карта `map` 6, всплывающее окно `modals` 9, и по одному: `zero`, `html`, `preloader`, `sidemenu`, `stories`, `layout`, `notion`, `variables`.

### Что получается в JSON
- Класс секции зависит от шаблона: **«Подвал №1» — `SectionClear`** («Пустая секция»: `data.datamix/style/common/cont`, внутри `WidgetGrid ×2`, `WidgetText ×4`, `WidgetSocials`, `WidgetLine`, `WidgetButton ×12`); **«Таблица цен №1» — `SectionElements`** («Секция с блоками»: `data.settings/cont1/cont2/panel/cells`, внутри `WidgetText ×14`, `WidgetElement ×3`, `WidgetImagedText ×12`, `WidgetButton ×6`, `WidgetField ×6`, **`WidgetForm2 ×3`**, `WidgetLine ×3`). На панели таких секций подпись «Секция с блоками», «Настройки блока».
- **Размер:** 300 КБ (подвал) и 320 КБ (цены) JSON с полными стилями; тексты-заглушки («Гибкие тарифы», «Редактируемый текст»), картинки и иконки с `static.creatium.app` (`//static.creatium.app/svg/icons-line/…`).
- **Формы внутри шаблонов** (`WidgetForm2` в таблице цен) — штатные формы Креатиума; как они отправляют заявки и надо ли подключать `LEAD_JS`, не проверено **[?]**. Перед выдачей клиенту проверь форму и правило «все формы — в заявки».

### Как получить JSON шаблона
Секция → **⧉** на панели секции (второй значок слева) → меню: **«Дублировать», «Копировать», «Вставить», «Экспорт», «Импорт», «Конвертировать в Зеро-блок»**, а ниже «Библиотека компонентов»: **«Экспорт по номеру», «Импорт по номеру», «Открыть библиотеку»**.
- **«Экспорт»** открывает окно с JSON секции (поле `textarea`, кнопки «Копировать», «Закрыть»): сюда можно заглянуть и взять JSON (`ta.value`, он парсится как обычный JSON, `className`, `data`, `redactor: "4.4"`, `virtualHeight`).
- Живая модель `App.page.development` **не обновляется сразу** после добавления секции (в ней ещё нет нового подвала, статус «Не сохранено»): для чтения JSON пользуйся «Экспортом».
- «Импорт по номеру» — гл. 40; «Экспорт по номеру» исключён из скилла по решению пользователя.

### Рабочий порядок, когда клиент просит шаблоны
1. Уточни у клиента, какие блоки нужны (шапка, обложка, цены, отзывы, подвал…), и подбери семейства из таблицы.
2. В редакторе «Добавить секцию» → семейство → плитка нужного номера (варианты подбираются на глаз по галерее; клиент может назвать номер).
3. Замени тексты, картинки и ссылки, проверь формы и кнопки, цвета страницы.
4. Не подменяй готовые шаблоны своими: пользователь просил именно шаблоны.

### Не проверено **[?]**
Импорт/вставка JSON шаблона на другой странице; «Библиотека компонентов» по номеру; как шаблон подстраивается под глобальные цвета и шрифты страницы; адаптивность шаблонов; тонкости каждого из 744 вариантов (их содержимое смотри в галерее).


## 27. Секции «Всплывающее окно» (`modals`) и «Прелоадер» (`preloader`)

Проверено 11 ноября 2026 в редакторе и на опубликованной странице `/zero` (секции добавлены, проверены на сайте, затем удалены, страница опубликована заново). Не путать с окном кнопки (`WidgetButton.data.modal`, раздел «HTML-вид окон кнопки»): здесь окно — отдельная секция страницы со своим условием показа.

### Всплывающее окно (`SectionModal`)
**Как добавить.** «Добавить секцию» → «Всплывающее окно» → галерея вариантов (`modals1…modals9`: формы с таймером, «Оставьте заявку», «Внимание!» и т. д.) → клик по плитке. В странице секция выглядит как **узкая полоса**: «Окно откроется, когда посетитель [условие] [Открыть окно]», подпись панели «Всплывающее окно»; меню ⧉ как у других секций, но без «Конвертировать в Зеро-блок».

**Условие показа** (клик по подчёркнутому тексту → список). 20 вариантов (значения `appear.vals.trigger` — из локализации редактора, проверено 12.11.2026, см. таблицу ниже): «зайдет на страницу», «захочет уйти», «пробудет на странице» 10 с / 30 с / 1 / 2 / 3 / 4 мин, «прокрутит страницу к этому месту», «вернется к этому месту при прокрутке» (и «дважды»), «прокрутит страницу до самого конца», «вернется на сайт в течение» часа / суток / недели / месяца «после заявки». Два флажка: **«Показывать это окно посетителю только один раз»** и **«Не показывать это окно после заполнения формы»**. Значения в JSON: `data.appear.vals = {"trigger": "visit", "conversionlimit": false, "once": false}` (`visit` = «зайдет на страницу»; внутренние имена остальных условий не снимались **[?]**). Список обрезается окном: пункты нажимаются кликом по тексту, закрыть список без выбора Escape не удаётся — выбери текущее значение.

**Содержимое окна.** Кнопка «Открыть окно» открывает окно в режиме редактирования (внутри обычные виджеты — тексты, картинки, формы). Сверху плашка **«Настройки окна»** с вкладками:
- **«Появление»:** «Ширина» 10–1200 px (по умолчанию 644, «для всех устройств»), «Длительность анимации» 100–1000 мс (300), «Цвет затемнения» (rgb(0,0,0)), «Непрозрачность» 0–100 % (50);
- **«Ссылка»:** поле **«ID (для ссылки)»**; подсказка: окно можно открывать **сразу после загрузки** по адресу `https://сайт/#modal-ID` и **кликом по ссылке из текста** `#modal-ID`; ID — только цифры и маленькие латинские буквы. **Значение записывается только после Enter** (при уходе фокуса не сохраняется), хранится в `data.modal.settings.vals.id`;
- **«Внешний вид»:** «Выбрать дизайн», «Цвет фона 1», «Цвет фона 2», «Цвет кнопки закрытия» (чёрный на белом / белый на чёрном), «Скругление обводки» 0–25, «Размер тени» 0–50, кнопка «Исходный код» (HTML-компонент окна).
Закрыть режим редактирования — крестик в круге справа вверху окна.

**JSON** (11 КБ для варианта «Внимание!»): `className: "SectionModal"`, `data`: `datamix {sectioncommon}`, `common`, `appear`, `modal`.
```json
{"className": "SectionModal",
 "data": {"appear": {"handlers": "appear", "vals": {"trigger": "visit", "conversionlimit": false, "once": false}},
          "modal": {"datamix": {"modal": "4.4", "metahtml": "4.4"},
                    "settings": {"handlers": "modal", "vals": {"width_x_all": 644, "backColor": {…}, "id": "promo", "name": "HTML-компонент",
                                 "html": "<div cr-modal-root class=\"modal4-root\">…<cr-embed name=\"container1\" colorside=\"bgcolor1.colorside()\">…</div>",
                                 "css": "…", "embeds": [{"name": "container1", "type": "cont"}, {"name": "container2", "type": "cont"}],
                                 "variables": [{"macros": "bgcolor1", "type": "color"}, {"macros": "closecolor", "type": "btngroup", "values": {"black": "…", "white": "…"}}, {"macros": "radius", "type": "number"}, {"macros": "shadow", "type": "number"}]}},
                    "embeds": {"container1": {…}, "container2": {…}}, "templates": {"text": …, "icon": …, "image": …}}},
 "virtualHeight": {"lg": 56, "md": 500, "sm": 500, "xs": 500}}
```
То есть окно секции — **тот же HTML-компонент с `cr-modal-root`, `cr-modal-close` и слотами `cr-embed`** (как в главе про окна кнопки), плюс `appear` с условием. Содержимое слотов (`container1`, `container2`) — обычные виджеты (в варианте «Внимание!»: `WidgetText ×3`, `WidgetBlank ×3`, `WidgetMaxWidth`).

**На сайте** (проверено):
- Разметка: `<div class="node … section-modal section" data-trigger="visit" data-conversionlimit="false" data-once="false"><div class="modal nocolors cssNN" data-name="modal" data-type="modal" data-duration="300" data-id="promo">…</div></div>`; содержимое окна в HTML страницы не лежит и подгружается при показе.
- Условие «зайдет на страницу»: окно **открывается сразу при загрузке**; закрывается крестиком.
- **Клик по обычной ссылке `<a href="#modal-promo">` открывает окно** (внутри `.modal4-root` получает класс `is-active`). **Простая смена `location.hash` на открытой странице окно не открывает.**
**Значения `trigger`** (ключ → текст в списке):

| Ключ | Окно откроется, когда посетитель… |
| --- | --- |
| `visit` | зайдет на страницу |
| `leave` | захочет уйти |
| `visit_10sec`, `visit_30sec` | пробудет на странице 10 / 30 секунд |
| `visit_1min`, `visit_2min`, `visit_3min`, `visit_4min` | пробудет на странице 1–4 минуты |
| `scroll` | прокрутит страницу к этому месту |
| `scroll_back` / `scroll_back_twice` | вернется к этому месту при прокрутке (один раз / дважды) |
| `scroll_end` | прокрутит страницу до самого конца |
| `form_fail_twice` | неудачно заполнит форму 2 раза |
| `modal_twice` | откроет и закроет окно дважды |
| `return_30min` / `return_day` / `return_week` | зайдет на сайт 2-й раз за 30 минут / 2-й раз за сутки / 3-й раз за неделю |
| `leadback_hour` / `leadback_day` / `leadback_week` / `leadback_month` | вернется на сайт в течение часа / суток / недели / месяца после заявки |

Список полный: в нём 20 ключей (5 из них — `form_fail_twice`, `modal_twice`, `return_30min`, `return_day`, `return_week` — раньше не были описаны). Остальное окно настраивается так же. Для автоматической сборки достаточно записать нужный ключ в `data.appear.vals.trigger`.

**Как условия работают на сайте** (проверено 12.11.2026 на `/zero`: окно с `visit_10sec` + «один раз», публикация, затем тест и откат; остальное — по коду `/assets/4.4/nodes.js`):
- **`visit_10sec` — на сайте проверено:** окно открылось ровно на 10-й секунде (`.modal4-root` получил `is-active`). Таймеры `visit_*` — `setTimeout` 10 / 30 / 60 / 120 / 180 / 240 с.
- **«Показывать только один раз» (`once: true`) — проверено:** после перезагрузки окно за 15 с не открылось. Отметка хранится в `creatium.store` под ключом `is_triggered_<id>` (ставится при первом показе).
- **«Не показывать после заполнения формы» (`conversionlimit: true`)** — по коду: окно не показывается, если в `creatium.store` стоит `is_converted` (ставится после успешной отправки формы).
- **`leadback_*`** — по коду: окно показывается **только** после заявки (`is_converted`) и если с неё прошло меньше часа / суток / недели / месяца (`user_visit.last − user_visit.lead`).
- **`return_30min` / `return_day` / `return_week`** — по коду: `user_visit` хранит `first`, `last`, `count`, `lead`; окно показывается, когда это 2-й визит и с первого прошло < 30 мин / < 1 дня, либо 3-й визит и < 7 дней.
- **`leave`** — событие `mouseleave` на `document` (курсор ушёл из окна браузера).
- **`scroll`** — когда верх секции с окном поднялся выше середины экрана; **`scroll_back`** — вернулся к этому месту после того, как секция уже ушла вверх; **`scroll_back_twice`** — то же дважды; **`scroll_end`** — `innerHeight + scrollY ≥ document.body.offsetHeight`. Для `scroll`-условий окно ставят **ниже/в нужном месте списка секций**: позиция полосы окна на странице — это «место».
- **`modal_twice`** — по коду: событие `modal-hide` у **не секционных** окон (окна кнопок) дважды; окно-секция его не считает.
- `form_fail_twice` — две неудачные отправки формы (по названию; код не разбирали **[?]**).
- В скрипте счётчик визитов `user_visit` ведётся на каждом заходе для всех страниц сайта, пока на странице есть хотя бы одно `.section-modal`.

- Не проверено **[?]**: на сайте руками — `leave`, `scroll_*`, `return_*`, `leadback_*`, `conversionlimit`, `modal_twice`, `form_fail_twice` (логика — из кода, выше), открытие окна по кнопке/действию, поведение на мобильных.

### Прелоадер (`SectionPreloader`)
**Как добавить.** «Добавить секцию» → «Прелоадер» → единственный вариант (плитка с крутилкой, `preloader1`) → клик. Секция добавляется как синий блок с крутилкой, панель «Прелоадер», «Настройки секции», «Мультилендинг».
- **Настройки** — только обычные настройки секции: «Фон» (по умолчанию градиент на глобальных цветах), «Границы», «Отступы», «Эффекты», «Параметры» (ID секции — якорь, классы, фиксация при прокрутке, «Растянуть по ширине/высоте экрана», «Исключить из индексации»), «Видимость». Своих настроек поведения (длительность, «один раз») **нет**.
- **JSON** (16 КБ): `className: "SectionPreloader"`, `data: {datamix, style, common, cont}`; `style.vals`: `bgType: "gradient"`, `bgGradientColor1/2` (глобальные цвета), `padTop_x_all`/`padBottom_x_all` = 50; в `cont` — `WidgetMetaHtml` «Спинер» (`<div class="lds-roller">` из 8 `<div>`, CSS 1,5 КБ, переменная цвета `color`) и `WidgetImagedText` (поле для надписи); `virtualHeight.lg` ≈ 205.
- **На сайте** (проверено): `<div class="node section-preloader section cssNN">` внутри `.area-wrapper`; `position: fixed`, перекрывает экран, **место в списке секций не важно** (в тесте добавлена в конец страницы). После загрузки получает класс `preloader-fading`, затем `display: none`, `opacity: 0`.
- **Код прелоадера** (`/assets/4.4/nodes.js`, 12.11.2026): `creatium.init.global(function(){ var t = $(".section-preloader").addClass("preloader-fading"); setTimeout(function(){ t.hide() }, 300) })`. Значит: прелоадер скрывается **при инициализации скриптов страницы** (глобальный `creatium.init`), а не по `window.onload`; **минимальной длительности нет**, затухание 300 мс, затем `display: none`. Селектор `.section-preloader` берёт **все** прелоадеры страницы — несколько штук исчезают одновременно. Своего «ждать картинки» нет: если нужна задержка, делай её своим кодом **[?]**.

### Нюансы редактора
- Секции этих типов удаляются крестиком на панели секции **без диалога**; добавление можно откатить кнопкой «отменить».
- Секции `modals`/`preloader` — типы секций из панели «Добавить секцию» (в главе 26 они указаны в списке ключей `Sources.sections`: `modals` 9 вариантов, `preloader` 1).


## 28. Карточка товара: «Не добавлять изображение в корзину», цена-текст, заказ с `/cart`

Проверено 11.11.2026 на тестовой странице «Зероблок» (2168633), сайт 524811 (кабинет → редактор → публикация → сайт).

- **Флажок «Не добавлять изображение в корзину»** (`image_ignore`): в `localStorage.cart` поле «Изображение товара» получает `value: false` (вместо URL). На `/cart` картинки в строке нет, остальное (название, цена, количество) как обычно.
- **Цена-текст.** Если в поле «Цена товара» стоит обычный текст «от 200 ₽» (не переменная), в `localStorage.cart` она лежит строкой `"от 200 ₽"`; на `/cart` строка цены и «Итого» показываются **текстом** «от 200 ₽», суммы не считаются. Перед записью поле надо стереть (иначе старое значение остаётся).
- **Вернуть привязку цены к таблице:** очистить поле → «{x}» → Источник данных = таблица, Переменная = «Цена товара» (по умолчанию подставляется `Title`, его надо сменить). В поле снова появляется «чип» с числом.
- **В заявке** (`/order/<id>`, блок «Содержание заказа») цена-текст превращается в число: «Сумма: 200 USD», «Итоговая сумма: 200 USD». Из текста берётся число, валюта — по настройке сайта (здесь USD), символ ₽ теряется.
- **Форма на `/cart` (шаблон «Корзина»)**: оба поля, «Имя» и «Email», имеют `type="email"`. Имя вида «Тест» отклоняется ошибкой «Поле «Имя» должно содержать ваш настоящий e-mail адрес». В шаблоне это стоит поправить (поле «Имя» → обычный текст) в редакторе страницы `/cart`.
- После отправки происходит переход на `/thankyou`; в заявке виджет «Форма», поля «Имя», «Email», «Содержание заказа», IP и лог сценариев.
- **Побочный эффект:** отправка заявки запускает все подходящие сценарии сайта (в тесте — «Отправка заявки в «ВКонтакте Hermes» (VK)» — «Успешно»). Перед тестовой отправкой проверять «Интеграции и уведомления» → «Сценарии».

## 29. Мультилендинг: все четыре условия (проверено на сайте)

Проверено 11.11.2026 на «Зероблок» (2168633): параметр `ml`, вариант страницы `promo`, у секции «Каталог» вариант «Промо» (заголовок «Каталог ПРОМО»), в «Условиях» секции выбран «Промо». Условие меняется в «Страница → Мультилендинг» (`<select>`: `full` / `part` / `begin` / `end`), после смены нужна **публикация**; секция сама обновляет текст условия («равняется», «заканчивается на» и т. д.).

| Условие | `?ml=promo` | `?ml=promo-x` | `?ml=x-promo` | `?ml=my-promo-2` | `?ml=PROMO` / `Promo` |
|---|---|---|---|---|---|
| Равняется (`full`) | вариант | база | база | база | вариант |
| Содержит (`part`) | вариант | вариант | вариант | вариант | — |
| Начинается на (`begin`) | вариант | вариант | база | база | вариант |
| Заканчивается на (`end`) | вариант | база | вариант | база | — |

- **Регистр не учитывается** (`PROMO`, `Promo` дают тот же результат, что `promo`).
- Подпись в UI «Начинается на» / «Заканчивается на» соответствует поведению.
- Варианты секции и страницы удаляются крестиком без подтверждения; после удаления `?ml=promo` снова показывает базу.
- Порядок настройки на пустой странице: Страница → Мультилендинг (параметр, условие, «Добавить вариант» → имя → ✔) → выделить секцию → «Мультилендинг» → «Добавить вариант секции» (имя) → клик по имени (режим варианта, всё зелёное) → правка → «Условия мультилендинга» → «Показывать вариант» (выбор через `<select>`, значения — id вариантов) → публикация.

## 30. Язык страницы: список и что меняется

Проверено 11.11.2026 (Страница → «Язык», подпись: «Эта настройка меняет язык в счётчиках и системных всплывающих сообщениях»). В списке 20 языков: Русский, Английский, Португальский (Бразилия), Испанский, Китайский упрощенный, Немецкий, Итальянский, Французский, Польский, Латышский, Болгарский, Чешский, Иврит, Греческий, Грузинский, Румынский, Казахский, Украинский, Киргизский, Узбекский. Список кастомный (не `<select>`): выбирается кликом по элементу, внизу есть прокрутка.
- **Украинский → `window.creatium.lang = "uk"`** (русский — `ru`). Тег `<html>` при этом **без атрибута `lang`**, поэтому для поисковиков язык страницы так не задаётся.
- **Системное окно корзины** переводится: вместо «Добавлено в корзину!» — «Додано до кошику!» (проверено на сайте). Тексты счётчиков и сообщений формы относятся к тому же словарю.
- После проверки язык возвращён на «Русский» и страница опубликована.

## 31. Что настраивается не в редакторе, а в кабинете (закрытые вопросы)

- **Баннер cookie** (`window.creatium.cookies = {alert, message}`) настраивается **в кабинете**: Настройки сайта → «Сообщение об использовании Cookies» (`/<site>/settings/cookies-message`, поля `Site[show_cookies_usage_message]` и `Site[cookies_usage_message]`). В редакторе страницы поля нет; в разметке текста нет, он в JS (кириллица в `\uXXXX`). Подробности — скилл кабинета, `references/site-settings.md`.
- **SEO и Open Graph страницы** (`specific_title`, `meta_description`, `meta_keywords`, `canonical`, `og_*`) тоже **в кабинете**: Страницы → «Настройки» → вкладки «SEO» и «Социальные сети» (`references/page-seo.md` кабинетного скилла). Работает без перепубликации.
- **Шаблонная страница «Кошелек» → 404** — не баг: у `hermes-test` стоит фильтр `price_item higher than 150`, а цена «Кошелька» 100. Параметр адреса задаётся в «Подключить к таблице» → «Параметр адресной строки» (`url_param`, у нас `model`), при включённом ЧПУ адрес строится из колонки «Адрес страницы» (`column_match.path`). Подробно — `references/template-pages.md` кабинетного скилла.

## 32. Секции «Секция-слайдер», «Секция-карта», «Сторисы», «Панели страницы»

Проверено 11.11.2026 на «Зероблок» (2168633): добавлены в «Добавить секцию», настройки прочитаны, JSON снят через ⧉ → «Экспорт» (окно с `<textarea>`; JSON из него читается скриптом), страница опубликована, разметка на сайте проверена. Тестовые секции после проверки удалены.

### Секция-слайдер (`SectionSlider`)
- Плитка «Секция-слайдер» → 2 варианта (светлый и синий). Добавляется секция с 3 слайдами, на панели: «Настройки секции», **«Настройки слайдера»**, **«Фон слайда»**, «Мультилендинг».
- **Настройки слайдера → «Слайдер»:** список слайдов (имя, ✥ переместить, ⧉ дублировать, ✖ удалить, «Добавить»); флажки «Плавное перелистывание влево и вправо» (вкл.), «Зациклить слайды», «Пролистывать слайды жестами», «Автоматическое переключение слайдов». **«Внешний вид»:** «Показывать стрелки», «Цвет стрелок» (по умолчанию «Контрастный»), «Размер стрелок» (5–20, по умолчанию 6), «Толщина» (1–5), «Отступ» (0–40, 40), «Показывать точки», «Цвет активной точки», «Размер точек» (10–40), «Отступ точек» (0–100, 25).
- **JSON** (≈25 КБ): `className: "SectionSlider"`; `data.settings.vals` — HTML-виджет «HTML виджет» с `variables` (`btnshow`, `btncolor`, `btnlength`, `btnwidth`, `btnmargin`, `dotshow`, `dotcolor`, `dotsize`, `dotmargin`), `slides: [{name:"Слайд 1"}, …]`, `pause: 5000`, `animated: true`; `data.slides[i] = {cont, label, icon}` (в `cont` лежит `WidgetSlide` со своим фоном), `data.current` — номер активного слайда, `data.template` — шаблон нового слайда (`cont`, `label`, `icon`).
- **На сайте:** `<div class="node section-slider cr-section-slider section cssNN">`, внутри классы `s-slider1-*`, подключён swiper.

### Секция-карта
Отдельного класса секции нет: плитка «Секция-карта» вставляет готовый вариант **обычной секции с блоками** (`SectionElements`): заголовок, телефон, e-mail, иконка и виджет **`WidgetMap`**. Плиток 6+ (контакты на карте, тёмная, «Мы находимся», «Офис компании» и др.).
- **`WidgetMap`:** `data.settings.vals = {yandex:{center:[55.76…,37.64…], point:[55.76,37.64], zoom:16, type:"yandex#map"}, google:{center, point, zoom:16, type:"roadmap"}}`, `data.height = 310`. Карта строится по координатам (центр, метка, масштаб) в двух провайдерах сразу.
- **На сайте:** `<div class="node widget-map cr-map widget cssNN">`, сама секция — `section-elements`.

### Сторисы (`SectionStoriesSlider`)
- Плитка «Сторисы» → 1 вариант: тёмная секция с вертикальным окном (360×520), в шапке «Стори 1 из 1», «5 секунд» (длительность кадра), «Фон», ⚙ (настройки стори); стрелки слева/справа. На панели: «Настройки секции», **«Настройки групп»**, «Мультилендинг».
- **Настройки групп:** «Группы» (список групп, у каждой имя, ✥, ⧉, ✖; «Добавить»), «Ширина слайдов» (200–1000, по умолчанию 360), «Высота слайдов» (200–1000, 520); **«Внешний вид»:** «Размер стрелок» (20–60, 40), «Отступ стрелок» (0–40, 10), «Размер полосок» (2–40, 8), «Показывать круглые картинки», «Показывать текстовые метки».
- **JSON** (≈40 КБ): `className: "SectionStoriesSlider"`, внутри `WidgetStoriesPage` (одна стори = страница); `data.settings.vals`: HTML-компонент («HTML-компонент») с переменными, `slides: [{name:"Группа 1"}]`, `width: "360"`, `height: "520"`.
- **На сайте:** `<div class="node section-stories-slider section cssNN" data-size='{"width":360,"height":520}'>`.

### Панели страницы (`SectionLayout`)
- Плитка «Панели страницы» → 1 вариант: синяя левая панель («Ваш логотип», «Левая панелька сверху», «Левая панелька снизу») и верхняя панель; подпись «содержимое страницы будет помещено рядом с панелями и опубликовано».
- **Настройки панелей → «Главные»:** флажки «Верхняя панель» и «Левая панель», «Высота верхней панели» (10–500, 70), «Ширина левой панели» (10–500, 354). **«Внешний вид»:** «Отступы» (0–40, 10), «Цвет левой панели» (глобальный), «Цвет верхней панели» (`rgb(255,255,255)`), «Цвет под логотипом».
- **JSON** (≈12 КБ): `className: "SectionLayout"`, в `embeds` слоты `top1`, `top2`, `left1`, `left2` (виджеты `WidgetText`); HTML-компонент с `_top_height`/`_left_width` и мобильным переключателем (`cr-layout-left-toggle`).
- **На сайте:** `<div class="node section-layout section cssNN" data-fixation="{}">`, внутри `.layout-root`, `.layout-top`, `.layout-left`, `.layout-left-toggle` (кнопка-гамбургер).

## 33. Каталог виджетов редактора (`Sources.widgets`)

Проверено 11.11.2026 в редакторе: `window.Sources.widgets` — объект из **232 готовых виджетов** (ключ → шаблон `{uid, className, data, multilandings, variants, virtualHeight, redactor}`), из него берутся плитки верхней панели. Рядом лежат `Sources.sections`, `layers`, `illustrations`, `icons`. Это самый быстрый способ узнать `className`, настройки и слоты виджета без ручного вставления: `Object.keys(Sources.widgets)`, `Sources.widgets.<ключ>.data.settings.vals`. **Тест на сайте для этих виджетов в этой главе не делался** (кроме корзины, гл. 28).

| Семейство (ключ без номера × вариантов) | `className` |
|---|---|
| `block` ×6, `elements`, `grid-*` ×12 (+ `decoration5`, разбор в гл. 17), `padding` ×3, `maxwidth` ×2, `spacer`, `mirror` | `WidgetElement`, `WidgetElements`, `WidgetGrid`, `WidgetBlank`, `WidgetMaxWidth`, `WidgetSpacer`, `WidgetMirror` |
| `h` ×4, `h3_`, `p` ×2, `quote` ×2, `markdown`, `oldprice` ×2, `badge` | `WidgetText`, `WidgetMarkdown`, `WidgetMetaHtml` |
| `btnlink` ×3, `btnwindow` ×9, `btn__modal` ×6, `btnimg`, `cartbtn` ×6, `videobtn` ×8 | `WidgetButton`, `WidgetVideoButton` |
| `cartlist`, `itemamount`, `itemimg`, `itemname`, `itemprice`, `itemremove`, `itemtotal` | `WidgetCartList`, `WidgetCartAmount`, `WidgetCartImage`, `WidgetCartName`, `WidgetCartPrice`, `WidgetCartRemove`, `WidgetCartTotal` |
| `countdown` ×14, `increasing` | `WidgetCountdown`, `WidgetIncreasingDigits` |
| `compare` (в панели «Сравнение») | `WidgetBeforeAfter` («до/после») |
| `hover` | `WidgetHover` |
| `decoration` ×6 | `WidgetMetaHtml` / `WidgetGrid` |
| `gmaps`, `ymaps` | `WidgetMap` (оба варианта — один класс, разные провайдеры) |
| `breadcrumbs`, `pagination`, `hamburger` | `WidgetBreadcrumbs`, `WidgetPagination`, `WidgetHamburger` |
| `slider` ×8, `imgslider-` ×2, `gallery`, `tabs` ×11, `spoiler` ×3, `menu` ×8 | `WidgetSlider`, `WidgetSliderGallery`, `WidgetGallery`, `WidgetTabs`, `WidgetSpoiler`, `WidgetMenu` |
| `newform1-` ×6, `newform2-` ×6 | `WidgetForm2` |
| Поля формы (`field*`, 21 ключ): `fieldname`, `fieldemail`, `fieldphone`, `fieldtext`, `fieldtextarea`, `fieldnumber`, `fieldselect`, `fieldslider`, `fieldfile`, `fieldhidden`, `fieldcheckbox`, `fieldcheckboxlist`, `fieldcheckboxvisual`, `fieldradiolist`, `fieldradiovisual`, `fieldprivacycheckbox`, `fieldprivacytext`, `fieldprivacybtn`, `fieldresult`, `fieldcont`, `fieldtemplate` | `WidgetField` |
| `image`, `image-bg`, `image-fx-` ×3, `image-round`, `iconcat`, `iconpng`, `iconsvg` ×4, `imaged` ×6, `line` ×9, `list-img-` ×7, `list-simple-` ×4, `number` ×2 | `WidgetImage`, `WidgetIcon`, `WidgetImagedText`, `WidgetLine`, `WidgetList`, `WidgetElementNumber` |
| `share` ×4, `socials` ×4, `fb`, `vk`, `slideshare`, `notion`, `video`, `stories`, `zero`, `html`, `code`, `metahtml`, `defer` | `WidgetSocial`, `WidgetSocials`, `WidgetCommentsFb`, `WidgetCommentsVk`, `WidgetSlideShare`, `WidgetNotion`, `WidgetVideo`, `WidgetStoriesPanel`, `WidgetZero`, `WidgetHtml`, `WidgetCode`, `WidgetMetaHtml`, `WidgetDefer` |

### Таймер (`WidgetCountdown`, `countdown1…14`)
- **Настройки на панели** (`variables`): «Размер» (`size`: Огромный `huge` / Большой `big` / Средний `medium` / Маленький `small`, по умолчанию `small`), «Положение» (`align`), «Режим» (`mode`: `dh` «Дни и часы», `dhm` «Дни, часы и минуты», `dhms` «Дни, часы, минуты и секунды», `hms` «Часы, минуты и секунды», `ms` «Минуты и секунды»), «Цвет», «Жирные цифры» (`bold`), «Текстовые метки» (`labels`), «Шрифт»; у части вариантов (`countdown14`) только размер, положение и режим.
- **Данные таймера** (`data.settings.vals`): `type` (по умолчанию `"month"`), `full_date` `{year,month,day}` и `full_time` `{hour,minute}` (конкретная дата), `month_day`/`month_time` (каждый месяц), `week_day`/`week_time` (каждую неделю), `day_time` (каждый день), `fake_days`/`fake_time` (отсчёт «с момента первого визита»), `timezone`; действие по завершению: `action_type` (`none`…), `action_redirect_url`, `action_show_hide_element_id`, `action_message_type` / `action_message_title` / `action_message_text`.
- Не проверено **[?]**: допустимые значения `type` и `action_type` (кроме `month` и `none`), как ведут себя `fake_*` на сайте.

### Поля формы (`WidgetField`)
У всех `field*` одинаковый набор настроек: `type`, `text` (подпись), `hidename`, `list`, `visual_width`, `visual_height`, `required`, плюс слоты `cont`; `data`: `datamix, style, settings, state, embeds, templates, value, cont`. Отличаются значением `type` и наполнением `list`. Подпись в заявке берётся из `text`. Как они ведут себя в `WidgetForm2` на сайте — **[?]**, не проверялось.

## 34. Проверка виджетов каталога на сайте (импорт готовой секции)

Проверено 11.11.2026 на «Зероблок» (2168633). **Приём, как проверить много виджетов за одну публикацию:** в редакторе добавить «Пустую секцию» (`SectionClear`, `data.cont.sources: []`), в консоли собрать JSON секции из `Sources.widgets` (глубокая копия, **новый `uid` у секции и у каждого виджета**), открыть ⧉ → «Импорт», вставить JSON в `<textarea>` через нативный setter + события `input`/`change`, нажать «Сохранить». Секция (≈290 КБ из 16 виджетов) импортируется и рисуется сразу; дальше «Опубликовать». Окно импорта заменяет содержимое выбранной секции. Тестовая секция потом удалена и страница переопубликована.

Результат на сайте (все 16 виджетов отрисовались, класс `node widget-…`):
| Виджет | Класс на сайте | Что видно / проверено |
|---|---|---|
| Таймер `countdown1`, `5`, `14` | `widget-countdown cr-countdown` (внутри `cr-countdown-root`) | **Идёт**: при настройках по умолчанию (`type: "month"`, `month_day: 15`) 11 ноября показывал «04 дня 17 часов…» — до ближайшего 15-го числа; секунды тикают. У `countdown1` цифры анимируются «лентой» 00…59. У `countdown14` виден только каркас с подписями |
| Ховер `hover` | `widget-hover` | Текст-заготовка «Ховер показывает содержимое по наведению курсора.» |
| Декорации `decoration1`, `4` | `widget-metahtml` / `widget-element` | Декоративные блоки, обычные слои |
| Сравнение `compare` | `widget-before-after` | Две картинки (`img` ×2), ползунок не `<input>` — управляется скриптом |
| Хлебные крошки `breadcrumbs` | `widget-breadcrumbs` | «Главная страница › Зероблок» (название главной и название текущей страницы, у первой ссылка `/`) |
| Пагинация `pagination` | `widget-pagination` | Заготовка «Поместите пагинацию внутрь набора блоков» — работает только внутри набора блоков, привязанного к таблице |
| Markdown `markdown` | `widget-markdown` | Текст по умолчанию пустой |
| Нарастающие цифры `increasing` | `widget-increasingdigits` | «0 клиентов» до прокрутки (считает от 0) |
| Слайдер-галерея `imgslider1-1` | `widget-slider-gallery` | |
| Кнопка видео `videobtn1` | `widget-video-button` | |
| Карты `gmaps`, `ymaps` | `widget-map cr-map` | **`<iframe>` нет** — карта строится скриптом по координатам (скрипты API подгружаются отдельно) |
- Ключи каталога с цифрой на конце нужно перечислять точно (`imgslider1-1`, но `hover`, `compare`, `increasing` без номера); `hover1`, `oldprice1` **не существуют** (поиск в `Sources.widgets` вернёт `undefined`).

## 35. Поля формы по отдельности (проверено на сайте)

Проверено 11.11.2026 на «Зероблок»: в `WidgetForm2` (`newform1-1`, слайд `data.slides[0].cont.sources`: `WidgetText` «Заявка», `WidgetField` name, `WidgetField` email, `WidgetButton`) перед кнопкой добавлены 8 полей из каталога (импорт секции, приём из гл. 34). Форма отрисовалась в редакторе и на сайте.

| Поле (ключ каталога) | Что на сайте |
|---|---|
| `fieldname`, `fieldtext` | `<input type="text">` |
| `fieldemail` | `<input type="email">` (в редакторе справа значок автозаполнения) |
| `fieldslider` («Ползунок») | текстовый `<input>` с ползунком **0–100** и подсказкой значения |
| `fieldselect` («Выпадающий список») | `<select>` |
| `fieldfile` («Файл») | `<input type="file" name="ImageUploadForm[image]">`, надпись «Прикрепить файл…» |
| `fieldhidden` («Скрытое поле») | `<input type="hidden">`; **в редакторе показано полупрозрачным**, на сайте не видно |
| `fieldcheckboxvisual`, `fieldradiovisual` («С картинками») | 3 `<input type="checkbox">` с картинками-плитками (у радио-варианта в разметке тоже `checkbox`) |
| `fieldprivacycheckbox` | один `<input type="checkbox">` с текстом «Даю согласие на обработку персональных данных…» |
| `fieldnumber` | `<input type="number">` |

- Все поля — класс `widget-field`; форма — один `<form>` (`widget-form2`).
- **Как собрать форму из каталога:** взять `Sources.widgets['newform1-1']`, вставить поля в `data.slides[0].cont.sources` перед `WidgetButton`, дать каждому новый `uid`, импортировать секцию. **Для импорта нужен конверт настоящей секции** (взять из ⧉ → «Экспорт» любой секции и заменить `data.cont.sources`); самодельный минимальный JSON секции вешает окно «Загружаем компонент…» (страницу пришлось перезагрузить, несохранённое пропадает).
- Не проверялось **[?]**: отправка этой формы с файлом и ползунком в заявки, значения скрытого поля, обязательность (`required`).

## 36. Меню 2–8, кнопки видео, слайдеры, «Сервисы» (проверено на сайте)

Проверено 11.11.2026 импортом секции из `Sources.widgets` (приём — гл. 34–35; секция ≈870 КБ импортируется за ~8 с). Тестовая секция удалена, страница переопубликована.
- **Меню (`menu1…8`, `WidgetMenu`)**: каждый вариант — **≈266 КБ** шаблона (включая слоты и стили мобильного меню; поэтому импорт большого числа меню тяжёлый). На сайте `widget-menu`, пункты — обычные `<a>` с заготовкой `href="http://"`, подписи «Ссылка 1/2/3». Варианты 2 и 8 отличаются оформлением: простой ряд ссылок и ряд «таблеток» с обводкой.
- **Кнопки видео (`videobtn1…8`, `WidgetVideoButton`)**: на сайте `widget-video-button`; варианты — круглая кнопка «play», кнопка с подписью «СМОТРЕТЬ ВИДЕО», карточка с превью и «play». Ссылка на видео задаётся в настройках кнопки.
- **Слайдер-галерея (`imgslider1-1`, `imgslider1-2`, `WidgetSliderGallery`)**: на сайте `widget-slider-gallery … lazy`, картинки через `img2.creatium.app/...jpg#{"size":[1600,900],"quality":8}`.
- **Слайдеры (`slider1…8`, `WidgetSlider`)**: `widget-slider cr-slider widget lazy`, в разметке все слайды (в тесте 5 «Слайд 1…5») сразу, не `cuts`; ≈79 КБ шаблона на вариант.
- **Поделиться (`share1…4`, `WidgetSocial`) и соцсети (`socials1…4`, `WidgetSocials`)**: на сайте `widget-social`, `widget-socials`; ссылки в шаблоне — заглушки `href="#"`.
- На сайте класс `lazy` (7 элементов на тестовой странице) — это поздняя загрузка слайдеров и галерей; атрибута/слова `cuts` в HTML страницы нет (поздняя загрузка вкладок и спойлеров — гл. 23).

## 37. Готовые секции «Пошаговая форма» (квиз), «Калькулятор», «Каталог товаров», «Карточка товара»

Проверено 11.11.2026 на «Зероблок»: добавлены из «Добавить секцию» (первый вариант каждого), JSON снят через ⧉ → «Экспорт». **Готовые секции библиотеки в `Sources.sections` — `null`**, пока не выбраны: тело подгружается с сервера при клике по варианту (поэтому программно заглянуть в них нельзя). Тестовые секции удалены (✕ на панели, без подтверждения).

### Пошаговая форма / квиз (`SectionClear` + `WidgetForm2`, 2 варианта, ≈290 КБ)
- Одна форма `WidgetForm2` с **`isquiz: true`**, `sequence: "stepwise"` (по шагам), **5 слайдов** (`data.slides`, `settings.vals.slides`), `animated: true`, `skipfirst`/`skiplast: false`, `fixheight: false`. Заявка: `action: "order"`, после отправки `after: "url"` → `url` = `/thankyou`; текст `msg`, имя формы `formname`.
- Слайд 1: `WidgetText`, `WidgetLine`, `WidgetText` (вопрос), `WidgetField` типа **`radio-list`** (варианты ответа), `WidgetButton` с действием `send` («Далее»); слайд 2: `checkbox-visual`; счётчик «1 из 5» и полоса прогресса рисуются самой формой. Ответы и контакты уходят в заявку как поля формы (подпись берётся из `text` поля).
- Остальные ключи `settings.vals` формы: `scenario`, `urlauto`, `urlclean`, `dontreset`, `addhtml`, `js`, `align`, `width`.

### Калькулятор (`SectionClear` + `WidgetForm2`, 6 вариантов, ≈75 КБ)
- Форма `WidgetForm2` (`isquiz: false`, `action: "order"`, `after: "msg"`) с полями `WidgetField`: два **`slider`** (`min`/`max`/`step`: «Сумма кредита» 30 000–500 000, шаг 10 000; «Срок кредита (мес.)» 1–36, шаг 1) и два **`result`** (считаемые поля).
- **Формула** лежит в `settings.vals.formula` поля `result` и ссылается на **идентификаторы других полей** (`id`/`variable`): «Ежемесячный платеж» — `(credit + (credit * 0.117 * term) / 12) / term`, «Общая сумма выплаты» — `payment * term`; формат вывода `%result% руб.` (`format`), `typing: "string"`. Рядом у поля есть `condition`, `template`, `valueOn`/`valueOff`, `variable2`.
- Нужно менять идентификаторы или ставки — править `formula` и `id`/`variable` полей на панели каждого `WidgetField`.

### Каталог товаров (`SectionElements`, ≈17 КБ на вариант, 30 вариантов `goods`)
- Это **обычная статичная секция** (заголовок «Модельный ряд» + 3 карточки: `WidgetElement` ×3, `WidgetText` ×7, `WidgetImage` ×3). **Нет привязки к таблице, нет роли «Карточка товара», нет корзины.** Чтобы каталог работал с таблицей и корзиной, нужно вручную настроить блоки на данные (гл. 15) и «Карточку товара» в настройках блока (гл. 24).

### Карточка товара (`SectionElements`, ≈125 КБ на вариант, 15 вариантов `product`)
- Секция из `WidgetElement`, `WidgetGrid` ×3, `WidgetImage`, `WidgetText` ×6 и **трёх кнопок**: «Купить сейчас» (`action: "modal"` — открывает окно с `WidgetForm2`), «Отправить» (`send`, в форме окна) и «В корзину» (**`addtocart`**). Внутри окна `WidgetForm2` с двумя `WidgetField`.
- Привязки к таблице нет (`table` не задан), роль `role` не прописана: данные карточки (название «Canon EOS 1300D», цена «25 610 руб.», зачёркнутая «29 990 руб.») лежат в тексте секции. Чтобы кнопка «В корзину» клала в корзину нужные данные, нужен флажок «Карточка товара» в настройках блока (гл. 24).

## 38. Верхняя панель редактора: «A / B», «Помощь», предпросмотр, история

Проверено 11.11.2026 на «Зероблок» (редактор версии 4.4).
- **«A / B»**: если A/B-тест на странице не включён в кабинете, клик по кнопке выдаёт красное окно **«Ошибка — A / B тест не включен»** (кнопка «OK»). Включается в кабинете (`references/page-lifecycle.md` кабинетного скилла); работа после включения исключена из скилла по решению пользователя (12.11.2026).
- **«Помощь»**: текст «Нужна помощь? Если нет иконки чата в правом нижнем углу, попробуйте отключить AdBlock. Или напишите нам на почту: help@creatium.io», «Полезные ссылки»: «База знаний» (`https://creatium.academy/help`), «Академия Creatium» (`https://creatium.academy/`), «Версия редактора: 4.4».
- **Предпросмотр (значок глаза)**: заменяет верхнюю панель на **панель предпросмотра**: «A/B: Отключено», выпадающий список **«Мультилендинг: По умолчанию ▾»** (выбор варианта страницы для просмотра), две кнопки обновления, **5 переключателей размера** (десктоп, планшет, ноутбук, телефоны) и ✖ «закрыть» (возврат в редактор). Страница показывается как на сайте (без рамок блоков); данные таблиц подгружаются.
- **История**: стрелки ← → справа вверху (отменить/вернуть); индикатор «Сохранено»/«Не сохранено» слева от них показывает автосохранение черновика (оно срабатывает и без публикации — секции, добавленные и удалённые в тесте, в черновике остаются до удаления; на сайт попадает только «Опубликовать»).
- **Горячие клавиши** (по коду редактора, `redactor.js`, 12.11.2026): **Ctrl/Cmd + Z** — отменить, **Ctrl/Cmd + Shift + Z** и **Ctrl/Cmd + Y** — вернуть; в полях ввода (`text`, `password`, `number`, `email`, `url`, `search`) не срабатывают — там работает отмена самого поля. Других сочетаний (стрелки, Delete, копирование слоёв) в коде не найдено; в тексте работает панель форматирования Froala (Ctrl+B, I, U и др.). **Проверено руками в зеро-блоке (12.11.2026, слой «Фото», панель «Слои» показывает X/Y):** **стрелка** сдвигает выделенный слой на **1 px**, **Shift + стрелка** — на **10 px** (все четыре направления; X 620 → 621 → 631, Y 120 → 121, Shift+← → 610); **Delete** удаляет выделенный слой. Каждое нажатие — **отдельный шаг истории** (подсказка кнопки «←»: «Отмена · Переместить слой», «Отмена · Удаление компонентов»); кнопка «←» откатила три сдвига по очереди и вернула удалённый слой. Для работы клавиш слой должен быть выделен кликом на холсте.
Оговорка для агента: **Cmd/Ctrl + Z, присланные браузерной автоматизацией, не откатывают** (ни `cmd+z`, ни `ctrl+z`: значения не менялись) — обработчик в коде редактора смотрит `keyCode` 90, а синтетические нажатия его не несут. Откатывай кнопкой «←» на верхней панели (координаты ≈ 1349, 15 при ширине 1568). Реальное нажатие пользователем — по коду должно работать, но руками не проверялось **[?]**.

## 39. Эффекты: анимация при прокрутке и при наведении

Проверено 11.11.2026 в редакторе на кнопке «Подробнее» (панель виджета → значок 💧 «стиль» → вкладка **«Эффекты»**; вкладки стиля: Фон, Границы, Тень, Отступы, **Эффекты**, Параметры, Видимость). Значения сброшены, страница не менялась.
- **Две вкладки:** «При прокрутке страницы» и «По наведению курсора». В `style.vals` виджета/секции лежат ключи: `wow` (bool, «Включить анимацию при прокрутке»), `wowType` (по умолчанию `"fadeIn"`), `wowDelay` (число 0–5, «Задержка выполнения анимации», секунды); `hover` (bool), `hoverType` (по умолчанию `"hvr-grow-mini"`).
- **«При прокрутке» — 42 анимации (Animate.css):** Bounce, Flash, Pulse, RubberBand, Shake, Swing, Tada, Wobble, Jello, BounceIn, BounceInDown/Left/Right/Up, FadeIn, FadeInDown, FadeInDownBig, FadeInLeft, FadeInLeftBig, FadeInRight, FadeInRightBig, FadeInUp, FadeInUpBig, Flip, FlipInX, FlipInY, LightSpeedIn, RotateIn, RotateInDownLeft/DownRight/UpLeft/UpRight, SlideInUp/Down/Left/Right, ZoomIn, ZoomInDown/Left/Right/Up, RollIn. По умолчанию выбран FadeIn.
- **«По наведению» — 8 эффектов:** «Увеличить» (`hvr-grow-mini`), «Приподнять», «Подскочить», «Вращать», «Вращать и увеличить», «Поднять», «Искривить», «Искривить вперед». Названия классов в JSON — вида `hvr-…` (Hover.css); соответствие остальных названий и классов **[?]** не снималось.
- Кнопка «Воспроизвести» показывает анимацию прямо в панели; **в редакторе анимации не играют** (подсказка в панели: смотреть в предпросмотре или после публикации).

## 40. Из базы знаний: новогоднее оформление, Creatium Stories, «Импорт по номеру»

Источник: creatium.academy (`/help/article?name=new-years-decoration`, `/help/article?name=stories`), прочитано 11.11.2026; на сайте не проверялось.
- **Новогоднее оформление** — это **не функция редактора**, а CSS-эффект падающего снега: «Плагины» → «Свой код» → «Код перед `</head>`», вставить блок `<style>` из статьи (три слоя снежинок-картинок, анимация `snow` 20 с, `linear infinite`, ключевые кадры смещают `background-position`; есть префиксы `-moz-`/`-webkit-`/`-ms-`). Настраивается скорость (время анимации), картинки снежинок и траектория. **Селектор привязан к структуре страницы** (`body > .area-wrapper > .section > .wrapper1 > .wrapper2`), при другой вёрстке эффект может не сработать. Плагин «Свой код» — в кабинетном скилле (`references/plugins.md`).
- **Creatium Stories** — каждая сторис это полноценный зеро-блок (внутри любые элементы). Готовые заготовки в библиотеке компонентов: **секция — номер `212`**, **компонент (виджет) — номер `213`**: в ⧉ → **«Импорт по номеру»** ввести номер (после импорта компонента в настройках (гаечный ключ) выбрать положение фиксации). Группы: «Настройки групп» → «Группы» → «Добавить»; картинка группы — в левом верхнем углу, название — по клику; новая сторис — иконка ⚙ в окне группы, время показа — иконка часов, фон — иконка капли (свой у каждой сторис); навигация — стрелки или полоски. «Внешний вид»: размер и положение стрелок, толщина полосок, скрытие названий и картинок групп. Сторис масштабируются под размер окна. Явных лимитов в статье нет (уточнять в help@creatium.io).
- **«Карточка товара» внутри сторис** (по той же статье): виджет «Компонент» → блок с ролью «Карточка товара» → внутри текст (роли «Название товара», «Цена товара»), картинка («Фото товара») и кнопка с действием «Добавить в корзину» (см. гл. 24).
- **Библиотека компонентов:** меню ⧉ содержит «Экспорт по номеру», «Импорт по номеру», «Открыть библиотеку». **«Импорт по номеру»** подтягивает готовый компонент из библиотеки по номеру (проверено только по статье). «Экспорт по номеру» публикует вашу секцию/виджет в библиотеку под номером — это внешнее действие, **не запускалось [?]**.

## 41. Действия кнопки и ссылка карточки на ЧПУ

Проверено 11.11.2026 на «Зероблок» (2168633).
- **Действия кнопки** (панель кнопки → вкладка «Действие» → «Действие кнопки») — **14 значений**: «Открыть окно», «Открыть боковое меню», «Показать всплывающую панель», «Закрыть окно, меню или панель», «Прокрутить к форме», «Отправить форму или перейти к следующему шагу» (`send`), «Открыть страницу» (`link`), «Открыть страницу в новой вкладке» (`linknew`), «Добавить товар в корзину» (`addtocart`), «Выполнить Javascript», «Перейти к следующему слайду, вкладке или шагу», «Вернуться к предыдущему слайду, вкладке или шагу», «Выйти из аккаунта», «Ничего не делать». Вкладки панели кнопки: «Содержимое», «Вид», «Положение», «Действие», «Цвет» (у части вариантов ещё «Цели»). Идентификаторы в JSON известны для `send`, `addtocart`, `modal`, `link`, `linknew` (гл. 18, 37); для остальных **[?]**.
- **Ссылка карточки на ЧПУ** (гл. 24): «Ссылка» → поле «/» + переменная таблицы «ЧПУ» (`url_item`) через {x} → на сайте каждая карточка получает `href="/<ЧПУ>"`: `/sumka`, `/telefon`, `/chasy`, `/koshelek`. Переход работает, если у шаблонной страницы включён ЧПУ (гл. 25, кабинет): `/sumka`, `/telefon`, `/chasy` → 200; `/koshelek` → 404, потому что запись отсечена фильтром `price_item higher than 150` (ссылка при этом на карточке остаётся — фильтр таблицы шаблонной страницы и фильтр блока каталога независимы). Поле «Ссылка» хранит старое значение даже при снятом флажке.

## 42. Зеро-секции при другом `screenSizes` (проверено на сайте)

Проверено 11.11.2026 на «Зероблок»: в «Адаптивности» ширина `lg` изменена с 1170 на **1000**, страница опубликована, на сайте на экране 2048 px измерены ширины; затем `lg` возвращено в 1170 и страница переопубликована (контейнер снова 1140).
- **Обычные секции:** контейнер `.container` стал **970 px** (было 1140), в CSS появились `max-width: 970px`, `940px`, `720px`, `737px`. То есть ширина контента = `screenSizes.lg − 30` (в исходных настройках 1170 − 30 = 1140; для `md` и `sm` аналогично).
- **Зеро-блок (секция `section-zero`) не подстраивается:** его холст остался **1200 px** и внутри элементы шириной до 1200. Холст зеро-блока имеет свои фиксированные ширины (1200 / 960 / 720 / 320, см. раздел о зеро-блоке) и от `screenSizes` не зависит; поэтому при уменьшении `lg` зеро-блок может быть шире контента остальных секций.
- Поле `xs` (290) — наименьшая ширина контента на телефонах; на сайте на ширину зеро-холста не влияет (холст `xs` 320 px). Отдельно проверить поведение зеро-блока на реальном телефоне **[?]**.
- Вывод для работы: менять `screenSizes` стоит, только если все секции страницы обычные; страницы из зеро-блоков настраиваются своим холстом.


## 43. Правила вёрстки зеро-блока: сетка, поля, ритм, адаптив (разбор слабой модели, 12.11.2026)

Основа главы — разбор секции «Hero» на странице `2154715`, которую собрала слабая модель (DeepSeek) по скиллу: экспорт JSON, просмотр на lg / md / sm / xs. Что в ней было не так — и правила, которые это исправляют. Генератор: `z_cols()` и предупреждения `lint` в `scripts/creatium.py`.

### Что нашли в экспорте

| # | Ошибка | Данные из экспорта | Как выглядит |
| --- | --- | --- | --- |
| 1 | Композиция верстается на **960 px**, а холст lg = **1200**: все слои лежат в x = 0…960 | фото `520…960`, акцентная линия `x=0`, правый отступ 240 px, левый 0 | Цвет → `rgb(…)`; шрифт → готовый `font-family` (`'TTNorms Medium',sans-serif`); картинка → URL с хвостом `#{size,quality}` (гл. 4). Проверено на сайте 12.11.2026 |
| 2 | Нет значений для **md и sm**: у всех слоёв только `lg` и `xs` | `md/sm` пусты, холст md = 960, sm = 720 | `h_/s_/l_/a_` × `set/inc/dec/inv` + `colorside()` (гл. 7) |
| 3 | Текст вплотную к картинке: заголовок `48…518`, фото с `520` | зазор 2 px | Только на сайте; `meta_js_lazy` — запуск при доскролле; `meta_js_state` — JS-состояние только в редакторе (гл. 2) |
| 4 | Нет единой сетки: x = 48, 168, 178, 288, 298, 548, 578; ширины 110/100/232/196/320/330 | ни один шаг не повторяется | Колонки статистики стоят то через 130, то через 120 px; разделитель обрезает подпись |
| 5 | Вертикальный ритм «на глаз»: промежутки 38 / 47 / 44 / 64 px, сверху 88, снизу ~140 | y = 88, 126, 330, 452, 560 | 17 типов, таблица в гл. 4 |
| 6 | «Тень» из трёх прямоугольников `470/540/630` с разной прозрачностью | три полосы 70/90/130 px | `dynamicstring` подставляет переменные {x}; в JS — объект, `String(params.x)` (гл. 4) |
| 7 | Карточка цены: подложка 148 px, текст на `+30` слева, но сверху `+30`, снизу ~54 | карточка `552…700`, тексты `582` и `626` | Шаг всегда 1, дробных нет |
| 8 | Телефон: фото и карточка скрыты, заголовок 50 px на 264 px переносится в 3 строки, а соседний абзац оставлен на `y=298` | `xs.visible=false`, высота у заголовка не пересчитана | `cont`, `text`, `icon`, `image` (гл. 6) |
| 9 | Цифры статистики: три слоя «число» + три слоя «подпись» + два разделителя = 8 слоёв | `13…18`, `11–12` | Правка одной колонки требует 3 слоёв; удобнее группа или один текст с `<br>` |

### Правила (выполнять до расстановки координат)

1. **Холст — единица измерения.** Перед расстановкой запиши: lg 1200, md 960, sm 720, xs 320. Раскладка lg занимает **весь холст 1200** с симметричными полями — не 960 и не 1170. Поля по сетке редактора — 20 px; для воздуха вокруг контента пропусти крайние колонки (`col(1, 10)` → x = 120, ширина 960). Узкий контент центрируй (`x = (1200 − w) / 2`) или поставь `origin=("center", …)` и `x=0`.
2. **Сетка редактора через `z_cols()`** (гл. 44: lg 12 колонок по 60, желоб 40, поля 20; md 12×60, 20/10; sm 6×100, 20/10; xs 4×60, 20/10). `col = z_cols("lg")`, `x, w = col(0, 6)` — левая половина (20, 560), `col(6, 6)` — правая (620, 560). Все x и ширины берутся из `col(...)`, не «на глаз». На телефоне одна колонка на всю ширину: `z_cols("xs")(0, 4)` → x = 10, w = 300.
3. **Один шаг: 4 px** (допустимо 8 для крупных блоков). Все x, y, ширины и высоты кратны 4; тонкие линии (1–4 px) — исключение. Шкала отступов: 8 · 16 · 24 · 32 · 48 · 64 · 96. Не изобретай 38, 47 или 44.
4. **Зазоры.** Между колонками — желоб (24). Между текстом и картинкой/плашкой — не меньше 24. Внутри карточки — одинаковые поля со всех сторон (24–32), текст стоит по полям, а высота карточки = содержимое + 2 поля.
5. **Вертикальный ритм.** Сумма: верхний отступ + контент + нижний = высота холста; верхний и нижний отступы равны (±8). Расстояние между блоками — из шкалы (надзаголовок → заголовок 16, заголовок → абзац 24, абзац → кнопки 32…40, кнопки → цифры 48…64). Высоту текстового слоя считай: `строк × size × leading` (50 px × 1.05 × 3 строки = 158 px), потом клади следующий блок.
6. **Выравнивание.** У колонки общий левый край `x` (все тексты и кнопки слева — один `x`). Центрируй по оси `origin=("center","top")` с `x=0`. Связанные элементы одной строки (кнопка + кнопка, число + подпись) выравнивай по одному `y`/центру. Кнопки в ряду — одинаковой ширины и высоты.
7. **Фоны и градиенты — одним слоем.** Затемнение фото — один прямоугольник с градиентом (или «Стекло»/HTML-слой с `linear-gradient`), а не стопка полос. Полноширинные слои (фон, линия на всю высоту) — `x=0, w=1200` (на md 960, на sm 720, на xs 320, либо `origin` + растяжение).
8. **Не клади слои на границу холста,** если рядом полноширинный фон секции: линия или рамка на `x=0` будет висеть внутри фона. Либо поле, либо сам фон секции.
9. **Группы.** Всё, что двигается вместе (карточка + её тексты, число + подпись, разделители), собирай в `z_group` или в один HTML-слой; задавай координаты внутри группы от её левого верхнего угла.
10. **Три брейкпоинта обязательны.** После lg сделай md (960), sm (720, если планшеты включены) и xs (320). Для каждого слоя спроси: влезает? Если нет — `xs=dict(x, y, w)` или `hidden_on`. Слой, который шире холста брейкпоинта, — ошибка. На xs: поля 20, колонка 280, все блоки друг под другом, высота холста пересчитывается по самому нижнему слою (+ нижнее поле).
11. **Телефон по порядку чтения.** Сверху вниз: надзаголовок → заголовок → абзац → кнопки (на всю ширину 280, высота как на lg) → блоки → картинка. Заголовок на xs уменьшай (28–32 px) и пересчитывай высоту (3 строки × 32 × 1.1 ≈ 106 px), следующий слой — через шаг из шкалы.
12. **Скрываешь картинку на телефоне — скажи пользователю** в итоге; обычно лучше показать её сверху блока (`xs=dict(y=0, w=320, h=240)`), чем убирать.
13. **Проверка перед выдачей:** `python3 scripts/creatium.py lint файл.json` — предупреждения «композиция не по центру», «текст вплотную», «на md/sm/xs выходит за холст» (с учётом наследования), «не кратно 4» устраняй, а не игнорируй. Затем импорт в редактор и просмотр lg → md → sm → xs.

### Шаблон расчёта (hero, две колонки на lg)

```python
col = z_cols("lg")                      # сетка редактора: поля 20, колонка 60, желоб 40
tx, tw = col(1, 5)                      # текст:   x=120, w=460  (крайнюю колонку пропускаем — воздух слева)
ix, iw = col(7, 4)                      # фото:    x=720, w=360  (правый край 1080 = 1200 − 120)
# вертикаль (высота 760): верх 96 → надзаголовок 96, заголовок 96+16+14=126…, абзац, кнопки, цифры
z_text("…", tx, 96, tw, size=12, tracking=0.18)             # надзаголовок
z_text("…", tx, 128, tw, tag="h1", size=50, leading=1.05)   # 3 строки ≈ 158 → до 286
z_text("…", tx, 310, tw)                                     # +24
x_btn1, w_btn = tx, 256; x_btn2 = tx + 256 + 24              # две кнопки одной ширины, желоб 24
```

### Как холст работает на сайте (проверено 12.11.2026: код сайта и замеры на «Зероблок»)

**Брейкпоинт выбирается по ширине окна** (`window.innerWidth`, вместе с полосой прокрутки; функция `creatium.getScreen` в HTML страницы), а не по `screenSizes`:

| Ширина окна | Брейкпоинт | Холст | Пустые поля по бокам (окно без полосы прокрутки) |
| --- | --- | --- | --- |
| ≥ 1200 | lg | 1200 | 0 при 1200, 120 при 1440, 360 при 1920 |
| 992–1199 | md | 960 | 16…120 |
| 768–991 | sm | 720 | 24…136 |
| < 768 | xs | 320 | 0 при 320, 20 при 360, 27 при 375, 47 при 414, 223 при 767 |

- **Холст не масштабируется и не тянется.** Каждый слой лежит в своей оси (`.zero-layer-axis`) шириной ровно 1200 / 960 / 720 / 320 px с `margin: 0 auto`, то есть по центру секции. Фон секции тянется на всю ширину, слои — нет. Замеры: окно 1600 → холст 1200 с левым краем 192,5 (с полосой прокрутки 15 px); 991 → 720 (128 по бокам); **767 → 320 (216 по бокам)**; 375 → 320 (20 по бокам с полосой прокрутки).
- **Выключенные устройства.** Если в «Адаптивности» планшет выключен (`screens-xs-md-lg`), окна 768–991 получают **xs** (холст 320), а не sm (**проверено на сайте 12.11.2026**: окна 800 и 991 → `screen-xs`, высота холста xs; 992 → md; затем планшет включён обратно и страница переопубликована); при `screens-xs-sm-lg` окна 768–1199 получают sm (720). Значения `sm` при выключенном планшете не используются никогда — их можно не задавать. Полный список комбинаций — в `getScreen` (13 вариантов `screens-…`).
- **Край lg.** При окне 1200–1214 px с полосой прокрутки ширина секции меньше 1200, ось прижимается к левому краю, правые ~15 px холста обрезаются. Поэтому важный контент держи в полях ≥ 20 px (как сетка редактора), а не на `x = 0` и не у правого края 1200.
- **Узкие телефоны (< 320).** Холст 320 не сжимается: правая часть обрезается. На телефоне поля 10–20 px внутри холста — обязательны.
- **Высота** холста фиксирована на каждом брейкпоинте (`grid.<bp>.height`), слои её не растягивают: текст, который на телефоне стал выше, наедет на следующий слой. Исключение — «Растянуть по высоте экрана» (`fullheight`, гл. 44): холст и оси всех слоёв растягиваются до `window.innerHeight`, но не меньше заданной высоты; слои с началом координат «середина»/«низ» при этом смещаются вместе с центром/низом холста (**проверено на сайте**: холст 500 при окне 900 → 900, слой 120 × 120 «по центру» встал на Y = 390, слой «справа-снизу» −20/−20 — в 20 px от нижнего угла; при окне 500 высота осталась 500).
- **Ловушка `fullheight`:** на брейкпоинте, где у холста **своя высота** (`grid.md/sm/xs` с `override.height`), растяжение **не работает** — своя высота пишется в CSS с `!important`, и скрипт её не перебивает (проверено: lg и md/sm без своей высоты растянулись до 900, xs со своей высотой 500 остался 500). Для первого экрана на телефоне не задавай `xs`-высоту, если нужна высота экрана; или задай её с запасом.

### Сетка и координаты: как получить «правильную» вёрстку

1. **Сетка редактора — только подсказка.** Кнопка «Сетка» рисует колонки (lg 12 × 60, желоб 40, поля 20; md 12 × 60, 20/10; sm 6 × 100, 20/10; xs 4 × 60, 20/10, гл. 44), но слой к колонкам не прилипает и в JSON сетки нет. Координаты из колонок считает `z_cols()`.
2. **Прилипание при перетаскивании** (код редактора `PIXELS = 6`): слой прилипает, если его левый край / центр / правый край (и верх / середина / низ) оказались ближе 6 px к краю или центру холста либо к краю или центру другого видимого слоя (проверено: «Стекло», перетащенное к X ≈ 623, встало на 620 — левый край «Фото»). Если рядом ничего нет, позиция округляется до 10 px **экранных** координат; холст в редакторе часто стоит с дробным отступом (416,5 px), отсюда дробные X вроде 33,5 и 236,5. **Alt** при перетаскивании или изменении размера отключает прилипание, **Shift** двигает только по одной оси. Вывод: после перетаскивания всегда впиши точные числа в поля X/Y/Ширина.
3. **Точные значения — в полях панели «Слои»:** ввод числа + Enter; в поле работают ↑/↓ (±1) и Shift+↑/↓ (±10). Стрелки клавиатуры на выделенном слое — 1 px, Shift — 10 px (гл. 38).
4. **Начало координат решает адаптацию.** Унаследованное значение X на другом брейкпоинте отсчитывается от той же точки холста, но холст уже другой ширины:
   - слева-вверху, X = 80 → на md, sm, xs тоже 80 от левого края (правая часть широкого слоя вылезет за 960 / 720 / 320);
   - по центру, X = 0 → слой по центру на **любом** холсте без своих значений — лучший выбор для заголовков, кнопок и картинок по центру;
   - справа, X = −40 → 40 px от правого края на любом холсте (значки, угловые декорации).
   Поэтому сначала выбери начало координат по смыслу, потом ставь X/Y.
5. **Ширина в %** наследуется пропорционально: 50 % — это 600 на lg, 480 на md, 360 на sm, 160 на xs (проверено импортом и на сайте, гл. 14). `y`/`height` в % — от высоты холста текущего устройства: при разной высоте холста по брейкпоинтам слой в % сместится сам. Удобно для половин и колонок, если на всех брейкпоинтах раскладка одинакова; для телефона всё равно обычно нужна своя ширина (одна колонка 280–300 px).
6. **На всю ширину окна** (полоса, фон-картинка, линия от края до края): «Контейнер: Окно» + X = 0 + ширина 100 % (`z_rect(0, y, "100%", h, wide=True)`). Для фона всей секции лучше фон секции (гл. 44), а не слой.

### Адаптация на md / sm / xs: порядок работы

1. **Сверстай lg** на холсте 1200 по сетке (`z_cols("lg")`), с полями и началом координат по смыслу (п. 4 выше).
2. **Переключись на md (960)** — переключатель устройств вверху редактора. Всё, что не помещается, правь: в панели «Слои» включи флажок у нужного параметра (или просто начни ввод — фокус в поле сам включает флажок) и задай своё значение. Скрипт: `md=dict(x=…, w=…)`. Колонки md — `z_cols("md")`.
3. **sm (720)** — только если планшет включён в «Адаптивности»; не забывай, что xs наследует от sm, если у sm значение своё.
4. **xs (320)**: одна колонка `z_cols("xs")(0, 4)` → x = 10, w = 300 (или поля 20, w = 280); блоки друг под другом в порядке чтения; размер текста уменьшай (`size_xs`) и пересчитывай высоты; высота холста `xs` — по нижнему слою + поле. Лишнее — выключить значком устройства («Устройства» в панели слоя, в JSON `xs.visible: false`; скрипт `hidden_on=("xs",)`).
5. **Вернуть наследование** — снять флажок у параметра или очистить поле и уйти из него (пустое поле = унаследованное значение).
6. **Высота холста** на каждом устройстве — в панели «Слои» при снятом выделении (блок «Секция → Высота», только px) или перетаскиванием нижней границы холста.
7. **Проверка:** просмотр lg → md → sm → xs в редакторе, `lint` (он считает действующие значения по цепочке xs → sm → md → lg и % и предупреждает «на md выходит за холст 960px … координаты унаследованы»), затем публикация и просмотр на ширинах 1440, 1024, 800, 375.

- **Зеро-слой внутри обычной секции** (`WidgetZero`) живёт не на холсте 1200, а в контейнере секции: lg 1140, md 940, sm 720, xs = окно − 30 (гл. 14). Всё сказанное выше про поля и колонки считай от этих ширин (`z_cols(bp, widget=True)`).
- **Сетку редактора настроить нельзя:** в коде у кнопки «Сетка» только переключатель видимости (запоминается в настройках браузера, `zero-grid-visible`), колонки и поля зашиты (проверено по коду 12.11.2026).

### Что не проверено
- Поведение на реальном телефоне (iPhone с `innerWidth = 980` код сайта подменяет на `outerWidth`) **[?]**.
- Alt (без прилипания) и Shift (по одной оси) при перетаскивании — только по коду: расширение браузера не передаёт клавишу при `left_click_drag` (проверено: с Alt слой всё равно прилип к шагу 10 px).

## 44. Зеро-блок: полный обход панелей и настроек (проверено 12.11.2026)

Обход на тестовой странице «Зероблок»: добавлен пустой зеро-блок, по одному элементу каждого типа, пройдены панели секции и слоя, затем блок удалён (без публикации). Ключи и значения по умолчанию — из кода редактора (`redactor.js`), поэтому они точные; в экспорте JSON остаются только изменённые значения.

### Сетка редактора (кнопка «Сетка»)
Только подсказка на холсте, в JSON не пишется, привязки к ней нет (слой не «прилипает»). Измерено (px холста):

| Брейкпоинт | Холст | Колонок | Ширина колонки | Желоб | Поля | Шаг мелкой сетки |
| --- | --- | --- | --- | --- | --- | --- |
| lg | 1200 | 12 | 60 | 40 | 20 | 20 |
| md | 960 | 12 | 60 | 20 | 10 | 20 |
| sm | 720 | 6 | 100 | 20 | 10 | 20 |
| xs | 320 | 4 | 60 | 20 | 10 | 20 |

Колонка *i* (с 0) начинается в `поле + i·(колонка + желоб)`: lg — x = 20, 120, 220…, 1120; md — 10, 90, 170…; sm — 10, 130, 250…; xs — 10, 90, 170, 250. `z_cols()` в скилле считает именно эту сетку.

### Как элементы попадают на холст
- Меню в верхней панели (Текст, Картинки, Фигуры, Видео, Карты, Контейнер, HTML, Иллюстрации, Эффекты) открывается кликом; **клик по плитке элемент не добавляет — его нужно перетащить на холст** (`left_click_drag`).
- Перетащенный слой получает `axis.auto: false` («Ручная»), начало координат слева-вверху; **X и Y могут быть дробными** (33.5, 236.5 — от точки бросания) и **отрицательными**, если бросить за краем холста (видео: X = −226.5). Сразу после добавления проверь X/Y и поправь руками (целые числа, шаг по сетке).
- Размеры по умолчанию: текст 460 (H2), картинка 280 (высота по пропорциям файла, `sizing.proportional: true`), прямоугольник 115 × 60, видео 480 × 270, карта 300 × 150, контейнер 260, «Стекло» 280 × 120, HTML 280. Высота пустого зеро-блока **380 px**: у такого блока `data.grid` пуст (`{}`), значение 380 в JSON не пишется.
- Если выделен слой-контейнер, верхняя панель переключается на **обычную панель виджетов** (Текст, Картинки, Блоки, Колонки, Формы…): в контейнер кладут обычные виджеты. Контейнер создаётся с подсказкой-текстом (`WidgetText`) в `cont.sources[0]`. Снять выделение — клик по пустому месту холста.

### Меню элементов
| Меню | Что внутри |
| --- | --- |
| Текст | 7 пресетов: «Простой текст», «Полупрозрачный текст», «Заголовок H1», «H2», «H3», «ЗАГОЛОВОК H3» (капсом), «ЗАГОЛОВОК H4» (капсом, приглушённый) |
| Картинки | «Простая картинка» и «Иконка» (6 оформлений: цветная, стикер, линия, круг с обводкой, круг залитый, круг светлый) |
| Фигуры | «Прямоугольник» (4 вида: залитый, со скруглением, с рамкой и заливкой, только рамка) и «Вектор» (круги, секторы, треугольники, многоугольники и др.) |
| Видео | одна плитка (YouTube по умолчанию) |
| Карты | одна плитка (Яндекс, Москва) |
| Контейнер | одна плитка (текст-подсказка внутри) |
| HTML | «HTML с автоматической высотой» и «HTML с фиксированной высотой» (демо-компонент с настройками «Цвет обводки», «Размер текста» 10–20 и кнопкой «Исходный код») |
| Иллюстрации | библиотека тематических наборов (около 30 имён вкладок: Imos, Mogamoru, Restaurant и др.) |
| Эффекты | «Стекло» (`LayerMetaHtml`) |

### Вкладка «Слои»: список (проверено 12.11.2026 и по коду редактора)
Кнопка «Слои» справа на панели инструментов открывает правую панель: сверху **список слоёв**, под ним настройки выделенного слоя («Слой») или, если ничего не выделено, блок «Секция» с одним полем «Высота» (px; на md / sm / xs — с флажком своего значения).
- **Порядок в списке = порядок наложения:** верхний в списке лежит поверх всех (в JSON у него наибольший `sort`). Строки **перетаскиваются мышью** — это меняет порядок наложения (шаг истории «Изменить порядок слоев»); то же делают кнопки «На передний план» / «На задний план».
- **Клик** по строке выделяет слой, **Shift + клик** добавляет слой к выделению или снимает его (по одному слою, не диапазон), **двойной клик** — переименовать (системный prompt «Название слоя» — блокирует автоматизацию, имя проще задать в JSON: `name`).
- Значки в строке: **замок** — слой заблокирован (не выделяется на холсте и лассо, не двигается); **перечёркнутый глаз** — «Слой скрыт в данный момент»: выключен на текущем устройстве, скрыт для гостей/пользователей или не выполнено условие видимости.
- Наведение на строку подсвечивает слой на холсте.
- **Лассо:** протяжка мышью с пустого места холста выделяет все незаблокированные слои, которых **касается** рамка (не обязательно целиком); с Shift — добавляет к текущему выделению. Подсказка показывает «N слоёв». Проверено: рамка над левым верхним углом выделила «Надзаголовок» и «Заголовок».
- Имена слоёв давай осмысленные («Карточка 1: фон», «Цифра 2»): в списке из 20 одинаковых «Текст» не найти нужный.

### Панель слоя («Слои» → блок «Слой»)
Заголовок: **✎ переименовать** (системный prompt — блокирует автоматизацию), **замок**, **дублировать**, **удалить**. Поля: «Устройства» (4 значка — включить слой на lg / md / sm / xs), «Видимость → Настроить», «Классы», «Контейнер» (Секция / Окно), «Привязка» (Ручная / Авто), «Начало координат» (9 точек), «Положение X / Y», «Ширина», «Высота» (у текста нет), «Поворот», «Переполнение» (Показать / Скрывать), «Курсор» (Обычный / Сквозной).
- **«Классы»** — обычная строка в корне слоя: `"classes": "my-title"` (ввод — Enter). Класс получает элемент на сайте; удобно для своего CSS.
- **«Видимость → Настроить»:** «Видимость на устройствах» (широкие экраны / ноутбуки / планшеты / телефоны), «Видимость для пользователей» (пользователям / гостям), «Видимость при условии»: «Добавить условие» (одно сравнение: значение {x} · оператор · значение {x}), стрелка рядом — **«Добавить сложное условие»**, **«Добавить группу условий»**, **«Добавить условие по формуле»**. У слоя с условием в списке слоёв появляется значок-глаз.
- JSON условия: `visibility.vals.showCondition` (у слоя) или `style.vals.showCondition` (у секции) = `{"datamix":{"condition":"4.4"},"operator":"and","conditions":[{"operand1":{AST},"type":"is","operand2":{AST}}]}`, где AST — `{"datamix":{"ast":"4.4"},"children":[{"type":"Code","code":"a"}]}` или узел `Variable` ({x}). **Значения `type` пишутся с пробелами** (по коду редактора; в ранней версии главы ошибочно были подчёркивания): сравнение текста — `is` («Равняется»), `is not`, `contains`, `does not contain`, `is empty`, `is not empty`, `starts with`, `ends with`, `in` («Один из вариантов», список через запятую); сравнение чисел — `equal`, `not equal`, `higher than`, `lower than`, `higher than or equal`, `lower than or equal`. Полностью — в подразделе «Видимость» ниже.
- Любое действие в панели — отдельный шаг истории: «Изменить положение слоя», «Изменить размер слоя», «Изменить поворот слоя», «Изменить привязку», «Изменить начало координат», «Изменить классы слоя», «Изменить видимость слоя», «Изменить адаптивность слоя», «Изменить высоту зеро-блока».

### Панель инструментов зеро-блока (справа вверху)
Слева направо: **ключ «Настройки слоя»** (повторно открывает панель самого элемента — ту, что всплывает при клике по нему), **«Сетка»**, **«Сгруппировать»** / **«Разгруппировать»**, **«Отзеркалить горизонтально»** / **«Отразить вертикально»**, **выравнивание** — по левому краю, по центру, по правому краю, по верхнему краю, по середине, по нижнему краю, затем **«На передний план»** / **«На задний план»**, справа **«Слои»**.
- **Выделение нескольких слоёв:** **Shift + клик в списке слоёв** (добавить / убрать слой) или лассо на холсте. В этот момент панель «Слой» исчезает, остаётся «Секция». Несколько выделенных слоёв двигаются вместе (перетаскивание, стрелки).
- **Выравнивание.** Один слой выравнивается **по холсту** (проверено: «по центру» при ширине 115 → X = 542.5; «по нижнему краю» при высоте 60 и холсте 380 → Y = 320). Несколько слоёв — **по крайнему слою выделения** (после «по левому краю» оба получили X = 253.5, как у левого). Выравнивание пишет только итоговые `x`/`y`.
- **Группировка** создаёт слой «Группа» с `LayerGroup`, X/Y/ширина/высота по вложенным слоям, **«Привязка: Авто»** (единственный случай, когда редактор сам ставит «Авто»). Координаты вложенных слоёв пересчитываются от угла группы. Отмена — кнопка «←».
- **Delete** на выделенном слое удаляет его, **стрелки** двигают на 1 px, **Shift + стрелки** на 10 px (гл. 38).

### Панели элементов (всплывают при клике по слою; ключ «Настройки слоя» открывает их заново)
- **Текст:** панель форматирования Froala (гл. 19).
- **Картинка (`LayerImage`):** вкладки «Картинка» (только «Изображение»: источник, имя файла, качество), «Действие» (**Нет / Увеличить картинку** → поле «Группа картинок» / **Открыть ссылку** → «Ссылка», «В новой вкладке», «Атрибут rel="nofollow"»), «SEO» (атрибуты **title** и **alt**, оба с {x}). Радиус, масштаб и пр. в панели нет.
- **Прямоугольник (`LayerRectangle`):** «Фон» (тип + глобальный цвет + «Непрозрачность» 0–100, по умолчанию 50), «Границы» («Скругление границ» 0–100; «Рамки»: Отключено / сплошная / точками / штрихом / двойная), «Тень» («Включить тень»), «Эффекты» («При прокрутке страницы» → «Включить анимацию при прокрутке»; «По наведению курсора»; гл. 39).
- **Видео (`LayerVideo`):** «Видео-сервис» — **YouTube / Vimeo / Rutube / Kinescope / VK Видео** (ключ `videoService`: `youtube`, `vimeo`, `rutube`, `kinescope`, `vkvideo`; ссылки — `videoYoutubeSrc`, `videoVimeoSrc`, `videoRutubeSrc`, `videoKinescopeSrc`, `videoVkvideoSrc`, поле «Ссылка на видео …» с {x}). Флажки: «Предлагать похожие видео после просмотра» (`videoYoutubeRel`), «Показывать логотип YouTube» (`videoYoutubeLogo`, по умолчанию включён), «Автоматически воспроизводить» (`videoAutoplay`), «Зациклить» (`videoLoop`). В зеро-блоке до сих пор были описаны только YouTube и Vimeo.
- **Карта (`LayerMap`):** вкладки «Яндекс Карты», «Google Карты», «Конструктор карт Яндекса»; поле «Координаты» (подсказка «?», вставляется ссылка с координатами), флажок «Переменные координаты» (координаты из переменных {x}).
- **«Стекло» (`LayerMetaHtml`):** вкладки «Фон» («Цвет фона» rgb(255,255,255), «Непрозрачность» 30, «Размытие фона» 5, диапазон 0–40), «Обводка» (скругление 0–100, толщина 0–20, цвет, яркость 0–100), «Тень» (размер 0–40, яркость 0–100, цвет), кнопка «Исходный код». Ключи — гл. 14.
- **HTML:** настройки компонента (в демо — «Цвет обводки», «Размер текста» 12) и «Исходный код» (гл. 2–11).

### Настройки секции («Настройки секции» — значок-капля на панели секции)
Описание ниже общее для всех секций: у **пустой секции** (`SectionClear`) и других обычных секций те же вкладки плюс **«Отступы»** — см. подраздел «Пустая секция: вкладка «Отступы» и отличия» в конце этого блока. У зеро-блока пять вкладок: **Фон · Границы · Эффекты · Параметры · Видимость**. Вкладки «Отступы», как у обычных секций, у зеро-блока **нет** (высота холста — в панели «Секция → Высота», на телефоне со своим значением). Вкладка открывается/закрывается кликом по значку (повторный клик закрывает панель). Выпадающие списки панели не реагируют на синтетический клик — нужен настоящий.

**Фон** (`style.vals.bgType`). 17 типов (значение `bgType` → в списке):
`clear` Пустой · `color` Цвет · `colorsnow` Цвет + Снегопад · `colorparticles` Цвет + Частицы · `gradient` Градиент · `gradientsnow` · `gradientparticles` · `image` Изображение · `imagecolor` · `imagegradient` · `imagesnow` · `imageparticles` · `video` Видео · `videocolor` · `videogradient` · `videosnow` · `videoparticles`. «Снегопад» в редакторе не идёт (подпись в панели: смотреть в предпросмотре или после публикации); **частицы показываются в редакторе**.
- **Цвет:** `bgColor` (по умолчанию глобальный цвет, можно свой), `bgColor_Alpha` (по умолчанию 0.25 — прозрачность цвета поверх картинки/видео).
- **Градиент** (вкладка «Градиент»): `bgGradientDirection` (`to bottom` — «Сверху вниз», «Слева направо», «Из центра», «Код» — своя запись в `bgGradientCode`), `bgGradientColor1` / `bgGradientColor2` и их `…_Alpha` (в панели «Цвет 1» 80 % и «Цвет 2» 20 % с позициями 0–100), `bgGradientColorside`.
- **Изображение:** `bgImage` (по умолчанию `bg-tech/1.jpg`), вкладки «Изображение», «Яркость» (`bgBright`, по умолчанию −0.5 → в панели 25 %, диапазон 0–100), «Положение» (`bgImage_Size`: «Заполнить область» `cover` / «Мозайка» `repeat` / «Оригинальный размер» `auto`; `bgImage_Repeat`, `bgImage_Valign`, `bgImage_Halign` — `center` по умолчанию), «Параллакс» (флажок «Зафиксировать фон при прокрутке» — `bgImage_Attach`).
- **Видео:** `bgVideo_Source` (`youtube` по умолчанию, также прямая ссылка), `bgVideo_Youtube`, `bgVideo_YoutubeImage` + `bgVideo_YoutubeImageSource` (картинка-заставка), `bgVideo_Mp4`, `bgVideo_Webm`, `bgVideo_Ogv`, `bgVideo_DirectImage`, `bgVideo_Sound` (`false` — без звука), `bgVideoPresets`.
- **Частицы** (`bgParticles*`, вкладки «Вид» / «Движение» / «Взаимодействие»): `ShapeParticle` (`circle`; «Круг» и др.), `ColorParticle` («Контрастный» по умолчанию), `OpacityParticle` (1), `NumberParticle` (80; диапазон 5–200), `SizeParticle` (5; 1–25), `Link` («Линии между частицами», включено) + `LinkDistance` (150), `MoveState` (включено), `MoveSpeed` (2; 0.1–10), `MoveDirection` (`none` = «Случайное»; «Вверх налево» … «Вниз направо»), `MoveOutMode` (`out` «Вылет» / «Отскок»), `InteractHoverState` (выкл.; «Реагировать на движение мышки») + `HoverType` (`grab`) и `GrabDistance` 250, `GrabOpacity` 0.8, `RepulseDistance` 150, `BubbleDistance` 150, `BubbleSize` 10, `InteractClickState` (выкл.; «Реагировать на нажатие мышки») + `ClickType` (`push`), `ClickCount` 2.
- **Снегопад:** своих настроек нет (`bgSnow` — признак).

**Границы** (ключи с префиксом `top…` / `bottom…`, одинаковые для верха и низа). «Граница сверху» / «Граница снизу»: `…Style` — **Пусто** (`none`) / **Линия** (`line`) / **Переход** (`separator`) / **Изображение** (`image`).
- **Линия:** `…BorderWidth` («Толщина линии», по умолчанию 10, до 50) и `…BorderColor` (по умолчанию «Цвет секции», можно свой). Линия **добавляет высоту секции**.
- **Переход:** `…SeparatorType` — «Стиль перехода»: `bigtriangle-bottom` «Треугольник вниз», `bigtriangle-top`, `bigcircle-bottom` «Широкий полукруг вниз», `bigcircle-top`, `diagonal-left`, `diagonal-right`, «Градиент», «Зигзаг», «Волна»; `…SeparatorHeight` («Высота», по умолчанию 50, до 150), `…SeparatorScale`, `…SeparatorShift` («Смещение»), `…SeparatorTriangleWidth` («Ширина треугольника» 1–100 %, по умолчанию 100 %).
- **Изображение:** `…ImageSrc` (по умолчанию `shadowtop/1.png` — мягкая тень), `…ImageOpacity` (0–100, 50 %), `…ImageAbsolute` («Не менять высоту секции», включено), `…ImageStretch` («Растянуть по ширине секции», включено), `…ImageHeight`, `…ImageRepeat`.

**Эффекты** (секция): одна вкладка — «Включить анимацию при прокрутке» (`wow`, `wowType` по умолчанию `fadeIn`, `wowDelay` 0; гл. 39).

**Параметры** (`style.vals`): `id` («ID секции (якорь)», AST, поддерживает {x}), `classes` («Классы секции (атрибут class)», AST, {x}), `fixation_x_all` («Фиксация секции при прокрутке», «для всех устройств»: «Не фиксировать» `none` / «Фиксация сверху» `top` / «Фиксация снизу» `bottom`; отдельно по устройствам — `fixation_x_md` / `_sm` / `_xs`, по умолчанию `null`); при включённой фиксации появляется **«Непрозрачность секции при фиксации»** `opacity` (0–100, по умолчанию 95; на сайте зафиксированная секция получает `opacity: 0.95` — проверено); блок «Размеры секции»: `fullwidth` («Растянуть по ширине экрана») и `fullheight` («Растянуть по высоте экрана»), при включённом `fullheight` появляется **«Выравнивание содержимого при растягивании»** `fullheightalign`: «Сверху» `top` / «По центру» `middle` (по умолчанию) / «Снизу» `bottom`; `noindex` («Поисковые системы → Исключить из индексации»).

**Видимость** (секция; проверено в редакторе и на сайте 12.11.2026). Три блока:
- **«Видимость на устройствах»** — флажки «Показывать на широких экранах / на ноутбуках / на планшетах / на телефонах»: `showOnLg` / `showOnMd` / `showOnSm` / `showOnXs` (по умолчанию `true`).
- **«Видимость для пользователей»** — «Показывать пользователям» `showToMembers`, «Показывать гостям» `showToGuests` (пользователь = вошедший в личный кабинет сайта).
- **«Видимость при условии»** — `showCondition`, кнопка «Добавить условие» и стрелка рядом с пунктами «Добавить сложное условие», «Добавить группу условий», «Добавить условие по формуле». **Сложное условие и группа не реализованы**: по коду редактора они выдают ошибку «Этот функционал еще в разработке». Рабочих вида два:
  - простое: `{"operand1": AST, "type": "<сравнение>", "operand2": AST}`; операнды — текст или переменная {x}, например параметр адреса `{"type":"Variable","variable":{"target":"string","source":"get-parameter","id":"promo","fallback":""}}`;
  - по формуле: `{"type": "formula", "formula": "1 > 2"}` (синтаксис формул — гл. 20).
  Несколько условий объединяются переключателем «Все условия (и)» `operator: "and"` / «Любое из условий (или)» `"or"`. Сравнение текста **не зависит от регистра** (обе стороны приводятся к нижнему), `in` — значения через запятую, пробелы обрезаются. Пустой список условий = показывать всегда.

**Как это работает на сайте** (проверено на 4 тестовых секциях):
- **Устройства.** Компьютеру сервер отдаёт секцию с классами `md-hidden xs-hidden`, CSS `.screen-md .md-hidden {display:none!important}` прячет её на нужной ширине окна. **Телефону** (определяется по User-Agent) скрытая на телефоне секция **в HTML не попадает**: вместо неё заглушка `<script data-adaptive-exclude="xs md" data-adaptive-uid="…">`, а если экран сменит брейкпоинт (поворот, другое окно), скрипт подгружает секцию отдельно (`adaptive-sections`). Для SEO и скорости на телефоне скрытое не грузится.
- **Пользователи и условия считаются на сервере при каждом запросе:** скрытая для гостей секция гостю не отдаётся вовсе; секция с условием «`promo` один из `1, yes`» есть в HTML при `?promo=1` и `?promo=YES`, нет без параметра и при `?promo=2`; секция «`promo` равняется `x` **или** формула `1 > 2`» — только при `?promo=x`. Так можно делать персонализацию по UTM и параметрам ссылки (см. также мультилендинг, гл. 29).
- **В редакторе** скрытая секция показывается полосой 20 px с надписью «Скрыто на ноутбуках» (на соответствующем устройстве), «Скрыто от гостей», «Скрыто по условию» (редактор сам считается гостем, параметров адреса у него нет — их можно задать в «Данные → Адресная строка», гл. 25).
- Те же ключи и поведение у слоёв зеро-блока (`visibility.vals`, гл. 14) и у виджетов (вкладка «Видимость» стиля виджета).

#### Пустая секция: вкладка «Отступы» и отличия (проверено в редакторе и на сайте 12.11.2026)
Пустая секция (`SectionClear`, «Добавить секцию» → «Пустая секция») — вкладки **Фон · Границы · Отступы · Эффекты · Параметры · Видимость**. По составу модулей (`datamix`) она отличается от зеро-блока только модулем `sectionpaddings` (у зеро вместо него `layers`): Фон, Границы, Эффекты, Параметры, Видимость — те же ключи и значения, что описаны выше.

**Отступы** (`style.vals`): «Отступ сверху» `padTop_x_all` и «Отступ снизу» `padBottom_x_all` — ползунки 0–300 px, по умолчанию 20 (у шаблонов секций обычно 60). Подпись справа от названия («для всех устройств») — пунктирная ссылка: по клику всплывают флажки **«Включить настройку для ноутбуков / для планшетов / для телефонов»**; включённый флажок добавляет отдельный ползунок «Отступ сверху: N для телефонов» (`padTop_x_xs`; аналогично `_x_md`, `_x_sm`, `padBottom_x_*`). Снятый флажок = `null`.
- **Наследование не цепочкой!** Устройство без своего значения берёт значение **«для всех устройств»**, а не соседнего устройства. Проверено на сайте: `padTop_x_all` 100, `_x_md` 80, `_x_xs` 20 → lg 100, md 80, **sm 100** (не 80), xs 20. У слоёв зеро-блока наоборот — цепочка xs → sm → md → lg (гл. 14). Поэтому для планшета задавай своё значение явно.
- На сайте отступы — `padding-top`/`padding-bottom` у служебных `.padding_top` / `.padding_bottom` секции.

**Проверено на сайте:**
- «Растянуть по ширине экрана» (`fullwidth`) — контейнер получает класс `container fullwidth` и ширину всего окна (1585 при окне 1600, 360 при 375) вместо 1140 / 940 / 720.
- «Растянуть по высоте экрана» + «Снизу» — секция высотой с окно (900), лишняя высота добавляется к верхнему отступу, содержимое прижато к нижнему отступу (заголовок в 40 px от низа = `padBottom`). «По центру» делит прибавку поровну, «Сверху» — отдаёт нижнему отступу. Работает на всех устройствах (в отличие от зеро-блока со своей высотой холста, гл. 43). В редакторе растяжение не показывается.
- «Фиксация сверху» — классы `fixation-top`, после прокрутки `fixed`, `position: fixed`, `opacity` из «Непрозрачности».
- Скрипт: `plain_section(widgets, pad=(100, 60), pad_md=(80, None), pad_sm=(80, None), pad_xs=(20, 10), fullwidth=True, fullheight=True, align="bottom", fixation="top", anchor="hero")`.

**«Растянуть по высоте экрана»** (`fullheight`) у зеро-блока (по коду сайта `default.js` и **проверено на сайте 12.11.2026**, ловушка со своей высотой холста — гл. 43): после загрузки и при изменении размера окна холст (`.zero-grid`) и оси всех слоёв получают высоту `max(заданная высота, window.innerHeight)`. Слои с началом координат «середина» и «низ» едут вместе с серединой / низом холста, «верх» — остаются. Для первого экрана на всю высоту: заголовок и кнопки — `origin=("center", "middle")`, полоса внизу — `origin=(…, "bottom")`.

**«Конвертировать в Зеро-блок»** — пункт меню ⧉ у **обычной секции** (`SectionClear`; у «Секции с блоками» `SectionElements` пункта нет). Редактор измеряет положение каждого виджета на всех четырёх брейкпоинтах и собирает `SectionZero`: тексты (`WidgetText`) становятся текстовыми слоями (без внутренних отступов), остальные виджеты — каждый в своём контейнере; высота холста = высота секции на каждом устройстве; значения md / sm / xs пишутся только там, где они отличаются от предыдущего брейкпоинта; начало координат у всех «слева-вверху», отступы секции (`padTop`, `padBottom`) удаляются, стили секции переносятся. Удобно, чтобы взять готовую обычную секцию и дальше двигать элементы свободно. **Проверено вживую 12.11.2026** (секция: заголовок 40 / xs 28, абзац 18, кнопка): получился `SectionZero` из 3 слоёв — два текстовых (размеры шрифта по брейкпоинтам сохранились) и «Контейнер» с `WidgetButton`; высота холста 277 / 277 / 277 / 350 (= высота секции); тексты шириной во весь контент (1130 / 930 / 710 / 280), кнопка-контейнер 1140; свои значения md/sm/xs — только `x`/`width` (и `y` на xs, где блоки сдвинулись). Отличия от кода: у всех слоёв **«Привязка: Авто»** и **дробные X** (35,5 / 15,5 / 5,5 / 20,5 — от дробного отступа контейнера). После конвертации поставь «Ручную» и округли координаты. На сайте раскладка совпала с исходной секцией на всех ширинах. Пользуйся на копии секции.

**Фиксация секции** («Параметры» → `fixation_x_all`: `none` / `top` / `bottom`; по устройствам `fixation_x_md/_sm/_xs`) у зеро-блока работает (проверено на сайте): секция получает класс `fixation-top`, а после прокрутки до неё — `fixed` и `position: fixed` (прилипает к верху окна).

**Иллюстрации:** 28 наборов-вкладок — Imes, Massendro, Restaurant, Tucana, Smash, Space, Concept, Stubborn, Dance, Zapata, Oslo, Unruly, Education, Ecommerce GIF, Tech 3D, Technology, Vesta, Smartsharp, Digital, Sinaw, learning, VR AR, KAYO, Anatomy, Prigel, Belanja, Tutorial, Ani Icons (в открытом меню ~1900 картинок). Вставка — перетаскиванием; получается обычный слой-картинка `LayerImage` с PNG из `img2.creatium.app/plp/…`, имя «Картинка», пропорции из файла, X/ширина дробные. В скрипте — `z_image(url)` с адресом файла.

**«Контейнер: Окно» и «Авто» на сайте** (проверено 12.11.2026): «Окно» + начало справа-вверху, X = −20 → правый край слоя в 20 px от правого края окна (1565 при ширине 1585); «Окно» + по центру, X = 0 → центр слоя в центре окна. «Авто» на сайте ведёт себя ровно как «Ручная» с тем же началом координат («Авто» влияет только на редактор — пересчёт стороны при перетаскивании).

**Переменные `{x}` и формулы** в зеро-блоке (текст слоя, поля ссылок, alt/title, условия видимости) работают так же, как в обычных виджетах — гл. 20 и 25 (подтверждено пользователем 12.11.2026).
