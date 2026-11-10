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
| `uid` | Идентификатор экземпляра, 20 символов `[a-z0-9]`. **[?]** Перегенерируется при вставке или должен быть уникальным |
| `className` | Тип виджета. `WidgetMetaHtml` = HTML-компонент. Во вложенных виджетах встречаются `WidgetImagedText`, `WidgetGrid`, `WidgetElements`, `WidgetElement`, `WidgetImage`, `WidgetText`, `WidgetButton` |
| `data.datamix` | Список модулей виджета с версией формата (глава 7) |
| `data.style` | Стили обёртки виджета: отступы, фон, рамка, тень (вкладка «Элемент»). Может содержать `tabs` и `toggles` — запомненное состояние панели **[?]** |
| `data.settings` | Код и настройки компонента (главы 2–5) |
| `data.state` | Пусто. **[?]** Рантайм-состояние |
| `data.embeds` | Содержимое слотов встраивания — вложенные виджеты (глава 6) |
| `data.templates` | Шаблоны элементов `text`, `icon`, `image` (глава 6) |
| `data.cells` | Привязка к данным. **[?]** Связана с `enable_query` и повторителем |
| `data.special_case` | Встречается в слайдере, значение `42`. **[?]** |
| `redactor` | Версия редактора, сейчас `"4.4"` |

## 2. Код компонента: `data.settings.vals`

Всё, что пишет разработчик на вкладках редактора кода, лежит в `data.settings.vals`. Редактор открывается под страницей, вкладки: Элемент · HTML · Встраивания · CSS · JS · CDN · Настройки.

| Ключ | Вкладка | Тип | Пример |
| --- | --- | --- | --- |
| `name` | плашка над виджетом | string | `"Slick Slider by batvai"` |
| `html` | HTML | string | `"<div class=\"owl-carousel\">[[cont]]</div>"` |
| `css` | CSS | string | `".owl-stage-outer { overflow: {{overflow}}; }"` |
| `meta_js` | JS | string | код скрипта (глава 3) |
| `meta_js_lazy` | JS | boolean | `false`. **[?]** Ленивый запуск скрипта |
| `meta_js_state` | JS | string | `""`. **[?]** |
| `meta_cdn` | CDN | string[] | `["https://cdn.jsdelivr.net/npm/owl.carousel@2.3.4/dist/owl.carousel.min.js"]` |
| `embeds` | Встраивания | object[] | `[{"name":"cont","type":"cont"}]` |
| `tabs` | Настройки (вкладки панели) | object[] | `[{"id":"main","name":"Главные"}, …]` |
| `variables` | Настройки (поля) | object[] | глава 4 |
| `enable_query` | **[?]** | boolean | `false` |
| `query_scheme` | **[?]** | string | `"v0.2"` |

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

Известно 10 типов. Полный список из меню «Добавить настройку» ещё нужен.

| `type` | В редакторе | Доп. поля | Формат `value` | В шаблоне / в `params` |
| --- | --- | --- | --- | --- |
| `string` | Текстовое поле | — | `"kek"` | строка |
| `dynamicstring` | Текстовое поле **[?]** | — | AST: `{"datamix":{"ast":"4.4"},"children":[{"type":"Code","code":"kek"}]}` | строка **[?]**. Вероятно, поддерживает вставку переменных сайта |
| `number` | Slider (Ползунок) | `min`, `max` | число, `10`; `null` = не задано | число |
| `checkbox` | Галочка | — | `true` / `false` | boolean |
| `select` | Dropdown (Выпадающий список) | `values` — `{ключ: подпись}` | ключ, `"red"` | ключ варианта |
| `btngroup` | Группа кнопок | `values` — `{ключ: подпись}` | ключ, `"hidden"` | ключ варианта (`overflow == 'hidden'`) |
| `color` | ColorPicker (Цвет) | — | объект цвета (глава 7) | готовый CSS-цвет: `color: {{textcolor}};` (в панели — `rgb(255, 0, 187)`). Методы `.a_set()`, `.l_dec()` — глава 7 |
| `font` | Выбор шрифта | — | `"font-text"` | **[?]** значение для `font-family` |
| `image` | ImageLoader (Загрузка изображения) | — | `{"datamix":{"img":"4.4"},"file":"//static…/77--blue.png","size":[256,256]}` | **[?]** URL |
| `info` | Текстовая подсказка (не поле) | `message` — HTML | — | не используется |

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
| `text` | Текст **[?]** | редактируемый текст по шаблону `templates.text` |
| `icon` | Иконка **[?]** | SVG-иконка по шаблону `templates.icon` |

Есть ли тип `image` (шаблон `templates.image` существует) — **[?]**.

### Текст во встраивании: `WidgetText`

Шаблоны нативных виджетов лежат в `templates/` рабочей папки (в скилле — `assets/widgets/<вид>.json`): `text-vidget.html` (`WidgetText`), `image.html` (`WidgetImage`), `button.html` (`WidgetButton`). Образцы экспортов пользователя — `samples/`, сгенерированные примеры — `examples/`.

Тексты секций и компонентов кладутся не строкой в HTML, а нативным текстовым виджетом в слот `cont` — тогда пользователь форматирует их штатным редактором Креатиума. У каждого текста свой слот с уникальным именем: `[[title]]`, `[[subtitle]]`, для спойлера — `[[sp_title]]` и `[[sp_text]]`. Слоты объявляются в `embeds` с `"type": "cont"`, виджеты лежат в `data.embeds.<имя>.sources`.

Формат `WidgetText` (шаблон `templates/text-vidget.html`):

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

Шаблон `templates/button.html`. Главное в `data.settings.vals`:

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

Шаблон — значение по умолчанию для нового встраивания соответствующего типа **[?]**. Имя шаблона повторяется в поле `tplname`.

| Шаблон | Обработчик | Содержимое по умолчанию |
| --- | --- | --- |
| `text` | `datamix.html` | Текст «Редактируемый текст», тег `p`, контрастный цвет на всех брейкпоинтах |
| `icon` | `rawsvgicon` | SVG-иконка (звезда `controls-33.svg`), в `vals.src.svg` — сырой SVG |
| `image` | `rawimage` | Картинка 477×500, в `vals.src` — `file` и `size` |

### Данные (`data.cells`, `enable_query`)

В обоих примерах выключено: `cells = {"query":{}, "variable":"table"}`, `enable_query = false`, `query_scheme = "v0.2"`. Наличие модуля `repeater` в `datamix` говорит о том, что компонент может повторяться по строкам таблицы данных **[?]**.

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

- `data` — цвет в HSLA, все четыре значения в диапазоне 0–1: `[0,0,0,1]` — чёрный, `[0,0,1,1]` — белый, `[1,1,0.5,1]` — красный. Альфа может отсутствовать (`[0,0,0]`). **[?]** Подтвердить, что это HSL, а не RGB.
- `source` — откуда брать цвет: `self` (свой, из `data`), `global` (цвет палитры сайта номер `global.id`), `variable-site` (переменная сайта номер `variable.id`), `contrast` (контрастный к фону), `parent` (от родителя), `special` (из списка `specials` виджета, например «Как фон, но темнее»). Без `source` — свой цвет из `data`.
- `transform` — модификации цвета: `["l","rel",0]`, `["l","dec",0.2]` (темнее), `["l","inc",0.1]` (светлее).
- **Методы в шаблоне:** `.a_set(x)` — задать прозрачность 0–1; `.l_dec(x)` — уменьшить светлоту; `.l_inv(x)` — инвертировать светлоту (`l_inv(1)` — контрастный текст на этом фоне, `l_inv(0.1)` — лёгкая рамка); `.colorside()` — светлая или тёмная сторона (для атрибута `colorside` у `cr-embed`). Вызовы цепляются: `{{colorg1.a_set(0.5).l_dec(0.1)}}`. Вывод — `rgb(…)` / `rgba(…)`. **[?]** Полный список методов (вероятно, есть `a_inc`, `l_inc`, `l_set`, `s_…`).
- Прозрачность часто хранится отдельным ключом: `bgColor_Alpha`, `shadowAlpha`, `opacity`. Фон виджета цветом: `bgType: "color"` + `bgColor` + `bgColor_Alpha`.

### Текст (AST)

Редактируемый текст и классы хранятся деревом узлов:

```json
{"datamix": {"ast": "4.4"}, "children": [{"type": "Code", "code": "Заголовок"}]}
```

Известен только узел `Code` (сырой текст или HTML). **[?]** Другие типы узлов, например вставка переменной.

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

- **[?]** Примет ли редактор пустые `templates`, или их нужно копировать из рабочего экспорта целиком.
- **[?]** Нужен ли уникальный `uid` и в каком формате.

## 9. Вопросы, на которые нужно ответить


Слайдер закрыл вопросы о синтаксисе встраиваний, `showCondition`, JS-переменных и большей части типов настроек. Осталось 14 вопросов (плюс вопросы 18–23 по зеро-блокам). Отвечайте прямо в колонке «Ответ» или в чате — после ответа я уберу пометки **[?]** в главах 1–8.

| № | Вопрос | Как проверить | Ответ |
| --- | --- | --- | --- |
| 1 | Во что превращаются в HTML `{{color}}`, `{{font}}`, `{{image_1}}`: `rgba`/HEX, имя шрифта, URL? | Во вкладку HTML: `<pre>color=[{{color}}] font=[{{font}}] img=[{{image_1}}]</pre>`, прислать, что вывелось | Цвет → `rgb(22, 102, 241)`, `.a_set(0.3)` → `rgba(…, 0.3)`; макросы работают в HTML и CSS. **Осталось:** `{{font}}` и картинка |
| 2 | Полный список методов цвета (`a_set`, `l_dec`, …) | Подсказка в редакторе или документация автора || Известны `a_set`, `l_dec`, `l_inv`, `colorside()`. **Осталось:** полный список |
| 3 | Когда выполняется `meta_js`: в редакторе тоже? После рендера встраиваний? Что делают `meta_js_lazy` и `meta_js_state`? | Во вкладку JS: `console.log('run', el, params)`; переключить «ленивую» загрузку, если она есть в интерфейсе | Только на опубликованной странице, обёртка `function (page, el, params)`. `meta_js_lazy` → атрибут `data-lazy`. **Осталось:** что меняет `true` и зачем `meta_js_state` |
| 4 | Какие методы есть у `cr.api(function (page) {…})` | Документация Креатиума или `console.log(page)` внутри `cr.api` | [docs.creatium.io/js-api](https://docs.creatium.io/js-api) — справочник в главе 10 |
| 5 | Полный список типов настроек | Скриншот раскрытого меню «Добавить настройку» |  |
| 6 | Чем `dynamicstring` отличается от `string` | Окно редактирования (✏️) у обоих типов |  |
| 7 | Есть ли у Slider шаг (`step`) и дробные значения | Окно редактирования (✏️) у любой числовой настройки |  |
| 8 | Полный список типов встраиваний: есть ли `image`, что дают `text` и `icon` | Скриншот меню «Добавить встраивание» |  |
| 9 | Изолируется ли CSS компонента | Два компонента на странице, оба с `.box { color: … }` разных цветов: у каждого свой или одинаковый? || Да, автоматически: все селекторы получают префикс `.metahtml.cssN` |
| 10 | Доступны ли в CSS глобальная палитра и шрифты сайта как CSS-переменные | В инспекторе браузера посмотреть переменные (`--…`) у `html`/`body` |  |
| 11 | Принимает ли редактор JSON без `templates` и с произвольным `uid` | Вставить пример из главы 8 | Да. Вертикальный слайдер вставился со случайным `uid` из 20 символов и `templates`, скопированными из демо. Пустые `templates` не проверены |
| 12 | Что такое `data.special_case` и `data.style.tabs/toggles`, можно ли их не указывать | Вставить компонент без них | Не обязательны: компонент без `special_case` и `style.tabs/toggles` вставился |
| 13 | Что включает `enable_query`, как работают `repeater` и `cells` | Простой пример с данными, если пользуетесь |  |
| 14 | HTML-секция: есть ли у неё вкладки CSS, JS, CDN и «Настройки» с теми же ключами (css, meta_js, variables)? | Скриншот редактора кода секции; экспорт секции с непустыми CSS/JS и одной настройкой | Да. Секция «Слайдер экранов» с `css`, `meta_js`, `meta_cdn`, `variables`, `tabs` в тех же ключах, что у компонента, вставилась и работает |
| 15 | HTML-секция: какие значения бывают у relativeParent и что они меняют? | Найти переключатель в настройках секции (ширина / контейнер?), поменять и прислать экспорт |  |
| 16 | HTML-секция: что задаёт common.commonColor и можно ли не указывать virtualHeight? | Где в панели секции выбирается этот цвет; вставить секцию без virtualHeight |  |
| 17 | Кастомная форма (глава 13): видит ли CRM телефон и e-mail из `event.fields` как контакт заявки? | Отправить заявку из `lead-form-section.html`, открыть её в разделе «Заявки» и в CRM |  |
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
| `data.common` | — | `commonColor` — цвет секции **[?]** (вероятно, основной цвет текста, от которого считается контраст вложенных виджетов) |
| `settings.vals.relativeParent` | — | `"container"` **[?]** (вероятно, содержимое в контейнере сайта или на всю ширину) |
| Верхний уровень | `uid`, `className`, `data`, `redactor` | + `variants`, `multilandings`, `virtualHeight` (высота секции по брейкпоинтам, вероятно кэш редактора **[?]**) |
| `css`, `meta_js`, `meta_cdn`, `variables` | есть | те же ключи, что у компонента (проверено). В демо их не было, потому что вкладки пустые |

Вложенные виджеты в `embeds.cont.sources` хранятся так же, в демо это `WidgetText` с текстом «Код этой секции можно редактировать.».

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

**Панель и меню ⧉.** У выделенной секции или виджета сверху синяя панель: ✕ (удалить) · ⧉ (меню копирования) · 🔗 · ▲ ▼ (переместить) · название. Справа кнопки «Настройки секции» (стили обёртки: фон, отступы), «Настройки «название»» (код и настройки HTML-секции или компонента) и «Мультилендинг». Пункты меню ⧉:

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
| `scenario` | `""` | сценарий обработки **[?]** |
| `after` | `"msg"` | после отправки: сообщение (`msg`) или переход (`url`) **[?]** |
| `msg` | AST «Спасибо! Ваша заявка отправлена…» | текст сообщения |
| `url`, `urlauto`, `urlclean` | AST `/thankyou`, `true`, `true` | адрес перехода и его параметры **[?]** |
| `dontreset` | `false` | не очищать поля после отправки |
| `addhtml` | HTML-строка | код перед `</body>` (счётчики, пиксели) |
| `js` | `alert(…)` | JS после успешной отправки заявки |
| `sequence`, `isquiz` | `"stepwise"`, `false` | пошаговая форма / квиз |
| `slides` | `[{"name":"Шаг 1"}]` | названия шагов |
| `fixheight`, `animated`, `skipfirst`, `skiplast` | `false`, `true`, `false`, `false` | поведение шагов **[?]** |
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
| `hackable` | **[?]** | — |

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

- **[?]** Распознаёт ли CRM телефон и e-mail из `event.fields` как контакт заявки или показывает их только как поля. Если нет — проверить, влияет ли `uid` (`phone`, `email`).
- **[?]** Есть ли событие ошибки отправки. Пока кнопка разблокируется через 10 секунд, если события `submit` не было.
- **[?]** Как выглядит сообщение «Спасибо» (`after: "msg"`) на тёмном фоне секции. Чтобы цвет текста считался от фона, фон секции задан через `data.style.vals` (`bgType: "color"`, `bgColor`), а не в CSS.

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
| Иллюстрации, иконки SVG | `"node"` | `LayerIcon` (SVG целиком в `src.svg`) | По пропорциям |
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
- **Ширина холста** (измерено в редакторе при настройках по умолчанию): **lg 1200 px, md 960 px, sm 720 px, xs 320 px**. Это не ширины контента сайта (`globals.screenSizes`: lg 1170, md 962, sm 738, xs 290) и не «контент + отступы» (738 → 720, 962 → 960) — похоже, у холста свои фиксированные ширины. Устройства включаются и ширины контента меняются в «Адаптивности» (стрелка у переключателя устройств; включённые перечислены в `globals.screens`, например `screens-xs-sm-md-lg`). Меняется ли холст при другой ширине контента — **[?]**.
- **Зеро-слой** (`WidgetZero`) устроен так же: `datamix` `{nodebg, widgetborders, widgetfx, widgetparameters, widgetadaptive, layers}`, те же `layers` и `grid`.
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
- **`md`, `sm`, `xs`** — значения на брейкпоинте; `override.<поле>: true` — своё значение, `false` — с десктопа. `visible` (видимость на устройстве) от `override` не зависит.
- Необязательные ключи (`rotate`, `overflow`, `pointer`, `visible`, `mirror`, `locked`) при отсутствии берутся по умолчанию: 0°, показать, обычный курсор, виден, без отражения, не заблокирован.

### Панель слоя → JSON (проверено)

| В панели | Значения | Ключ |
| --- | --- | --- |
| Устройства (телефон · планшет · ноутбук · десктоп) | вкл / выкл | `<bp>.visible` |
| Видимость → «Настроить» | гости, участники, условия | `visibility.vals` |
| Контейнер | Секция / Окно | `axis.wide`: `false` / `true` |
| Привязка | Ручная / Авто | `axis.auto`: `false` / `true` (см. ниже) |
| Начало координат | 9 точек | `axis.x`: `left` · `center` · `right`; `axis.y`: `top` · `middle` · `bottom` |
| Положение X, Y; Ширина; Высота | px | `x`, `y`, `width`, `height` |
| Поворот | градусы | `rotate: {"value": 15, "unit": "deg"}` |
| Переполнение | Показать / Скрывать | `overflow`: `true` / `false` |
| Курсор | Обычный / Сквозной | `pointer`: `true` / `false` (сквозной — клики проходят насквозь) |
| Отразить по горизонтали / вертикали | кнопки на панели | `mirror.horizontal` / `mirror.vertical` |
| Замок | кнопка в заголовке «Слой» | `locked` |

**Как считаются X и Y.** От выбранной точки начала координат у элемента до той же точки холста. Пример на холсте 1200 × 560, элемент 60 × 60 в левом верхнем углу на (100, 280):

| Начало координат | X | Y | Формула |
| --- | --- | --- | --- |
| левый верхний | 100 | 280 | от левого и верхнего краёв |
| центр | −470 | 30 | центр элемента минус центр холста: 130 − 600, 310 − 280 |
| правый нижний | −1040 | −220 | правый/нижний край элемента минус край холста: 160 − 1200, 340 − 560 |

**Привязка.** «Авто» (так добавляется любой новый элемент) — редактор сам привязывает слой к ближайшей стороне холста; при смене ширины на брейкпоинтах слой меняет положение от этой стороны и своих координат. «Ручная» — сторону выбираете сами в «Начале координат», X/Y задаются от неё: так верстают «до пикселя». Генератор скилла по умолчанию пишет «Ручную» с явным `origin`.

«Контейнер: Окно» пересчитывает X от края окна браузера, а не холста (100 → 516,5 при окне шире холста).

**Панель инструментов:** сетка (только в редакторе); сгруппировать / разгруппировать; отразить по горизонтали / вертикали; выровнять по левому краю, центру, правому краю, верхнему краю, середине, нижнему краю; на передний / задний план. Выравнивание и порядок — действия редактора: в JSON остаются итоговые `x`/`y` и порядок слоёв.

### Элементы подробно

**Текст** (`type: "text"`): поле `text` — тот же объект, что `data.text` у `WidgetText`. В `lg` нет `height`. Цвет `source: "contrast"` считается от **фона секции**, а не от прямоугольника под текстом: на тёмной плашке в светлой секции текст выйдет тёмным. Тогда задают свой цвет (`source: "self"`) или фон секции.

**Картинка** (`LayerImage`): `data.image.vals.src` (`file`, `size`), `alt`, `title`, `link`, `action`, `scale`, `decorRadius`… **Пропорции берутся из файла**: вертикальное фото с `size` 1600×1000 редактор нарисовал 400×600, и оно вылезло за секцию. `src.size` и `height` должны соответствовать реальной картинке.

**Прямоугольник** (`LayerRectangle`): `data.style.vals` с ключами стилей виджета: `bgType`, `bgColor`, `bgColor_Alpha`, `borderRadius`, `borderWidth`, `borderStyle` (`none` / `solid`), `borderColor`, `shadow*`, а также фон-картинка и фон-видео (`bgImage*`, `bgVideo*`).

**Фигура** (`LayerFigure`): `data.left/top/width/height` — система координат `path` (как `viewBox`), `data.path` — SVG-путь, заливка в `data.settings.vals`: `fill` (`color` и др.), `color`, `color2` + `gradientDirection`, `image`, `fillOpacity` (0–100), `strokeWidth`, `strokeColor`.

**Видео** (`LayerVideo`): `data.settings.vals` — `videoService` (`youtube` / `vimeo`), `videoYoutubeSrc` / `videoVimeoSrc` (AST со ссылкой), `videoAutoplay`, `videoLoop`, `videoYoutubeRel`, `videoYoutubeLogo`. На сайте — iframe YouTube (проверено).

**Карта** (`LayerMap`): `data.settings.vals` — `service` (`yandex` / `google`), `yandex` и `google`: `center` [широта, долгота], `point` (метка), `zoom`, `type`; `google_api` (ключ), `yandex_builder` (код конструктора карт).

**Иконка SVG** (`LayerIcon`): `data.icon.vals.src` — `file`, `svg` (SVG целиком), `viewbox`, `pack`; `color`, `decor`, `scale`. Иконки-картинки (`icons-catforce` и т. п.) — обычная `LayerImage`.

**HTML** (`LayerMetaHtml`): `data.settings.vals` как у HTML-компонента — `html`, `css`, `meta_js`, `meta_js_lazy`, `meta_cdn`, `embeds`, `variables`, `tabs`; плюс `data.embeds`, `data.templates`, `data.height_mode`. Проверено на опубликованной странице:

- **JS работает**, сигнатура та же (`page`, `el`, `params`), но по умолчанию **лениво** (`meta_js_lazy: true`): скрипт запускается, когда слой появляется на экране.
- **Встраивания `[[слот]]` работают** — и в редакторе, и на сайте.
- `height_mode: "auto"` — пункт «HTML с автоматической высотой»: высота по содержимому, у слоя нет `sizing`. `"fixed"` — «с фиксированной высотой»: высота слоя своя (`sizing.vertical: true`), корень растягивается CSS-ом `position: absolute; width: 100%; height: 100%`.
- Ключи встроенных шаблонов редактора названы наоборот (`metahtml-autoheight` содержит `"fixed"`) — ориентируйтесь на `height_mode`.
- Экспорт выбрасывает ключи со значениями по умолчанию (`meta_js`, `embeds`…), импорт их принимает.

**«Стекло»** (Эффекты): `LayerMetaHtml` с `<div class="glass">` и `backdrop-filter: blur(…)`; настройки `color`, `opacity`, `blur`, `radius`, `border_*`, `shadow_*`.

**Группа** (`LayerGroup`): слой `type: "node"`, в `cont.sources` — `LayerGroup` с собственными `data.layers` (тот же формат слоёв, координаты от левого верхнего угла группы) и `data.grid` (высота группы). Ширина группы в JSON не хранится — считается по вложенным слоям. При группировке редактор пересчитал вложенным слоям `axis`.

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
- **Перенос всей страницы — «Страница» → вкладка «Трансфер».** Кнопка «Скопировать текущую страницу целиком» кладёт JSON страницы в буфер; пока открыта эта вкладка, Cmd+V (Ctrl+V) **заменяет текущую страницу** скопированной. Формат — как у экспорта страницы выше. Это заменяет все секции страницы (и, вероятно, `globals`/`commons` **[?]**) — делайте только на новой или тестовой странице, а одиночные секции по-прежнему вставляйте через «Импорт».

### Сборка скриптом

`scripts/creatium.py`: `zero_section(layers, height=dict(lg=…, xs=…), bg=…)`, `zero_widget(...)` + `plain_section([...])`. Слои: `z_text`, `z_image` (размер читается из файла), `z_rect(radius=…, border_color=…)`, `z_figure`, `z_html(js=…, sources=…, height_mode="auto"|"fixed")`, `z_container([виджеты])`, `z_video`, `z_map`, `z_glass(color_hex, opacity, blur, radius, border_hex, …)`, `z_group([слои])`. Межбуквенный интервал `z_text(tracking=…)` задаётся **в em** (проверено: 0.3 — широкая разрядка надзаголовка, 3 — буквы разлетаются). Общие параметры любого слоя: `origin=("right", "bottom")`, `wide`, `auto`, `rotate`, `overflow`, `pointer`, `mirror="h"|"v"|"hv"`, `hidden_on=("xs",)`, `md=`/`sm=`/`xs=dict(x, y, w, h, origin, rotate, …)`. Шаблоны — `assets/zero.json`, примеры — `examples/zero_section.py` и `examples/zero_all_elements.py` (вставлен и опубликован). `lint` проверяет `index`, координаты и тип слоёв, в том числе внутри групп.

## 15. Таблицы: вывод записей в блоках

Записи таблицы (товары, статьи блога, сотрудники…) выводятся блоками: один блок-шаблон повторяется по каждой записи, а тексты и картинки внутри него подставляют значения колонок. Проверено 10 ноября 2026 на таблице «Товары»: подключение в редакторе, экспорт после каждого шага, вставка сгенерированной секции, публикация. Экспорты — `samples/tables/`.

### Где что

- **Сами таблицы** создаются в личном кабинете Креатиума, раздел «База данных». Источники: таблицы Креатиума, Google Sheets, Airtable, Notion, Directual, API ([справка](https://creatium.academy/help/displaying-information-from-tables-in-the-editor)).
- **Куда подключаются:** «Секция с блоками» (`SectionElements`) и компонент «Набор блоков» (его можно поставить в колонки или в зеро-блок; `className` не проверен **[?]**).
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
