"""Сборка и проверка JSON для Креатиума (HTML-секции, HTML-компоненты, формы с заявками).

Как библиотека:
    import sys; sys.path.insert(0, "<папка скилла>/scripts")
    from creatium import *
    comp = component("Карточки", html=..., css=..., js=..., variables=[...])
    sec = section("Тарифы", html="<div class='x'><div class='t'>[[title]]</div>[[cont]]</div>", css=...,
                  sources={"title": [text("Тарифы", "h2", size=48)], "cont": [comp]})
    save(sec, "pricing-section.json")          # перед записью прогоняет lint

Как CLI:
    python3 creatium.py lint file.json [file2.json ...]
"""
import colorsys
import copy
import json
import os
import random
import re
import string
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
V = "4.4"

WIDGET_DATAMIX = {k: V for k in ["nodebg", "widgetpaddings", "widgetborders", "widgetshadow", "widgetfx",
                                 "widgetparameters", "widgetadaptive", "metahtml", "repeater"]}
SECTION_DATAMIX = {k: V for k in ["nodebg", "sectionborders", "sectionpaddings", "sectionfx", "sectionparameters",
                                  "sectionadaptive", "sectioncommon", "metahtml", "repeater"]}


def _load(name):
    with open(os.path.join(ASSETS, name), encoding="utf-8") as f:
        return json.load(f)


def templates():
    return _load("templates.json")


def uid():
    return "u" + "".join(random.choice(string.ascii_lowercase + string.digits) for _ in range(19))


def ast(text):
    """Текст/классы/id в AST-формате. text — строка (можно с inline-HTML: <strong>, <em>, <u>, <s>, <sub>, <sup>,
    <a href target>, <span style="color: rgb(..)">, глава 19) или список частей: строки (→ узел Code)
    и готовые узлы, например site_var("system-year") (→ узел Variable)."""
    parts = text if isinstance(text, (list, tuple)) else [text]
    return {"datamix": {"ast": V},
            "children": [{"type": "Code", "code": x} if isinstance(x, str) else x for x in parts]}


def site_var(var_id="system-year", source="variable-site"):
    """Узел «Переменная» ({x}) в тексте: system-year (текущий год), … Источник variable-site — «Переменные сайта»."""
    return {"type": "Variable", "variable": {"target": "string", "source": source, "id": var_id}}


def formula_var(expr, target="string"):
    """Узел {x} с источником «Формула» (глава 20): site_var-подобный узел для text([...]) / ast([...]).
    formula_var('upper(table.current.name_item) & " — " & table.current.price_item & " ₽"').
    Строки в формуле — в двойных/одинарных кавычках, склейка — &, поле строки таблицы — table.current.<ключ>."""
    return {"type": "Variable", "variable": {"target": target, "source": "formula", "id": "x", "formula": expr}}


def gcolor(css_prop_text, color_id=0, shift=0):
    """Фрагмент текста цветом палитры сайта: <span style="color: globalcolor(id, сдвиг светлоты)">.
    shift от -0.95 (самый тёмный оттенок) до +0.95 (светлый); 0 — сам цвет."""
    return f'<span style="color: globalcolor({color_id}, {shift});">{css_prop_text}</span>'


# ---------- цвета ----------
def palette_color(color_id=0, transform=None):
    """Цвет из палитры сайта («Страница» → «Цвета»): palette_color(0) — «Глобальный цвет», palette_color(8) — добавленный.
    transform: [["l","dec",0.2]] — темнее, [["l","inc",0.1]] — светлее. Номера — globals.colors[i].id (глава 16 справочника)."""
    return {"datamix": {"color": V}, "source": "global",
            "global": {"id": color_id, "transform": transform if transform is not None else [["l", "rel", 0]]},
            "router": "color"}


def google_font_import(*families):
    """@import для окна «Шрифты»: google_font_import("Rubik:wght@300;400;500;600", "Manrope:wght@400;700").
    Строки — часть URL после family= (пробелы как +). В «Свойство font-family» — имя семейства без кавычек."""
    q = "&".join("family=" + f for f in families)
    return f"@import url('https://fonts.googleapis.com/css2?{q}&display=swap');"


def font_face_css(family, files, weight="400", style="normal", unicode_range=None):
    """@font-face для окна «Шрифты» (глава 16). files = [(url, 'woff2'), …]; weight='200 800' — переменный шрифт."""
    src = ", ".join(f"url({u}) format('{f}')" for u, f in files)
    ur = f"\n  unicode-range: {unicode_range};" if unicode_range else ""
    return (f"@font-face {{\n  font-family: '{family}';\n  font-style: {style};\n  font-weight: {weight};\n"
            f"  font-display: swap;\n  src: {src};{ur}\n}}")


def color(hexstr=None, source=None, alpha=1):
    """color('#e6c8ad') — свой цвет (HSLA 0–1). color(source='global') — акцент сайта (без id = «Глобальный цвет»).
    Конкретный цвет палитры — palette_color(id)."""
    c = {"datamix": {"color": V}}
    if hexstr:
        h = hexstr.lstrip("#")
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
        c["data"] = [round(hh, 4), round(ss, 4), round(ll, 4), alpha]
    if source:
        c["source"] = source
    return c


# ---------- настройки ----------
SETTING_TYPES = ("string", "textarea", "dynamicstring", "number", "checkbox", "select", "btngroup", "radiolist",
                 "checkboxlist", "color", "font", "image", "info", "queryfieldone", "queryfieldmany", "formula",
                 "scenariopicker")


def var(macros, name, type_, value=None, tab="main", js=False, cond="", **extra):
    """Одна настройка панели (17 типов — SETTING_TYPES, гл. 4). extra: min/max (number; шаг всегда 1, дробных нет),
    values (select/btngroup/radiolist/checkboxlist), message (info).
    В JS (js=True): color — строка rgb(), dynamicstring — объект, бери String(params.x), formula — объект,
    бери params.x.evaluate(); в шаблоне {{x}} — готовые строки."""
    if type_ not in SETTING_TYPES:
        raise ValueError(f"тип настройки {type_!r}: допустимы {SETTING_TYPES}")
    v = {"macros": macros, "name": name, "type": type_, "tab": tab, "useInJs": js, "showCondition": cond}
    if type_ != "info":
        v["value"] = value
    v.update(extra)
    return v


def responsive(macros, name, type_, value, tab="main", js=False, **extra):
    """4 настройки _x_all/_x_md/_x_sm/_x_xs — панель склеит их в одно адаптивное поле."""
    out = []
    for i, bp in enumerate(["all", "md", "sm", "xs"]):
        out.append(var(f"{macros}_x_{bp}", name, type_, value if i == 0 else None, tab, js, **extra))
    return out


def panel_tabs(*pairs):
    """Вкладки ПАНЕЛИ НАСТРОЕК компонента: panel_tabs(('main','Главные'), ('look','Оформление')).
    (Старое имя tabs(('main', …), …) тоже работает — tabs() распознаёт пары строк.)"""
    return [{"id": i, "name": n} for i, n in pairs]


# ---------- виджеты ----------
def _settings(name, html, css, js, variables, tab_list, embeds, cdn, lazy):
    return {"handlers": "settings", "vals": {
        "name": name, "html": html, "css": css or "", "meta_js": js or "",
        "meta_js_lazy": lazy, "meta_js_state": "",
        "embeds": embeds, "meta_cdn": cdn or [""],
        "tabs": tab_list or panel_tabs(("main", "Главные")),
        "variables": variables or [],
        "enable_query": False, "query_scheme": "v0.2"}}


def _auto_embeds(html):
    """Каждый [[имя]] в HTML — слот типа cont (порядок появления, без повторов)."""
    seen = []
    for n in re.findall(r"\[\[(\w+)\]\]", html):
        if n not in seen:
            seen.append(n)
    return [{"name": n, "type": "cont"} for n in seen]


def _embeds_data(embeds, sources):
    """sources: list (для единственного слота cont) или dict {имя_слота: [виджеты]}."""
    if isinstance(sources, list):
        sources = {"cont": sources}
    sources = sources or {}
    tpl = templates()
    out = {}
    for e in embeds:
        if e["type"] == "cont":
            out[e["name"]] = {"datamix": {"cont": V}, "sources": sources.get(e["name"], []), "tplname": "cont"}
        else:  # text / icon / image — копия шаблона, tplname = ТИП
            d = copy.deepcopy(tpl[e["type"]])
            d["tplname"] = e["type"]
            out[e["name"]] = d
    return out


def component(name, html, css="", js="", variables=None, tab_list=None, embeds=None, sources=None,
              cdn=None, style=None, lazy=False, query=None, query_scheme="v0.2", cdn_sequential=False):
    """HTML-компонент (WidgetMetaHtml) — вставляется ВНУТРЬ секции.
    cdn — адреса библиотек (каждый кончается ровно на .js или .css, гл. 3); cdn_sequential — скрипты по очереди.
    query — подключение к таблице (как у section(), гл. 4/11): dict запроса {from, limit, order, where…};
    в JS придёт const data = {columns, rows}, колонки — из настроек queryfieldone/queryfieldmany.
    query_scheme — «Формат данных»: "v0.2" (columns[].id) или "v0.1" (columns[].key)."""
    if embeds is None:
        embeds = _auto_embeds(html)
    s = _settings(name, html, css, js, variables, tab_list, embeds, cdn, lazy)
    if query:
        s["vals"]["enable_query"] = True
        s["vals"]["query_scheme"] = query_scheme
    if cdn_sequential:
        s["vals"]["meta_cdn_sequentially"] = True
    return {"uid": uid(), "className": "WidgetMetaHtml", "data": {
        "datamix": dict(WIDGET_DATAMIX),
        "style": {"handlers": "style", "vals": style or {"padTop_x_all": 0, "padBottom_x_all": 0}},
        "settings": s,
        "state": {}, "embeds": _embeds_data(embeds, sources), "templates": templates(),
        "cells": {"query": _query(query) if query else {}, "variable": "table"}}, "redactor": V}


def section(name, html, css="", js="", variables=None, tab_list=None, embeds=None, sources=None,
            cdn=None, pad=(80, 80), pad_xs=(50, 50), bg=None, container=True, lazy=False,
            fullwidth=None, relative="container", encapsulation=True, query=None, cdn_sequential=False):
    """HTML-секция (SectionMetaHtml) — вставляется на уровне секций (гл. 11, проверено на сайте 12.11.2026).
    bg='#1f1b18' задаёт фон через стили Креатиума: тогда контрастный текст вложенных виджетов считается правильно.
    fullwidth=True — «Растянуть по ширине экрана» (контейнер на всё окно вместо 1140/940/720);
    container=False — то же самое (старое имя параметра).
    relative — «Элемент с position:relative»: "container" (абсолютные блоки от угла контента) |
    "section" (от угла всей секции вместе с отступами — для фоновых декораций).
    encapsulation=False — CSS без префикса .metahtml.cssN, действует на ВСЮ страницу (осторожно).
    query — подключение к таблице: dict запроса (from, select, where, order, limit…, гл. 11) — в JS придёт
    const data = {columns, rows}; поля берутся из настроек queryfieldone/queryfieldmany.
    cdn_sequential — скрипты CDN грузятся по очереди (по умолчанию параллельно)."""
    if embeds is None:
        embeds = _auto_embeds(html)
    style = {"padTop_x_all": pad[0], "padBottom_x_all": pad[1],
             "padTop_x_xs": pad_xs[0], "padBottom_x_xs": pad_xs[1]}
    if bg:
        style.update({"bgType": "color", "bgColor": dict(color(bg), source="self", router="color"),
                      "bgColor_Alpha": 1})
    if fullwidth is None:
        fullwidth = not container
    if fullwidth:
        style["fullwidth"] = True
    if relative not in ("container", "section"):
        raise ValueError('relative: "container" | "section"')
    s = _settings(name, html, css, js, variables, tab_list, embeds, cdn, lazy)
    s["vals"]["relativeParent"] = relative
    if not encapsulation:
        s["vals"]["encapsulation"] = False
    if cdn_sequential:
        s["vals"]["meta_cdn_sequentially"] = True
    if query:
        s["vals"]["enable_query"] = True
    return {"uid": uid(), "className": "SectionMetaHtml", "data": {
        "datamix": dict(SECTION_DATAMIX),
        "style": {"handlers": "style", "vals": style},
        "common": {"handlers": "common", "vals": {"commonColor": {"datamix": {"color": V}, "data": [0, 0, 0, 1]}}},
        "settings": s,
        "state": {}, "embeds": _embeds_data(embeds, sources), "templates": templates(),
        "cells": {"query": _query(query) if query else {}, "variable": "table"}},
        "redactor": V, "variants": [], "multilandings": []}


def _query(q):
    """Запрос к таблице (формат как у «Каталога»): from — id таблицы, остальное по умолчанию."""
    base = {"select": "*", "formula": "", "where": {"operator": "and", "filters": [], "ignore_empty": True},
            "order": [], "limit": 20, "limit_dev": 20, "skip": 0}
    base.update(q)
    return base


# ---------- текст во встраиваниях ----------
def _text_color():
    return {"datamix": {"color": V}, "data": [0, 0, 0, 1], "source": "contrast",
            "contrast": {"type": "frontcolor"}, "inherit": False, "opacity": 1}


def text(content, tag="p", size=None, leading=None, tracking=None, font=None,
         align=None, size_xs=None, align_xs=None, weight=None, columns=None,
         size_md=None, size_sm=None, align_md=None, align_sm=None):
    """Нативный WidgetText Креатиума (формат проверен: text-vidget.html).
    Любой текст секции/компонента кладётся так: в HTML слот [[имя]], в sources — {"имя": [text(...)]}.
    tag: h1–h6 / p / div. Цвет — контрастный к фону секции (как у виджета по умолчанию).
    font по умолчанию: 'font-header' для h1–h6, иначе не задаётся (шрифт текста сайта).
    size_md / size_sm / size_xs, align_md / align_sm / align_xs — свои размер и выравнивание на брейкпоинте
    (text.<bp>.override.size); без них значение наследуется по цепочке xs → sm → md → lg."""
    if font is None and re.fullmatch(r"h[1-6]", tag):
        font = "font-header"
    lg = {}
    if font:
        lg["font"] = font
    if size is not None:
        lg["size"] = size
    if leading is not None or tracking is not None:
        lg["intervals"] = {"leading": leading if leading is not None else 1.1,
                           "tracking": tracking if tracking is not None else 0}
    if align:
        lg["align"] = align
    if weight is not None:            # «Толщина» панели текста: 100…900 → lg.weight
        lg["weight"] = weight
    if columns:                       # «Колонки»: число колонок текста → lg.columns {count, gap}
        lg["columns"] = {"count": columns, "gap": 20}
    lg["color"] = _text_color()
    t = {"datamix": {"html": V}, "html": ast(content), "tag": tag, "lg": lg,
         "md": {"color": _text_color()}, "sm": {"color": _text_color()}, "xs": {"color": _text_color()}}
    for bp, sz, al in (("md", size_md, align_md), ("sm", size_sm, align_sm), ("xs", size_xs, align_xs)):
        if sz is None and not al:
            continue
        ov = {"align": bool(al), "font": False, "weight": False, "size": sz is not None,
              "intervals": False, "columns": False, "color": False}
        t[bp] = {"override": ov, **({"align": al} if al else {}),
                 **({"size": sz} if sz is not None else {}), "color": _text_color()}
    return {"uid": uid(), "className": "WidgetText", "data": {
        "datamix": {k: V for k in ["nodebg", "widgetpaddings", "widgetborders", "widgetshadow", "widgetfx",
                                   "widgetparameters", "widgetadaptive"]},
        "style": {"handlers": "style", "vals": {}}, "text": t}, "redactor": V}


def slots(*names):
    """slots('title', 'subtitle', 'cont') -> embeds для section()/component() (все типа cont)."""
    if len(set(names)) != len(names):
        raise ValueError("имена слотов должны быть уникальными")
    return [{"name": n, "type": "cont"} for n in names]


# ---------- шаблоны нативных виджетов (assets/widgets/<вид>.json) ----------
WIDGETS = os.path.join(ASSETS, "widgets")


def widget_kinds():
    """Какие шаблоны есть: ['image', 'text', ...]."""
    return sorted(f[:-5] for f in os.listdir(WIDGETS) if f.endswith(".json"))


def _merge(dst, src):
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            _merge(dst[k], v)
        else:
            dst[k] = v
    return dst


def widget(kind, data=None):
    """Копия шаблона виджета из assets/widgets/<kind>.json с новым uid.
    data — частичные изменения data (сливаются вглубь): widget('image', {'settings': {'vals': {...}}})."""
    path = os.path.join(WIDGETS, kind + ".json")
    if not os.path.exists(path):
        raise ValueError(f"нет шаблона «{kind}», есть: {', '.join(widget_kinds())}")
    with open(path, encoding="utf-8") as f:
        w = json.load(f)
    w["uid"] = uid()
    if data:
        _merge(w["data"], data)
    return w


def image(src, size=(1200, 800), alt="", width=100, radius=0, pad=(0, 0), shape=None, zoom=False, align=None):
    """Нативный WidgetImage по шаблону image.json. size — реальные пиксели картинки.
    shape: None/'normal' — обычная, 'round' — круглая (вкладка «Вид»: Обычная/Вписанная/Круглая/С эффектом);
    zoom=True — по клику увеличивается (вкладка «Действие» → «Увеличить картинку», action:"open");
    align: left|center|right (align_x_all). Ссылка/«Вписанная»/«С эффектом» — вручную в панели."""
    vals = {"src": {"datamix": {"img": V}, "file": src, "size": list(size)},
            "alt": ast(alt) if alt else {"datamix": {"ast": V}, "children": []},
            "size_x_all": width, "normalradius": radius}
    if shape:
        vals["type"] = shape
    if zoom:
        vals["action"] = "open"
    if align:
        vals["align_x_all"] = align
    return widget("image", {
        "style": {"vals": {"padTop_x_all": pad[0], "padBottom_x_all": pad[1]}},
        "settings": {"vals": vals}})


def button(label, color_hex=None, radius=None, pad=None, size_pad=None, align=None):
    """Нативный WidgetButton по шаблону button.json (экспорт пользователя).
    Действие (окно, ссылка, прокрутка…) пользователь выбирает сам в панели кнопки — здесь его не трогаем.
    color_hex: свой цвет кнопки (иначе акцент сайта); radius: скругление всех углов;
    pad: (верх, низ) отступы виджета; size_pad: (верт, гориз) внутренние отступы кнопки.
    Демо-alert шаблона (js кнопки и формы во встроенном окне) очищается.
    align: «Положение кнопки» (вкладка «Положение») — "left" | "center" (по умолчанию) | "right" | "full"
    («На всю ширину» родителя; в зеро-контейнере кнопка = ширина слоя). left/full проверены экспортом 12.11.2026."""
    vals = {"contentText": ast(label), "js": ""}
    if align:
        if align not in ("left", "center", "right", "full"):
            raise ValueError("align: left | center | right | full")
        vals["align_x_all"] = align
    if color_hex:
        vals["btnColor"] = dict(color(color_hex), source="self")
    if radius is not None:
        for c in ("TopLeft", "TopRight", "BottomLeft", "BottomRight"):
            vals["borderRadius" + c] = radius
    if size_pad:
        vals.update({"padTop": size_pad[0], "padBottom": size_pad[0], "padLeft": size_pad[1], "padRight": size_pad[1]})
    data = {"settings": {"vals": vals}}
    if pad:
        data["style"] = {"vals": {"padTop_x_all": pad[0], "padBottom_x_all": pad[1]}}
    b = widget("button", data)
    for _, w in _walk({k: b["data"].get(k) for k in ("modal", "sidemenu", "popover")}):
        if w["className"] == "WidgetForm2":  # демо-форма во встроенном окне: нативные поля, заявки уходят штатно
            w["data"]["settings"]["vals"]["js"] = ""
        w["uid"] = uid()
    return b


def link_button(label, size=None, size_md=None, size_sm=None, pad=(0, 0), align="left"):
    """Нативная кнопка-ссылка (как пункты подвала эталонной страницы, samples/good-page): без заливки и отступов,
    текст цвета кнопки (акцент сайта), при наведении фон не появляется. Действие и адрес задаёт пользователь в панели.
    size — размер текста px (textSize / textSizeMd / textSizeSm)."""
    b = button(label, pad=pad, size_pad=(0, 0), align=align)
    v = b["data"]["settings"]["vals"]
    btn_ref = {"btn": {"title": "Цвет кнопки", "link": "data.settings.vals.btnColor"}}
    v["textColor"] = {"datamix": {"color": V}, "source": "special", "special": "btn", "specials": btn_ref}
    v["bgColor_Alpha"] = 0
    v["effectsHoverBgColor_Alpha"] = 0
    v["effectsActiveBgColor_Alpha"] = 0
    for k, s in (("textSize", size), ("textSizeMd", size_md), ("textSizeSm", size_sm)):
        if s is not None:
            v[k] = s
    for e in (b["data"].get("modal") or {}).get("embeds", {}).values():  # демо-заголовок и демо-форма окна: −70 КБ
        if isinstance(e, dict) and "sources" in e:
            e["sources"] = []
    return b


MENU_MOBILE = r"""{{s}} .mm { display: flex; flex-direction: column; align-items: stretch; }
{{s}} .mm-burger { display: flex; }
{{s}} .mm-l1 { display: none; flex-direction: column; align-items: stretch; gap: 0; margin-top: 8px; padding: {{sub_pad}}px;
  background: {{mob_bg}}; border-radius: {{sub_radius}}px; }
{{s}} .mm.is-open .mm-l1 { display: flex; }
{{s}} .mm-l1 > .mm-item + .mm-item { margin-top: {{sub_gap}}px; }
{{s}} .mm-sub, {{s}} .mm-sub .mm-sub { position: static; min-width: 0; margin: {{sub_gap}}px 0 0; padding: 0 0 0 16px;
  background: none; box-shadow: none; border-radius: 0; opacity: 1; visibility: visible; transform: none; display: none; }
{{s}} .mm-sub:before { display: none; }
{{s}} .mm-item.is-open > .mm-sub { display: block; }
{{s}} .mm-arrow:before, {{s}} .mm-sub .mm-arrow:before { transform: rotate(45deg) translate(-2px, -2px); }
{{s}} .mm-item.is-open > .mm-row > .mm-arrow:before { transform: rotate(-135deg) translate(-2px, -2px); }
"""

MENU_CSS = r"""
.mm { position: relative; }
.mm-list, .mm-sub { list-style: none; margin: 0; padding: 0; }
.mm-l1 { display: flex; flex-wrap: wrap; align-items: center; justify-content: {{align}}; gap: 8px {{gap}}px; }
.mm-item { position: relative; }
.mm-row { display: flex; align-items: center; gap: 4px; }
.mm-row > cr-embed, .mm-row > .cont { flex: 1 1 auto; min-width: 0; }
.mm-arrow { flex: 0 0 auto; width: 24px; height: 24px; padding: 0; border: 0; background: none; cursor: pointer;
  color: {{arrow}}; display: inline-flex; align-items: center; justify-content: center; }
.mm-arrow:before { content: ''; width: 7px; height: 7px; border-right: 2px solid currentColor;
  border-bottom: 2px solid currentColor; transform: rotate(45deg) translate(-2px, -2px); transition: transform .2s; }
.mm-sub { position: absolute; z-index: 50; min-width: {{sub_width}}px; padding: {{sub_pad}}px;
  background: {{sub_bg}}; border-radius: {{sub_radius}}px;
  box-shadow: 0 {{sub_shadow/2}}px {{sub_shadow}}px rgba(0, 0, 0, .14);
  opacity: 0; visibility: hidden; transform: translateY(6px); transition: opacity .18s, transform .18s, visibility .18s; }
.mm-sub .mm-item + .mm-item { margin-top: {{sub_gap}}px; }
.mm-l2 { top: 100%; left: -{{sub_pad}}px; margin-top: 10px; }
.mm-l2:before { content: ''; position: absolute; left: 0; right: 0; top: -12px; height: 12px; }
.mm-sub .mm-sub { top: -{{sub_pad}}px; left: 100%; margin-left: {{sub_pad}}px; }
.mm-sub .mm-sub:before { content: ''; position: absolute; top: 0; bottom: 0; left: -{{sub_pad + 4}}px; width: {{sub_pad + 4}}px; }
.mm-sub .mm-arrow:before { transform: rotate(-45deg) translate(-1px, -1px); }
.mm-item.is-open > .mm-sub<% if (trigger == 'hover') { %>, .mm-item:hover > .mm-sub, .mm-item:focus-within > .mm-sub<% } %> {
  opacity: 1; visibility: visible; transform: none; }
.mm-burger { display: none; width: 40px; height: 40px; padding: 9px 8px; border: 0; background: none; cursor: pointer;
  flex-direction: column; justify-content: space-between; margin-left: auto; }
.mm-burger span { display: block; height: 2px; background: {{arrow}}; border-radius: 2px; transition: transform .2s, opacity .2s; }
.mm.is-open .mm-burger span:nth-child(1) { transform: translateY(9px) rotate(45deg); }
.mm.is-open .mm-burger span:nth-child(2) { opacity: 0; }
.mm.is-open .mm-burger span:nth-child(3) { transform: translateY(-9px) rotate(-45deg); }
__MOBILE__
.only-for-editor ~ .mm .mm-sub { position: static; opacity: 1; visibility: visible; transform: none; display: block;
  margin: 6px 0 0; outline: 1px dashed rgba(127, 127, 127, .5); }
.only-for-editor ~ .mm .mm-l1 { align-items: flex-start; }
.only-for-editor ~ .mm .mm-l1 { display: flex; }
"""
MENU_CSS = MENU_CSS.replace("__MOBILE__\n", "".join(
    f"<% if ({cond}) {{ %>\n" + MENU_MOBILE.replace("{{s}}", scr) + "<% } %>\n"
    for scr, cond in ((".screen-xs", "true"), (".screen-sm", "mobile != 'xs'"), (".screen-md", "mobile == 'md'"))))

MENU_JS = r"""
var root = el.querySelector('.mm');
if (!root) return;
var burger = root.querySelector('.mm-burger');
function closeAll(except) {
  root.querySelectorAll('.mm-item.is-open').forEach(function (li) {
    if (!except || !li.contains(except)) li.classList.remove('is-open');
  });
}
root.querySelectorAll('.mm-arrow').forEach(function (btn) {
  btn.addEventListener('click', function (e) {
    e.preventDefault(); e.stopPropagation();
    var li = btn.closest('.mm-item');
    var open = !li.classList.contains('is-open');
    li.parentNode.querySelectorAll(':scope > .mm-item.is-open').forEach(function (s) { if (s !== li) s.classList.remove('is-open'); });
    li.classList.toggle('is-open', open);
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
});
if (burger) burger.addEventListener('click', function (e) {
  e.stopPropagation();
  var open = !root.classList.contains('is-open');
  root.classList.toggle('is-open', open);
  burger.setAttribute('aria-expanded', open ? 'true' : 'false');
});
document.addEventListener('click', function (e) { if (!root.contains(e.target)) { closeAll(); root.classList.remove('is-open'); } });
document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { closeAll(); root.classList.remove('is-open'); } });
"""


def multilevel_menu(tree, size=15, sub_size=None, name="Многоуровневое меню"):
    """Многоуровневое меню (HTML-компонент) из нативных кнопок-ссылок: каждый пункт — link_button() в своём слоте
    (m1, m1_2, m1_2_1 …), код даёт только раскладку, выпадающие панели, стрелки и бургер.
    tree = [("Главная", None), ("Услуги", [("Дизайн", [("Логотипы", None)]), ("Сайты", None)]), …] — глубина любая;
    2-й уровень выпадает вниз, 3-й и глубже — вбок. Адреса пунктов пользователь задаёт в панели каждой кнопки.
    В редакторе все подменю раскрыты пунктиром (флажок «Показать подменю в редакторе»), на сайте скрыты."""
    sub_size = sub_size or max(size - 1, 12)
    sources, names = {}, []

    def build(items, prefix, level):
        out = []
        for i, (label, children) in enumerate(items, 1):
            slot = f"{prefix}{i}"
            names.append(slot)
            sources[slot] = [link_button(label, size=size if level == 1 else sub_size)]
            sub = ""
            if children:
                sub = (f'\n<ul class="mm-sub mm-l{level + 1}">' + build(children, slot + "_", level + 1) + "\n</ul>")
            arrow = '<button class="mm-arrow" type="button" aria-label="Подменю" aria-expanded="false"></button>' \
                if children else ""
            cs = "colorside=\"sub_bg.colorside()\" " if level > 1 else ""
            out.append(f'\n<li class="mm-item{" has-sub" if children else ""}"><div class="mm-row">'
                       f'<cr-embed name="{slot}" {cs}></cr-embed>{arrow}</div>{sub}</li>')
        return "".join(out)

    items_html = build(tree, "m", 1)
    html = ('<% if (edit_open) { %><div class="only-for-editor"></div><% } %>\n'
            '<nav class="mm" aria-label="Меню">\n'
            '<button class="mm-burger" type="button" aria-label="Открыть меню" aria-expanded="false">'
            '<span></span><span></span><span></span></button>\n'
            f'<ul class="mm-list mm-l1">{items_html}\n</ul>\n</nav>')
    variables = [
        var("align", "Выравнивание пунктов", "btngroup", "flex-start", values={"flex-start": "Слева", "center": "По центру", "flex-end": "Справа"}),
        var("gap", "Расстояние между пунктами (px)", "number", 28, min=0, max=120),
        var("arrow", "Цвет стрелок и бургера", "color", color("#333333")),
        var("trigger", "Открывать подменю на компьютере", "btngroup", "hover", values={"hover": "Наведением", "click": "Кликом по стрелке"}),
        var("mobile", "Мобильное меню (бургер) на", "select", "sm",
            values={"xs": "Телефоне", "sm": "Телефоне и планшете", "md": "Телефоне, планшете и ноутбуке"}),
        var("edit_open", "Показать подменю в редакторе", "checkbox", True),
        var("sub_bg", "Фон подменю", "color", color("#ffffff"), tab="sub"),
        var("sub_width", "Мин. ширина подменю (px)", "number", 220, tab="sub", min=120, max=500),
        var("sub_pad", "Внутренний отступ подменю (px)", "number", 16, tab="sub", min=0, max=60),
        var("sub_gap", "Расстояние между пунктами подменю (px)", "number", 10, tab="sub", min=0, max=40),
        var("sub_radius", "Скругление (px)", "number", 10, tab="sub", min=0, max=40),
        var("sub_shadow", "Тень (px)", "number", 24, tab="sub", min=0, max=80),
        var("mob_bg", "Фон мобильного меню", "color", color("#ffffff"), tab="sub"),
    ]
    return component(name, html, MENU_CSS, MENU_JS, variables=variables,
                     tab_list=panel_tabs(("main", "Меню"), ("sub", "Подменю")),
                     embeds=slots(*names), sources=sources)


# ---------- нативные виджеты-контейнеры: колонки, блоки, спойлеры, вкладки, слайдеры, меню, видео (глава 17) ----------
def _txt_embed(content, tag="p", **kw):
    """Текстовое встраивание (embeds типа text, например заголовок спойлера) — AST из text()."""
    t = copy.deepcopy(text(content, tag, **kw)["data"]["text"])
    t.setdefault("datamix", {"html": V})
    t["tplname"] = "text"
    return t


def _cont(sources):
    return {"datamix": {"cont": V}, "sources": list(sources or [])}


def grid(contents, widths=None, base="grid", valign="middle", paddings=None, wrap=None, delimiter=False, pad=None,
         px=None, wrap_sm=None, wrap_md=None, delimiter_width=None, delimiter_style=None, delimiter_opacity=None,
         delimiter_color=None):
    """«Колонки» (WidgetGrid, глава 17): 2–6 колонок (1 импортируется и работает, но в панели её нет).
    contents = [[виджеты колонки 1], [колонки 2], …].
    widths — ширины в % (сумма должна быть 100: при меньшей сумме по бокам остаются пустые поля, ряд центрируется);
      по умолчанию поровну.
    px — режим «В пикселях»: список ширин в px, ровно один элемент None — колонка, которая тянется на остаток
      (`pxwide`). Пример: px=[200, None, 150]. widths тогда не нужен.
    valign: top|middle|bottom. paddings — отступ между колонками: только 0, 10, 20, 30, 40 (у других значений нет CSS,
      на сайте получается 20). Отступ только горизонтальный: после переноса колонки идут вплотную друг под другом.
    wrap / wrap_sm / wrap_md — переносить колонки в столбик на телефоне / планшете / ноутбуке. Флажки не наследуются:
      каждое устройство включается отдельно. На десктопе перенести нельзя.
    delimiter — вертикальная линия между колонками (после переноса скрывается); delimiter_width 0–5 px,
      delimiter_style solid|dotted|dashed|double, delimiter_opacity 0–1, delimiter_color — color(...)."""
    w = widget(base)
    n = len(contents)
    if not 1 <= n <= 6:
        raise ValueError("колонок от 1 до 6")
    d = w["data"]
    v = d["settings"]["vals"]
    if px is not None:
        if len(px) != n or [x is None for x in px].count(True) != 1:
            raise ValueError("px: по ширине на колонку и ровно одна None (тянущаяся колонка)")
        v["measure"] = "px"
        v["pxwide"] = px.index(None)
        widths = widths or [100 / n] * n
        d["grid"] = [{"show": i < n, "width": widths[i] if i < n else 25,
                      "pxwidth": (px[i] or 50) if i < n else 50} for i in range(6)]
    else:
        widths = list(widths or [100 / n] * n)
        if len(widths) != n:
            raise ValueError("widths и contents разной длины")
        if abs(sum(widths) - 100) > 0.5:
            raise ValueError(f"сумма widths = {sum(widths)}, нужно 100")
        v["measure"] = "%"
        d["grid"] = [{"show": i < n, "width": widths[i] if i < n else 25, "pxwidth": 50} for i in range(6)]
    d["conts"] = [_cont(contents[i] if i < n else []) for i in range(6)]
    v["colsCount"] = n
    v["valign"] = valign
    if paddings is not None:
        if paddings not in (0, 10, 20, 30, 40):
            raise ValueError("paddings: только 0, 10, 20, 30, 40")
        v["paddings"] = paddings
    if wrap is not None:
        v["wrap"] = wrap
    if wrap_sm is not None:
        v["smwrap"] = wrap_sm
    if wrap_md is not None:
        v["mdwrap"] = wrap_md
    v["delimiterEnable"] = delimiter
    if delimiter_width is not None:
        v["delimiterWidth"] = delimiter_width
    if delimiter_style is not None:
        v["delimiterStyle"] = delimiter_style
    if delimiter_opacity is not None:
        v["delimiterOpacity"] = delimiter_opacity
    if delimiter_color is not None:
        v["delimiterColor"] = delimiter_color
    return w


def block(contents, look=1):
    """«Блок» (WidgetElement): карточка-контейнер с оформлением. look 1 — без фона; 2 — лёгкий фон; 3 — фон;
    4 — фон + тень; 5 — рамка + тень; 6 — толстая рамка цвета сайта. Содержимое — виджеты внутри."""
    w = widget("block" if look == 1 else f"block{look}")
    w["data"]["cont"] = _cont(contents)
    return w


def spoiler(title, content, expanded=False, variant=1, **title_kw):
    """«Спойлер» (WidgetSpoiler): заголовок-текст (встраивание header) и раскрывающееся содержимое (container).
    variant: 1 — шеврон справа, 2 — круглая кнопка +/− на рамке, 3 — линия под заголовком и стрелка слева."""
    w = widget({1: "spoiler", 2: "spoiler2", 3: "spoiler3"}[variant])
    w["data"]["embeds"] = {"header": _txt_embed(title, **title_kw), "container": dict(_cont(content), tplname="cont")}
    w["data"]["expanded"] = expanded
    return w


def _variant(w, family, variant):
    """Накладывает на базовый шаблон внешний вид variant (HTML, CSS, настройки панели) из assets/widgets_variants.json."""
    if variant == 1:
        return w
    with open(os.path.join(ASSETS, "widgets_variants.json"), encoding="utf-8") as f:
        v = json.load(f)[family].get(str(variant))
    if v is None:
        raise ValueError(f"нет варианта {variant} у «{family}»")
    w["data"]["settings"]["vals"].update(copy.deepcopy(v))
    return w


def _slides_widget(family, variant, items, current=0, label_default="Слайд", **opts):
    w = _variant(widget(family), family, variant)
    d = w["data"]
    proto = d["template"]
    slides, names = [], []
    for i, it in enumerate(items):
        label, sources = it if isinstance(it, tuple) else (f"{label_default} {i + 1}", it)
        sl = copy.deepcopy(proto)
        sl["cont"] = _cont(sources)
        if "label" in sl:
            sl["label"]["html"] = ast(label)
        slides.append(sl)
        names.append({"value": label, "lock": False, "name": label})
    d["slides"] = slides
    d["current"] = current
    d["settings"]["vals"]["slides"] = names
    d["settings"]["vals"].update(opts)
    return w


def tabs(items, *more, variant=1, current=0, **opts):
    """«Вкладки» (WidgetTabs). items = [("Название вкладки", [виджеты]), …]. variant 1–11 (внешний вид из панели «Вкладки»).
    opts → settings.vals: auto (автопереключение), pause (мс), loop, touch (свайп), fixheight, animated.
    Вызов с парами строк — tabs(('main','Главные'), ('look','Оформление')) — это вкладки панели (panel_tabs)."""
    if isinstance(items, tuple) and len(items) == 2 and all(isinstance(x, str) for x in items):
        return panel_tabs(items, *more)
    if more:
        raise TypeError("tabs(items, variant=…) — variant передавай по имени")
    return _slides_widget("tabs", variant, items, current, "Вкладка", **opts)


def slider(items, variant=1, current=0, **opts):
    """«Слайдер» (WidgetSlider). items = [[виджеты слайда], …] или [("Название", [виджеты]), …].
    opts: auto, pause (мс), loop, touch, fixheight, animated."""
    return _slides_widget("slider", variant, items, current, "Слайд", **opts)


def menu(items, base="menu", new_window=False):
    """«Меню» (WidgetMenu), new_window — открывать ссылки в новом окне (иначе в том же, для якорей #…). items = [("Текст пункта", "https://…"), …]. Пункт — WidgetButton в cells.cont.sources
    (так хранит живой редактор; формат Sources.widgets с cells.ibs редактор не показывает). Общий вид пунктов —
    в настройках меню; действие и подменю пользователь меняет в панели пункта."""
    w = widget(base)
    cells = w["data"]["cells"]
    proto = cells["cont"]["sources"][0]
    out = []
    for label, url in items:
        b = copy.deepcopy(proto)
        b["uid"] = uid()
        v = b["data"]["settings"]["vals"]
        v["contentText"] = ast(label)
        v["link"] = ast(url)
        v["action"] = "linknew" if new_window else "link"  # linknew — в новом окне (target=_blank), link — в том же
        out.append(b)
    cells["cont"]["sources"] = out
    return w


_SOC_VARIANTS = {  # внешний вид «Сервисов» (4 шаблона редактора): поверх socials1/share1
    1: {},
    2: {"borderWidthTop": 0, "borderWidthBottom": 0, "borderWidthLeft": 0, "borderWidthRight": 0,
        "borderRadiusTopLeft": 25, "borderRadiusTopRight": 25, "borderRadiusBottomLeft": 25,
        "borderRadiusBottomRight": 25, "inner_paddings": 10},
    3: {"borderWidthTop": 0, "borderWidthBottom": 0, "borderWidthLeft": 0, "borderWidthRight": 0,
        "bg": "transparent", "size": 25, "inner_paddings": 8},
    4: {"borderWidthTop": 2, "borderWidthBottom": 2, "borderWidthLeft": 2, "borderWidthRight": 2,
        "borderRadiusTopLeft": 25, "borderRadiusTopRight": 25, "borderRadiusBottomLeft": 25,
        "borderRadiusBottomRight": 25, "bg": "white", "inner_paddings": 8}}


def socials(links, variant=1, size=None, new_window=True):
    """«Ссылки на социальные сети» (WidgetSocials, панель «Сервисы»). links = [("vk", "https://vk.com/…"), …];
    сети: tw (X), vk, fb (другие названия сетей редактора не сверялись [?]). variant 1–4: квадраты, круги,
    без фона, контур. size — размер значков (px)."""
    w = widget("socials")
    v = w["data"]["settings"]["vals"]
    v.update(copy.deepcopy(_SOC_VARIANTS[variant]))
    if size:
        v["size"] = size
    v["variables"] = [{"link": u, "type": t} for t, u in links]
    v["action"] = "_blank" if new_window else "_self"
    return w


def share(networks=("fb", "tw", "vk"), variant=1, size=None):
    """«Кнопки «поделиться»» (WidgetSocial): счётчики репостов. networks — fb, tw, vk. variant 1–4."""
    w = widget("share")
    v = w["data"]["settings"]["vals"]
    v.update(copy.deepcopy(_SOC_VARIANTS[variant]))
    if size:
        v["size"] = size
    v["variables"] = [{"type": t} for t in networks]
    return w


def video(url, service=None, autoplay=False, loop=False, width=None, align="center"):
    """«Видео» (WidgetVideo): YouTube или Vimeo по ссылке. width — ширина в px (строка в панели) или None (как в шаблоне)."""
    w = widget("video")
    v = w["data"]["settings"]["vals"]
    service = service or ("vimeo" if "vimeo" in url else "youtube")
    v["videoService"] = service
    v["videoYoutubeSrc" if service == "youtube" else "videoVimeoSrc"] = ast(url)
    v.update({"videoAutoplay": autoplay, "videoLoop": loop, "align": align})
    if width:
        v["width"] = str(width)
    return w


def video_button(url, size=None, align="center", color_hex=None):
    """«Кнопка-видео» (WidgetVideoButton, шаблон videobtn1): круглая кнопка play, по клику видео открывается в окне.
    size — диаметр кнопки (px), align — left|center|right."""
    w = widget("videobtn")
    d = w["data"]
    vid = d["modal"]["embeds"]["container"]["sources"][0]
    v = vid["data"]["settings"]["vals"]
    service = "vimeo" if "vimeo" in url else "youtube"
    v["videoService"] = service
    v["videoYoutubeSrc" if service == "youtube" else "videoVimeoSrc"] = ast(url)
    vid["uid"] = uid()
    for x in d["settings"]["vals"]["variables"]:
        if x["macros"] == "btnsize" and size:
            x["value"] = size
        if x["macros"] == "align":
            x["value"] = align
        if x["macros"] == "color" and color_hex:
            x["value"] = dict(color(color_hex), source="self")
    return w


def hamburger(items, mobile=None, expanded=False):
    """«Меню-гамбургер» (WidgetHamburger): container — меню для широких экранов, xscontainer — для телефона.
    items — виджеты в container (обычно [menu([...])]); mobile — виджеты в xscontainer (по умолчанию пусто)."""
    w = widget("hamburger")
    e = w["data"]["embeds"]
    e["container"]["sources"] = list(items)
    e["xscontainer"]["sources"] = list(mobile or [])
    w["data"]["expanded"] = expanded
    return w


# ---------- формы с отправкой в заявки ----------
LEAD_JS = open(os.path.join(HERE, "lead_form.js"), encoding="utf-8").read()


def lead_form(fields_component, form_name="Заявка с сайта", form_id="lead-form",
              after="msg", msg="Спасибо!\nВаша заявка отправлена.\nВ ближайшее время мы с Вами свяжемся!",
              url="/thankyou"):
    """Пустая форма Креатиума (WidgetForm2), внутри — компонент с кастомными полями.
    Компонент должен использовать LEAD_JS (или свой JS по тем же правилам)."""
    f = _load("form-base.json")
    f["uid"] = uid()
    v = f["data"]["settings"]["vals"]
    v.update({"js": "", "addhtml": "", "formname": ast(form_name), "after": after,
              "msg": ast(msg), "url": ast(url), "align": "full"})
    f["data"]["style"]["vals"] = {"padTop_x_all": 0, "padBottom_x_all": 0, "id": ast(form_id)}
    f["data"]["slides"][0]["cont"]["sources"] = [fields_component]
    f["data"]["current"] = 0
    return f


# ---------- форма-фильтр каталога (глава 45 справочника) ----------
# Стандартная форма с «Действие формы: Фильтр» не создаёт заявку: при отправке она переходит по адресу
# и дописывает к нему ?<переменная>=<значение> полей. Блоки таблицы читают эти параметры фильтрами
# tfilter(..., url_param("<переменная>")), поля — «Предзаполнение» из той же переменной адресной строки.
FIELD_KINDS = {"select": "fieldselect", "text": "fieldtext", "number": "fieldnumber", "slider": "fieldslider",
               "checkboxes": "fieldcheckboxlist", "radio": "fieldradiolist", "hidden": "fieldhidden"}


def _renew_uids(node):
    if isinstance(node, dict):
        if "uid" in node:
            node["uid"] = uid()
        for v in node.values():
            _renew_uids(v)
    elif isinstance(node, list):
        for v in node:
            _renew_uids(v)
    return node


def form_field(kind, label, var, options=None, prefill=True, required=False, hide_label=False, field_id="",
               empty_text="", min=None, max=None, step=None):
    """Штатное поле формы (WidgetField) для формы-фильтра. kind: select | text | number | slider | checkboxes |
    radio | hidden. var — имя параметра адресной строки (латиница, цифры, _; с буквы).
    - Списки (select/radio/checkboxes): var пишется в «Имя второй переменной (текстовой)» (`variable2`) — в адрес
      уходит ТЕКСТ варианта (?kind=Баня). «Имя переменной» (`variable`) у списков — номер варианта 0,1,2 (для
      калькулятора), для фильтра по тексту колонки не годится. options — тексты вариантов.
    - text/number/slider/hidden: var — «Имя переменной» (`variable`).
    - Числа фильтра лучше делать kind="text": пустое текстовое поле не попадает в адрес («Удалять пустые
      параметры»), а «Количество» (number) отправляет 0 → фильтр «цена ≤ 0» прячет все записи (проверено 13.11.2026).
    - checkboxes: отмеченные уходят одним параметром «Брус, Кирпич» → в блоках условие «Один из вариантов».
    - radio: повторный клик снимает выбор. slider: min/max/step; значение уходит всегда (с min), годится для «от».
    - Повторная отправка ДОПИСЫВАЕТ параметры к адресу, сервер берёт последнее значение; очищенное поле
      уходит как «имя=» и снимает свой фильтр (всё проверено 13.11.2026, гл. 45).
    prefill=True — «Предзаполнение» → «Адресная строка» с той же переменной: после перехода поле показывает
    выбранное значение (на сайте применяется, когда форма инициализируется — с задержкой, лениво).
    empty_text — у select «Текст пустого варианта» (`select_text`, например «Любой»): у этого варианта value
    пустое, поэтому он не попадает в адрес и фильтр не действует (проверено)."""
    if kind not in FIELD_KINDS:
        raise ValueError(f"kind: {', '.join(FIELD_KINDS)}")
    f = _renew_uids(widget(FIELD_KINDS[kind]))
    v = f["data"]["settings"]["vals"]
    v.update({"text": label, "required": required, "hidename": hide_label, "id": field_id})
    if kind in ("select", "radio", "checkboxes"):
        v["variable"], v["variable2"] = "", var
        if kind == "select":
            v["select_text"] = empty_text
        if options:
            tpl = {k: x for k, x in v["list"][0].items()}
            v["list"] = [dict(copy.deepcopy(tpl), text=o, value=i, name=f"Вариант {i + 1}")
                         for i, o in enumerate(options)]
            if kind != "select":
                f["data"]["value"][v["type"]] = [False] * len(options)
    else:
        v["variable"], v["variable2"] = var, ""
    for k, x in (("min", min), ("max", max), ("step", step)):
        if x is not None:
            v[k] = str(x)  # в шаблоне строки
    if kind == "slider" and min is not None:
        f["data"]["value"]["slider"] = str(min)
    v["prefill_enable"] = bool(prefill)
    v["prefill"] = {"datamix": {"ast": V}, "children": [url_param(var)] if prefill else []}
    return f


def filter_form(fields, title="Фильтр", button_label="Показать", url="", form_id="catalog-filter",
                urlauto=True, urlclean=True):
    """Стандартная форма Креатиума с действием «Фильтр» (не заявка — исключение из правила «формы в заявки»).
    fields — form_field(...). url — «Адрес для перенаправления»: "" = остаться на текущей странице (параметры
    дописываются к её текущему адресу), иначе путь страницы каталога ("/catalog"). Шаблонный `/thankyou`
    здесь не подходит. urlauto — «Добавлять к адресу значения переменных из полей»; urlclean — «Удалять из адреса
    пустые параметры». Проверено на предпросмотре 13.11.2026 (глава 45)."""
    f = _renew_uids(widget("form"))
    v = f["data"]["settings"]["vals"]
    v.update({"action": "filter", "url": ast(url), "urlauto": urlauto, "urlclean": urlclean, "js": "",
              "addhtml": "", "align": "full", "formname": ast(title or "Фильтр")})
    f["data"]["style"]["vals"]["id"] = ast(form_id)
    src = f["data"]["slides"][0]["cont"]["sources"]
    head, btn = src[0], src[-1]
    btn["data"]["settings"]["vals"]["contentText"] = ast(button_label)
    btn["data"]["settings"]["vals"]["js"] = ""
    head["data"]["text"]["html"]["children"] = [{"type": "Code", "code": f"<strong>{title}</strong>"}] if title else []
    f["data"]["slides"][0]["cont"]["sources"] = ([head] if title else []) + list(fields) + [btn]
    f["data"]["current"] = 0
    return f


# ---------- зеро-блоки (глава 14 справочника) ----------
# Шаблоны — assets/zero.json: экспорты пользователя + встроенные шаблоны редактора (Sources.layers).
# Холст (измерено в редакторе): lg 1200, md 960, sm 720 (планшет), xs 320 px — не ширины контента сайта
# (1170/962/738/290). Устройства и ширины контента включаются в «Адаптивности» (globals.screens / screenSizes).
# axis.auto: «Авто» — слой привязан к ближайшей стороне и смещается от неё при адаптации; генератор пишет «Ручную».
# x/y отсчитываются от точки origin=(axis.x, axis.y) элемента до той же точки холста:
#   left/top — от левого верхнего угла; right/bottom — от правого/нижнего края (обычно отрицательные);
#   center/middle — от центра (центр элемента минус центр холста).
ZERO_CANVAS = {"lg": 1200, "md": 960, "sm": 720, "xs": 320}
ZERO_OVERRIDE_KEYS = ["axis", "x", "y", "width", "height", "rotate", "overflow", "pointer"]
ZERO_ORIGINS_X = ("left", "center", "right")
ZERO_ORIGINS_Y = ("top", "middle", "bottom")


def _zero():
    return _load("zero.json")


def _px(v):
    """Число -> px; строка "50%" -> проценты (кнопка «px/%» у полей X, Y, Ширина, Высота, гл. 43):
    x и ширина — % ширины оси слоя (холст брейкпоинта или окно при wide=True), y и высота — % высоты холста."""
    if isinstance(v, str) and v.strip().endswith("%"):
        return {"value": float(v.strip()[:-1]), "unit": "%"}
    return {"value": v, "unit": "px"}


def _axis(origin=None, wide=False, auto=False):
    ox, oy = origin or ("left", "top")
    if ox not in ZERO_ORIGINS_X or oy not in ZERO_ORIGINS_Y:
        raise ValueError(f"origin: x из {ZERO_ORIGINS_X}, y из {ZERO_ORIGINS_Y}")
    return {"auto": bool(auto), "x": ox, "y": oy, "wide": bool(wide)}


def _geom(x, y, w=None, h=None, origin=None, wide=False, auto=False):
    g = {"axis": _axis(origin, wide, auto), "x": _px(x), "y": _px(y)}
    if w is not None:
        g["width"] = _px(w)
    if h is not None:
        g["height"] = _px(h)
    return g


def _new_uids(node):
    for _, w in _walk(node):
        w["uid"] = uid()
    return node


def image_size(url, default=None):
    """Реальные (ширина, высота) картинки по URL: читает заголовок PNG/GIF/JPEG/WebP.
    Креатиум рисует картинку по её настоящим пропорциям, поэтому size должен быть верным."""
    import struct
    import urllib.request
    try:
        req = urllib.request.Request(url if not url.startswith("//") else "https:" + url,
                                     headers={"User-Agent": "Mozilla/5.0"})
        b = urllib.request.urlopen(req, timeout=20).read()
    except Exception:
        if default:
            return default
        raise
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    if b[:6] in (b"GIF87a", b"GIF89a"):
        return struct.unpack("<HH", b[6:10])
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        c = b[12:16]
        if c == b"VP8X":
            return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
        if c == b"VP8L":
            v = int.from_bytes(b[21:25], "little")
            return (v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1
        if c == b"VP8 ":
            w, h = struct.unpack("<HH", b[26:30])
            return w & 0x3FFF, h & 0x3FFF
    if b[:2] == b"\xff\xd8":
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF:
                i += 1
                continue
            m = b[i + 1]
            if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    if default:
        return default
    raise ValueError(f"не удалось определить размер картинки {url}")


ZERO_BPS = ("md", "sm", "xs")
_BP_KEYS = {"x", "y", "w", "h", "origin", "wide", "auto", "rotate", "overflow", "pointer", "visible"}


def _apply_extra(g, rotate=None, overflow=None, pointer=None, visible=None):
    if rotate is not None:
        g["rotate"] = {"value": rotate, "unit": "deg"}
    if overflow is not None:
        g["overflow"] = bool(overflow)      # True = «Показать», False = «Скрывать»
    if pointer is not None:
        g["pointer"] = bool(pointer)        # True = курсор «Обычный», False = «Сквозной» (клики насквозь)
    if visible is not None:
        g["visible"] = bool(visible)        # «Устройства»: показывать ли слой на этом брейкпоинте


def zero_layer(kind, x, y, w=None, h=None, origin=None, wide=False, auto=False, rotate=None,
               overflow=None, pointer=None, mirror=None, hidden_on=(), md=None, sm=None, xs=None,
               name=None, sources=None):
    """Слой зеро-блока по шаблону assets/zero.json["layers"][kind].
    kind: text | image | icon | rectangle | figure | html | html_fixed | container | video | map | glass | group.
    origin=("right", "bottom") — «Начало координат»; wide=True — «Контейнер: Окно» (иначе «Секция»);
    auto=True — «Привязка: Авто» (редактор сам меняет сторону при перетаскивании; на сайте = «Ручная» с тем же origin); rotate — градусы; overflow=False — «Скрывать»; pointer=False — «Сквозной»;
    mirror="h" | "v" | "hv" — отражение; hidden_on=("xs",) — скрыть на брейкпоинтах («Устройства»).
    md / sm / xs = dict(x, y, w, h, origin, rotate, overflow, pointer, visible) — свои значения на брейкпоинте
    (только переданные ключи, остальное с десктопа). sources — содержимое cont.sources (для container)."""
    t = _zero()["layers"]
    if kind not in t:
        raise ValueError(f"нет слоя «{kind}», есть: {', '.join(t)}")
    L = t[kind]
    L["lg"] = _geom(x, y, w, h, origin, wide, auto)
    _apply_extra(L["lg"], rotate, overflow, pointer, False if "lg" in hidden_on else None)
    if name:
        L["name"] = name
    if sources is not None:
        L["cont"]["sources"] = sources
    if mirror:
        L["mirror"] = {"horizontal": "h" in mirror, "vertical": "v" in mirror}
    for bp, d in (("md", md), ("sm", sm), ("xs", xs)):
        d = dict(d or {})
        if bp in hidden_on:
            d["visible"] = False
        if not d:
            continue
        bad = set(d) - _BP_KEYS
        if bad:
            raise ValueError(f"{bp}: неизвестные ключи {bad}, можно {sorted(_BP_KEYS)}")
        g = _geom(d.get("x", x), d.get("y", y), d.get("w"), d.get("h"),
                  d.get("origin", origin), d.get("wide", wide), d.get("auto", auto))
        ov = {k: False for k in ZERO_OVERRIDE_KEYS}
        ov.update({"x": "x" in d, "y": "y" in d, "width": "w" in d, "height": "h" in d,
                   "axis": any(k in d for k in ("origin", "wide", "auto")), "rotate": "rotate" in d,
                   "overflow": "overflow" in d, "pointer": "pointer" in d})
        L[bp] = {"override": ov, **g}
        _apply_extra(L[bp], d.get("rotate"), d.get("overflow"), d.get("pointer"), d.get("visible"))
    return _new_uids(L)


def z_text(content, x, y, w, tag="p", size=None, leading=None, tracking=None, font=None, align=None,
           size_xs=None, align_xs=None, color_hex=None, size_md=None, size_sm=None,
           align_md=None, align_sm=None, **opts):
    """Текстовый слой (type=text). Высота считается сама по тексту — h не задаётся.
    Цвет по умолчанию — контрастный к ФОНУ СЕКЦИИ (не к прямоугольнику под текстом!):
    текст на тёмной плашке в светлой секции станет тёмным — задавай color_hex или bg секции.
    opts — как у zero_layer: origin, rotate, mirror, hidden_on, md/sm/xs, name…"""
    opts.setdefault("name", content[:30])
    L = zero_layer("text", x, y, w, **opts)
    L["text"] = text(content, tag, size=size, leading=leading, tracking=tracking, font=font, align=align,
                     size_xs=size_xs, align_xs=align_xs, size_md=size_md, size_sm=size_sm,
                     align_md=align_md, align_sm=align_sm)["data"]["text"]
    if color_hex:
        for bp in ("lg", "md", "sm", "xs"):
            L["text"][bp]["color"] = dict(color(color_hex), source="self", inherit=False, opacity=1)
    return L


def z_image(src, x, y, w, h=None, size=None, **opts):
    """Картинка (LayerImage). Креатиум рисует её по НАСТОЯЩИМ пропорциям файла (проверено):
    неверный size → картинка вылезает за слой. size=None — размер читается из файла (image_size).
    h и высоты на брейкпоинтах по умолчанию — по пропорциям."""
    if size is None:
        size = image_size(src)
    ratio = size[1] / size[0]
    if h is None:
        h = round(w * ratio, 2)
    for bp in ZERO_BPS:
        d = opts.get(bp)
        if d and "w" in d and "h" not in d:
            d["h"] = round(d["w"] * ratio, 2)
    opts.setdefault("name", "Картинка")
    L = zero_layer("image", x, y, w, h, **opts)
    L["cont"]["sources"][0]["data"]["image"]["vals"]["src"].update(
        {"file": src, "size": [str(size[0]), str(size[1])]})
    L["cont"]["sources"][0]["data"]["image"]["vals"]["src"].pop("legacy_pack", None)
    return L


def z_rect(x, y, w, h, color_hex="#ffffff", alpha=1, radius=None, border_color=None, border_width=1, **opts):
    """Прямоугольник (LayerRectangle): фон цветом, скругление radius (px), рамка border_color/border_width.
    Ключи стилей — как у виджета: borderRadius, borderWidth, borderStyle, borderColor (шаблоны редактора)."""
    opts.setdefault("name", "Прямоугольник")
    L = zero_layer("rectangle", x, y, w, h, **opts)
    vals = L["cont"]["sources"][0]["data"]["style"]["vals"]
    vals.update({"bgType": "color", "bgColor": dict(color(color_hex), source="self"), "bgColor_Alpha": alpha})
    if radius is not None:
        vals["borderRadius"] = radius
    if border_color is None:
        vals.pop("borderStyle", None)
        vals.pop("borderColor", None)
    else:
        vals.update({"borderStyle": "solid", "borderWidth": border_width,
                     "borderColor": dict(color(border_color), source="self")})
    return L


def z_figure(path, box, x, y, w, h, color_hex=None, **opts):
    """Векторная фигура (LayerFigure): path — SVG path в координатах box=(ширина, высота).
    color_hex=None — акцент сайта (source=global)."""
    opts.setdefault("name", "Вектор")
    L = zero_layer("figure", x, y, w, h, **opts)
    d = L["cont"]["sources"][0]["data"]
    d.update({"left": 0, "top": 0, "width": box[0], "height": box[1], "path": path})
    if color_hex:
        d["settings"]["vals"]["color"] = dict(color(color_hex), source="self")
    return L


def z_html(name, html, css="", x=0, y=0, w=300, h=200, variables=None, tab_list=None, js="",
           sources=None, height_mode="auto", lazy=True, **opts):
    """HTML-слой (LayerMetaHtml) — как HTML-компонент: настройки, JS, встраивания [[слот]] (проверено на сайте).
    height_mode="auto" — «HTML с автоматической высотой» (высота по содержимому);
    "fixed" — «с фиксированной высотой» (высота слоя h, корень растягивай: position:absolute; width/height:100%).
    JS выполняется только на опубликованной странице и по умолчанию лениво — когда слой появляется на экране.
    sources={"слот": [виджеты]} — содержимое [[слот]]ов."""
    opts.setdefault("name", name)
    L = zero_layer("html" if height_mode == "auto" else "html_fixed", x, y, w, h, **opts)
    src = L["cont"]["sources"][0]
    v = src["data"]["settings"]["vals"]
    embeds = _auto_embeds(html)
    v.update({"name": name, "html": html, "css": css, "variables": variables or [],
              "tabs": tab_list or [{"id": "main", "name": "Главные"}], "embeds": embeds,
              "meta_js": js, "meta_js_lazy": bool(lazy)})
    src["data"]["embeds"] = _embeds_data(embeds, sources)
    src["data"]["height_mode"] = height_mode
    return L


def z_container(widgets, x, y, w, **opts):
    """Контейнер: любые обычные виджеты Креатиума (button(), lead_form(), component(), text()…).
    Высота — по содержимому."""
    opts.setdefault("name", "Контейнер")
    return zero_layer("container", x, y, w, sources=list(widgets), **opts)


def z_video(url, x, y, w=480, h=270, autoplay=False, loop=False, **opts):
    """Видео (LayerVideo): YouTube или Vimeo по ссылке."""
    opts.setdefault("name", "Видео")
    L = zero_layer("video", x, y, w, h, **opts)
    v = L["cont"]["sources"][0]["data"]["settings"]["vals"]
    service = "vimeo" if "vimeo.com" in url else "youtube"
    v.update({"videoService": service, "videoAutoplay": autoplay, "videoLoop": loop})
    v["videoVimeoSrc" if service == "vimeo" else "videoYoutubeSrc"] = ast(url)
    return L


def z_map(lat, lon, x, y, w=400, h=300, zoom=14, service="yandex", **opts):
    """Карта (LayerMap) с меткой в точке lat, lon. service: yandex | google (google нужен ключ google_api [?])."""
    opts.setdefault("name", "Карта")
    L = zero_layer("map", x, y, w, h, **opts)
    v = L["cont"]["sources"][0]["data"]["settings"]["vals"]
    v["service"] = service
    for s in ("yandex", "google"):
        v[s].update({"center": [lat, lon], "point": [lat, lon], "zoom": zoom})
    return L


def z_glass(x, y, w, h, color_hex=None, opacity=None, blur=None, radius=None, border_hex=None,
            border_opacity=None, border_width=None, shadow_size=None, shadow_opacity=None, **opts):
    """«Стекло» из «Эффектов» — HTML-слой с backdrop-filter: blur. Параметры — значения его настроек в панели:
    color_hex/opacity (0–100) — заливка, blur (0–40), radius (0–100), border_hex/border_opacity/border_width,
    shadow_size (0–40)/shadow_opacity. По умолчанию цвет контрастный к фону секции, opacity 30, blur 5, radius 20."""
    opts.setdefault("name", "Стекло")
    L = zero_layer("glass", x, y, w, h, **opts)
    vals = {"color": color_hex and dict(color(color_hex), source="self"), "opacity": opacity, "blur": blur,
            "radius": radius, "border_color": border_hex and dict(color(border_hex), source="self"),
            "border_opacity": border_opacity, "border_width": border_width, "shadow_size": shadow_size,
            "shadow_opacity": shadow_opacity}
    for var_ in L["cont"]["sources"][0]["data"]["settings"]["vals"]["variables"]:
        if vals.get(var_["macros"]) is not None:
            var_["value"] = vals[var_["macros"]]
    return L


def z_group(layers, x, y, h, **opts):
    """Группа (LayerGroup): слои внутри двигаются вместе; их координаты — от левого верхнего угла группы.
    Ширина группы в JSON не хранится (считается по слоям), h — высота группы."""
    opts.setdefault("name", "Группа")
    L = zero_layer("group", x, y, None, h, **opts)
    g = L["cont"]["sources"][0]["data"]
    g["layers"] = _index_layers(layers)
    g["grid"] = _zero_grid({"lg": h})
    return L


def _index_layers(layers):
    """Порядок в списке = порядок наложения: последний слой — поверх всех (проверено: панель «Слои»
    показывает его первым). index = позиция, sort = index + 1."""
    out = []
    for i, L in enumerate(layers):
        L = dict(L)
        L.pop("index", None)
        if i:
            L["index"] = i  # у первого слоя index в экспортах отсутствует (= 0)
        L["sort"] = i + 1
        out.append(L)
    return out


def _heights(height, height_xs):
    """height: число (lg) или dict(lg=…, md=…, sm=…, xs=…). Без значения брейкпоинт берёт высоту старшего."""
    h = dict(height) if isinstance(height, dict) else {"lg": height}
    if height_xs is not None:
        h["xs"] = height_xs
    return h


def _zero_grid(h):
    return {bp: {"override": {"height": True}, "height": _px(v)} for bp, v in h.items()}


def _virtual(h):
    out, last = {}, h["lg"]
    for bp in ("lg", "md", "sm", "xs"):
        last = h.get(bp, last)
        out[bp] = last
    return out


def zero_section(layers, height=600, height_xs=None, bg=None):
    """Зеро-секция (SectionZero) — вставляется на уровне секций.
    height: число или dict(lg=…, md=…, sm=…, xs=…) — своя высота холста на брейкпоинтах.
    bg='#hex' — фон через стили секции (тогда контрастный текст считается от него), ключи как у обычной секции (проверено импортом и на сайте)."""
    s = _zero()["section_zero"]
    s["uid"] = uid()
    s["data"]["layers"] = _index_layers(layers)
    h = _heights(height, height_xs)
    s["data"]["grid"] = _zero_grid(h)
    if bg:
        s["data"]["style"]["vals"].update({"bgType": "color", "bgColor": dict(color(bg), source="self", router="color"),
                                            "bgColor_Alpha": 1})
    s["virtualHeight"] = _virtual(h)
    return s


def zero_widget(layers, height=400, height_xs=None):
    """Зеро-слой (WidgetZero) — виджет внутри обычной секции; холст = ширина контейнера секции (проверено на сайте):
    lg 1140, md 940, sm 720, xs = окно − 30 (резиновый). Сетка — z_cols(bp, widget=True), не 1200!
    height: число или dict(lg=…, md=…, sm=…, xs=…)."""
    w = _zero()["widget_zero"]
    w["uid"] = uid()
    w["data"]["layers"] = _index_layers(layers)
    w["data"]["grid"] = _zero_grid(_heights(height, height_xs))
    return w


CONDITION_TYPES = ("is", "is not", "contains", "does not contain", "is empty", "is not empty", "starts with",
                   "ends with", "in", "equal", "not equal", "higher than", "lower than", "higher than or equal",
                   "lower than or equal")


def condition(*items, op="and"):
    """«Видимость при условии» (showCondition) секции, виджета или слоя зеро. items — кортежи
    (operand1, type, operand2) или строка-формула ("formula", "1 > 2"). Операнд — строка или узел {x}
    (url_param("promo")). type — с ПРОБЕЛАМИ: "is", "is not", "in" (список через запятую), "higher than"…
    Текст сравнивается без учёта регистра; считается на сервере при каждом запросе (гл. 44).
    op="or" — «Любое из условий». «Сложное условие» и «группа условий» в редакторе не реализованы."""
    conds = []
    for it in items:
        if it[0] == "formula":
            conds.append({"type": "formula", "formula": it[1]})
            continue
        a, t, b = it
        if t not in CONDITION_TYPES:
            raise ValueError(f"type условия: {CONDITION_TYPES}")
        conds.append({"operand1": ast([a]), "type": t, "operand2": ast([b] if b is not None else [])})
    return {"datamix": {"condition": V}, "operator": op, "conditions": conds}


def plain_section(widgets, pad=(60, 90), bg=None, pad_md=None, pad_sm=None, pad_xs=None,
                  fullwidth=False, fullheight=False, align="middle", fixation=None, anchor=None,
                  hidden_on=(), guests=True, members=True, show_if=None):
    """Обычная секция (SectionClear) с виджетами подряд — например [zero_widget(...)].
    pad=(сверху, снизу) — «Отступы» для всех устройств (0–300); pad_md / pad_sm / pad_xs=(сверху, снизу) — свои
    значения на устройстве (None в паре — не задавать). ВНИМАНИЕ: устройство без своего значения берёт значение
    «для всех устройств», а НЕ соседнего устройства (проверено на сайте, гл. 44): pad_md не влияет на планшет.
    fullwidth — «Растянуть по ширине экрана» (контейнер на всю ширину окна); fullheight + align (top|middle|bottom) —
    «Растянуть по высоте экрана» и «Выравнивание содержимого»; fixation — "top" | "bottom"; anchor — ID секции.
    hidden_on=("md", "xs") — скрыть на устройствах; guests/members=False — скрыть для гостей/пользователей;
    show_if=condition(...) — показывать при условии (вкладка «Видимость», гл. 44)."""
    s = _zero()["section_clear"]
    s["uid"] = uid()
    v = {"padTop_x_all": pad[0], "padBottom_x_all": pad[1]}
    for bp, pr in (("md", pad_md), ("sm", pad_sm), ("xs", pad_xs)):
        if pr:
            if pr[0] is not None:
                v[f"padTop_x_{bp}"] = pr[0]
            if pr[1] is not None:
                v[f"padBottom_x_{bp}"] = pr[1]
    if fullwidth:
        v["fullwidth"] = True
    if fullheight:
        v.update(fullheight=True, fullheightalign=align)
    if fixation:
        v["fixation_x_all"] = fixation
    if anchor:
        v["id"] = ast(anchor)
    for bp in hidden_on:                      # «Видимость на устройствах»: lg | md | sm | xs
        v["showOn" + bp.capitalize()] = False
    if not guests:
        v["showToGuests"] = False
    if not members:
        v["showToMembers"] = False
    if show_if:                               # condition(...)
        v["showCondition"] = show_if
    s["data"]["style"]["vals"] = v
    if bg:
        s["data"]["style"]["vals"].update({"bgType": "color", "bgColor": dict(color(bg), source="self", router="color"),
                                            "bgColor_Alpha": 1})
    s["data"]["cont"]["sources"] = list(widgets)
    s.pop("virtualHeight", None)
    return s


# ---------- таблицы: секция с блоками по записям (глава 15 справочника) ----------
# Подключение хранится в data.cells секции SectionElements: query.from = ID таблицы, variable = имя переменной,
# cells.cont.sources[0] = шаблон блока (WidgetElement), который повторяется по записям таблицы.
# ID таблицы и ключи колонок видны в редакторе: «Настройки блоков» → «Данные» → «Подключение к таблице»
# → вкладка «Переменная: table» (предпросмотр: table.current.<ключ>), ID — в экспорте секции (cells.query.from).


def tvar(field, table_id, target="string"):
    """Узел AST «переменная из таблицы» для текста: значение колонки field текущей записи."""
    return {"type": "Variable", "variable": {"target": target, "source": "variable-table",
                                             "source_id": table_id, "id": field}}


def bound_text(parts, table_id, tag="p", size=None, color_hex=None, **kw):
    """WidgetText с подстановкой полей таблицы. parts — список: строка = обычный текст,
    ("поле",) или {"field": "поле"} = значение колонки. Пример: [("price_item",), " ₽"]."""
    w = text("x", tag, size=size, **kw)
    nodes = []
    for p in parts:
        if isinstance(p, str):
            nodes.append({"type": "Code", "code": p})
        else:
            field = p["field"] if isinstance(p, dict) else p[0]
            nodes.append(tvar(field, table_id))
    w["data"]["text"]["html"]["children"] = nodes
    if color_hex:
        for bp in ("lg", "md", "sm", "xs"):
            w["data"]["text"][bp]["color"] = dict(color(color_hex), source="self", inherit=False, opacity=1)
    return w


def bound_image(table_id, field, fallback="https://images.unsplash.com/photo-1523275335684-37898b6baf30",
                size=(900, 900), **kw):
    """WidgetImage, картинка которого берётся из колонки field текущей записи (тип колонки «Картинка»).
    fallback — что показывать, если в записи нет картинки."""
    w = image(fallback, size=size, **kw)
    w["data"]["settings"]["vals"]["src"].update({"source": "variable-table", "source_id": table_id,
                                                 "variable_id": field})
    return w


# Условия фильтра (cells.query.where.filters[].type) — значения из кода редактора, подписи — из панели «Запрос».
FILTER_TYPES = {
    # сравнение текста
    "Равняется": "is", "Не равняется": "is not", "Содержит": "contains", "Не содержит": "does not contain",
    "Начинается на": "starts with", "Оканчивается на": "ends with", "Один из вариантов": "in",
    # сравнение чисел
    "=": "equal", "!=": "not equal", ">": "higher than", "<": "lower than",
    ">=": "higher than or equal", "<=": "lower than or equal",
    # остальное
    "Пустое": "is empty", "Не пустое": "is not empty", "Формула": "formula",
}


VAR_MODIFIERS = ("uri", "uricomponent", "lowercase", "uppercase", "hmacsha256")


def url_param(name, fallback="", modifier=None, secret=None):
    """Значение из адресной строки (?name=…) — «Источник данных: Адресная строка» (текст, ссылки, условия видимости).
    fallback — «Значение по умолчанию» (подставляется, если параметра нет; модификатор применяется и к нему).
    modifier («Модификатор», считается на сервере, проверено 12.11.2026): "uri" (encodeURI), "uricomponent"
    (encodeURIComponent — для подстановки в ссылки), "lowercase", "uppercase", "hmacsha256" — HMAC-SHA256 в hex
    с ключом secret («Секретный ключ»; в редакторе показывается заглушка example…)."""
    v = {"target": "string", "source": "get-parameter", "id": name, "fallback": fallback}
    if modifier:
        if modifier not in VAR_MODIFIERS:
            raise ValueError(f"modifier: {VAR_MODIFIERS}")
        v["modifier"] = modifier
    if secret is not None:
        v["secret"] = secret
    return {"type": "Variable", "variable": v}


def tfilter(field, cond, value=""):
    """Фильтр запроса к таблице. cond — подпись из панели («Содержит», «<=» …) или значение (contains, …).
    value — строка, число или url_param('имя') (значение из адресной строки)."""
    t = FILTER_TYPES.get(cond, cond)
    if t not in FILTER_TYPES.values():
        raise ValueError(f"неизвестное условие «{cond}», есть: {', '.join(FILTER_TYPES)}")
    node = value if isinstance(value, dict) else {"type": "Code", "code": str(value)}
    return {"field": field, "type": t, "value": {"datamix": {"ast": V}, "children": [node]}, "formula": ""}


def torder(field, desc=False):
    """Сортировка запроса: по колонке field, по возрастанию или по убыванию [формат элемента проверен импортом]."""
    return {"field": field, "type": "desc" if desc else "asc", "formula": ""}


def blocks_section(block_widgets, table_id=None, title=None, subtitle=None, cols=(3, None, 2, 1),
                   card_bg=None, card_radius=12, card_pad=24, gap=(30, 30), pad=(80, 80), bg=None,
                   variable="table", empty="Таблица пустая", filters=None, order=None, limit=10, skip=0,
                   ignore_empty=True, pagination=False, extra=None):
    """«Секция с блоками» (SectionElements). block_widgets — виджеты одного блока-шаблона
    (bound_image, bound_text, button…). table_id — подключить таблицу: блок повторится по её записям.
    cols — колонок на (lg, md, sm, xs), None = как у старшего. gap — (вертикальный, горизонтальный) отступ.
    filters=[tfilter(...)], order=[torder(...)], limit/skip — «Запрос»; ignore_empty — «Игнорировать фильтры
    с пустыми значениями» (пустой параметр адресной строки = фильтр не действует); pagination — нумерация страниц
    (?page=N). extra — виджеты под заголовком секции (например, ссылки-фильтры)."""
    s = _load("blocks-section.json")["section"]
    s["uid"] = uid()
    d = s["data"]
    st = {"padTop_x_all": pad[0], "padBottom_x_all": pad[1]}
    if bg:
        st.update({"bgType": "color", "bgColor": dict(color(bg), source="self", router="color"), "bgColor_Alpha": 1})
    d["style"]["vals"] = st
    d["cont1"]["sources"] = [w for w in (title and text(title, "h2", size=44, align="center", size_xs=32),
                                         subtitle and text(subtitle, "p", size=18, align="center")) if w]
    v = d["settings"]["vals"]
    v.update({"cols_x_all": cols[0], "cols_x_md": cols[1], "cols_x_sm": cols[2], "cols_x_xs": cols[3],
              "cols": cols[0], "vpaddings_x_all": gap[0], "hpaddings_x_all": gap[1], "empty": empty})
    d["cells"]["variable"] = variable
    if table_id:
        d["cells"]["query"] = {"select": "*", "from": table_id,
                               "where": {"operator": "and", "filters": list(filters or []), "ignore_empty": ignore_empty},
                               "order": list(order or []), "limit": limit, "skip": skip}
    else:
        d["cells"]["query"] = {}
    v["pagination_enable"] = bool(pagination)
    if extra:
        d["cont1"]["sources"] += list(extra)
    el = d["cells"]["cont"]["sources"][0]
    el["uid"] = uid()
    es = {"padTop_x_all": card_pad, "padBottom_x_all": card_pad, "padLeft_x_all": card_pad,
          "padRight_x_all": card_pad, "borderRadius": card_radius}
    if card_bg:
        es.update({"bgType": "color", "bgColor": dict(color(card_bg), source="self"), "bgColor_Alpha": 1})
    el["data"]["style"]["vals"] = es
    el["data"]["cont"]["sources"] = list(block_widgets)
    return s


def blocks_set(blocks, table_id=None, cols=(2, None, None, None), gap=(10, 10), valign="top", halign="left",
               stretch=False, top=None, bottom=None, card_bg=None, card_radius=None, card_pad=None,
               variable="table", empty="", empty_reload=False, filters=None, order=None, limit=6, skip=0,
               ignore_empty=True, pagination=False):
    """«Набор блоков» (WidgetElements, меню «Блоки» → «Набор блоков», глава 15) — виджет, а не секция:
    кладётся в любую секцию, колонку, контейнер зеро-блока.
    blocks — список блоков, каждый = список виджетов. С table_id используется ТОЛЬКО первый блок (шаблон записи),
    остальные редактор при подключении выбрасывает. cols — колонок на (lg, md, sm, xs), 1–9, None = как lg.
    gap — (вертикальный 0–100, горизонтальный 0–50) с шагом 10. top/bottom — виджеты контейнеров над и под блоками
    («Контейнер сверху/снизу», `cont1`/`cont2`). Запрос — как у blocks_section()."""
    w = widget("elements")
    d = w["data"]
    v = d["settings"]["vals"]
    v.update({"cols_x_all": cols[0], "cols_x_md": cols[1], "cols_x_sm": cols[2], "cols_x_xs": cols[3],
              "vpaddings_x_all": gap[0], "hpaddings_x_all": gap[1], "valign": valign, "halign": halign,
              "stretch": stretch, "empty": empty, "empty_reload": empty_reload,
              "pagination_enable": bool(pagination),
              "container_top": bool(top), "container_bottom": bool(bottom)})
    d["cont1"] = _cont(top or [])
    d["cont2"] = _cont(bottom or [])
    d["cells"]["variable"] = variable
    if table_id:
        blocks = blocks[:1]
        d["cells"]["query"] = {"select": "*", "from": table_id,
                               "where": {"operator": "and", "filters": list(filters or []), "ignore_empty": ignore_empty},
                               "order": list(order or []), "limit": limit, "skip": skip}
    else:
        d["cells"]["query"] = {"limit": limit}
    proto = d["cells"]["cont"]["sources"][0]
    els = []
    for ws in blocks:
        el = copy.deepcopy(proto)
        el["uid"] = uid()
        es = el["data"]["style"]["vals"]
        if card_pad is not None:
            es.update({f"pad{s}_x_all": card_pad for s in ("Top", "Bottom", "Left", "Right")})
        if card_radius is not None:
            es["borderRadius"] = card_radius
        if card_bg:
            es.update({"bgType": "color", "bgColor": dict(color(card_bg), source="self"), "bgColor_Alpha": 1})
        el["data"]["cont"]["sources"] = list(ws)
        els.append(el)
    d["cells"]["cont"]["sources"] = els
    return w


# ---------- проверки ----------
class LintError(Exception):
    pass


def _walk(node, path="root"):
    if isinstance(node, dict):
        if "className" in node and "data" in node:
            yield path, node
        for k, v in node.items():
            yield from _walk(v, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _walk(v, f"{path}[{i}]")

ZERO_CANVAS = {"lg": 1200, "md": 960, "sm": 720, "xs": 320}


# Зеро-слой (WidgetZero) в обычной секции: холст = ширина контейнера секции (проверено на сайте 12.11.2026 при
# screenSizes 1170/962/738/290 и полях телефона 15): lg 1140, md 940, sm 720; xs резиновый = окно − 2·15
# (290 на окне 320, 345 на 375) — для расчёта берём наименьший 290.
WIDGET_ZERO_CANVAS = {"lg": 1140, "md": 940, "sm": 720, "xs": 290}

EDITOR_GRID = {"lg": (12, 20, 40), "md": (12, 10, 20), "sm": (6, 10, 20), "xs": (4, 10, 20)}   # колонок, поля, желоб (гл. 44)


def z_cols(bp="lg", cols=None, margin=None, gutter=None, widget=False):
    """Колонки сетки зеро-блока (в JSON сетка не хранится — это арифметика, но по умолчанию она совпадает
    с сеткой, которую редактор рисует кнопкой «Сетка», гл. 44): lg 12 колонок по 60 (поля 20, желоб 40),
    md 12 × 60 (10/20), sm 6 × 100 (10/20), xs 4 × 60 (10/20).
    Возвращает функцию col(start, span=1) -> (x, width), start считается с 0.
    Пример lg: col(0, 6) -> (20, 560); col(6, 6) -> (620, 560); col(1, 10) -> (120, 960) — контент с полями 120;
    xs: z_cols("xs")(0, 4) -> (10, 300). Свои cols/margin/gutter меняют сетку; результат округляется до целых px."""
    n0, m0, g0 = EDITOR_GRID[bp]
    W = (WIDGET_ZERO_CANVAS if widget else ZERO_CANVAS)[bp]   # widget=True — зеро-слой в обычной секции
    n = cols or n0
    m = margin if margin is not None else m0
    g = gutter if gutter is not None else g0
    cw = (W - 2 * m - (n - 1) * g) / n

    def col(start, span=1):
        x = m + start * (cw + g)
        w = span * cw + (span - 1) * g
        return round(x), round(w)
    return col


def _lint_zero_geometry(layers, canvas, where, warns):
    """Предупреждения о типовых ошибках расстановки: композиция смещена, слой за краем холста, слои впритык,
    нет значений xs, координаты вне шага 4. Только предупреждения — холст lg считается 1200."""
    W = canvas["lg"]
    def val(d, k):
        v = (d or {}).get(k)
        return v.get("value") if isinstance(v, dict) else None

    rects = []
    for i, L in enumerate(layers):
        if not L or L.get("lg", {}).get("visible") is False:
            continue
        lg = L["lg"]
        if (lg.get("axis") or {}).get("wide"):          # «Контейнер: Окно» — от окна, не от холста
            continue
        x, y, w, h = val(lg, "x"), val(lg, "y"), val(lg, "width"), val(lg, "height")
        if x is None or w is None:
            continue
        pct = lambda k: (lg.get(k) or {}).get("unit") == "%"
        x, w = (x * W / 100 if pct("x") else x), (w * W / 100 if pct("width") else w)
        y = None if pct("y") else y                    # % высоты холста — высоту здесь не знаем
        h = None if pct("height") else h
        ax = (lg.get("axis") or {}).get("x", "left")
        left = x if ax == "left" else (W + x - w if ax == "right" else W / 2 + x - w / 2)   # «справа»: X = правый край слоя − правый край холста (обычно ≤ 0)
        rects.append((i, L.get("name"), L.get("type"), left, y, w, h, L))
    if not rects:
        return
    for i, name, t, left, y, w, h, L in rects:
        if left < -1 or left + w > W + 1:
            warns.append(f"{where}: слой {i} «{name}» выходит за холст {W}px (x={left:.0f}..{left + w:.0f})")
    content = [r for r in rects if r[5] < W * 0.9]          # без фонов на всю ширину
    if len(content) >= 3:
        lo = min(r[3] for r in content)
        hi = max(r[3] + r[5] for r in content)
        if abs(lo - (W - hi)) > 24:
            warns.append(f"{where}: композиция не по центру холста: слева {lo:.0f}px, справа {W - hi:.0f}px — "
                         f"задай поля слева = справа (см. правила зеро в SKILL.md)")
    for a in rects:                                           # текст вплотную к другому слою
        if a[2] != "text":
            continue
        for b in rects:
            if a is b or b[2] == "text" or b[4] is None or a[4] is None:
                continue
            gap = b[3] - (a[3] + a[5])
            if 0 <= gap < 12 and b[4] <= a[4] + 40 and (b[4] + (b[6] or 0)) >= a[4] and b[5] < W * 0.9:
                warns.append(f"{where}: текст «{a[1]}» заканчивается в {gap:.0f}px от слоя «{b[1]}» — нужен зазор ≥ 24px")
    off = [r for r in rects if (r[5] or 0) > 4 and any(v is not None and v % 4 for v in (r[3], r[4], r[5]))]
    if len(off) > max(3, len(rects) * 0.25):
        warns.append(f"{where}: {len(off)} из {len(rects)} слоёв вне шага 4px (x/y/ширина) — держи координаты кратными 4")
    for i, name, t, left, y, w, h, L in rects:               # md / sm / xs с каскадом xs → sm → md → lg
        for bp in ZERO_BPS:
            cw = canvas[bp]
            if (L.get(bp) or {}).get("visible") is False:
                continue
            ex, ew = _zero_eff(L, bp, "x", cw), _zero_eff(L, bp, "width", cw)
            if ew is None or ex is None or ew >= cw * 0.9 and ew <= cw:
                continue
            axis = _zero_eff_axis(L, bp)
            if axis.get("wide"):
                continue
            ax = axis.get("x", "left")
            lft = ex if ax == "left" else (cw + ex - ew if ax == "right" else cw / 2 + ex - ew / 2)
            own = any(((L.get(b) or {}).get("override") or {}).get(k) for b in ZERO_BPS[:ZERO_BPS.index(bp) + 1]
                      for k in ("x", "width"))
            if ew > cw + 1:
                warns.append(f"{where}: слой {i} «{name}» на {bp} шире холста {cw}px (ширина {ew:.0f}"
                             f"{'' if own else ', унаследована с lg'}) — задай {bp}=dict(w=…) или hidden_on")
            elif lft < -1 or lft + ew > cw + 1:
                warns.append(f"{where}: слой {i} «{name}» на {bp} выходит за холст {cw}px (x={lft:.0f}..{lft + ew:.0f}"
                             f"{'' if own else ', координаты унаследованы'}) — задай {bp}=dict(x=…, w=…)")


def _zero_src(L, bp, key):
    """Брейкпоинт, с которого слой берёт значение key: цепочка xs → sm → md → lg (как Hd.override в редакторе)."""
    chain = {"xs": ("xs", "sm", "md"), "sm": ("sm", "md"), "md": ("md",), "lg": ()}[bp]
    for b in chain:
        if ((L.get(b) or {}).get("override") or {}).get(key):
            return b
    return "lg"


def _zero_eff(L, bp, key, cw):
    """Действующее значение x/width на брейкпоинте в px (проценты пересчитываются от ширины холста cw)."""
    v = (L.get(_zero_src(L, bp, key)) or {}).get(key)
    if not isinstance(v, dict) or v.get("value") is None:
        return None
    return v["value"] * cw / 100 if v.get("unit") == "%" else v["value"]


def _zero_eff_axis(L, bp):
    return (L.get(_zero_src(L, bp, "axis")) or {}).get("axis") or {}


# Имена, которые шаблонизатор знает сам (проверено 13.11.2026): JS-встроенные, lodash `_`, jQuery `$`, `window`,
# переменные шаблона `state` и `obj` (объект всех переменных — внутри <% %>).
TEMPLATE_GLOBALS = {"Math", "JSON", "Array", "Object", "String", "Number", "Boolean", "Date", "parseInt", "parseFloat",
                    "isNaN", "encodeURIComponent", "decodeURIComponent", "typeof", "true", "false", "null",
                    "undefined", "new", "window", "state", "obj", "$"}


def lint(obj, top=None):
    """Возвращает список предупреждений; при ошибках бросает LintError."""
    errors, warns = [], []
    if top and obj.get("className") != top:
        errors.append(f"верхний уровень должен быть {top}, а не {obj.get('className')}")
    for path, w in _walk(obj):
        cls = w["className"]
        if cls in ("SectionZero", "WidgetZero", "LayerGroup"):
            for i, L in enumerate(w["data"].get("layers", [])):
                if L is False:
                    continue
                if L.get("index", 0) != i:
                    errors.append(f"{cls} ({path}): слой {i} «{L.get('name')}» имеет index={L.get('index')} — index = позиция в layers")
                lg = L.get("lg", {})
                if not all(k in lg for k in ("x", "y")) or ("width" not in lg and not any(
                        x.get("className") == "LayerGroup" for x in L.get("cont", {}).get("sources", []))):
                    errors.append(f"{cls} ({path}): слой {i} «{L.get('name')}» без lg.x/y/width")
                if L.get("type") not in ("text", "node", "cont", None):
                    errors.append(f"{cls} ({path}): слой {i}: неизвестный type={L.get('type')}")
            if cls == "SectionZero":
                _lint_zero_geometry([L for L in w["data"].get("layers", []) if L], ZERO_CANVAS, f"{cls} ({path})", warns)
            if cls == "WidgetZero":
                _lint_zero_geometry([L for L in w["data"].get("layers", []) if L], WIDGET_ZERO_CANVAS, f"{cls} ({path})", warns)
        vals = w["data"].get("settings", {}).get("vals", {})
        where = f"{cls} «{vals.get('name', '')}» ({path})"
        if "html" not in vals:
            continue
        html, css, js = vals.get("html", ""), vals.get("css", ""), vals.get("meta_js", "")
        for kind, code in (("html", html), ("css", css)):
            for m in re.finditer(r"/\*.*?\*/|<!--.*?-->", code, re.S):
                if ("{{" in m.group() or "<%" in m.group()):
                    errors.append(f"{where}: {kind}: {{{{ }}}} или <% %> внутри комментария — шаблонизатор их выполнит")
            if code.count("{{") != code.count("}}"):
                errors.append(f"{where}: {kind}: несбалансированные {{{{ }}}}")
            if code.count("<%") != code.count("%>"):
                errors.append(f"{where}: {kind}: несбалансированные <% %>")
        macros = {v["macros"] for v in vals.get("variables", []) if "macros" in v}
        for u in vals.get("meta_cdn") or []:
            u = (u or "").strip()
            if u and u.split(".")[-1] not in ("js", "css"):
                errors.append(f"{where}: CDN «{u}» должен кончаться ровно на .js или .css (без ?параметров) — иначе файл не загрузится и JS компонента не запустится")
        if any(v.get("type") == "scenariopicker" for v in vals.get("variables", [])):
            warns.append(f"{where}: настройка scenariopicker — заглушка: сценарии в этом редакторе не создаются (другой продукт)")
        for kind, code in (("html", html), ("css", css)):
            for expr in re.findall(r"\{\{(.*?)\}\}", code, re.S):
                ident = re.match(r"\s*([A-Za-z_]\w*)", expr)
                if ident and ident.group(1) not in macros and not ident.group(1).startswith("_") \
                        and ident.group(1) not in TEMPLATE_GLOBALS and cls != "WidgetForm2":
                    warns.append(f"{where}: {kind}: {{{{{expr.strip()}}}}} — нет настройки «{ident.group(1)}»")
        for v in vals.get("variables", []):
            if v.get("useInJs") is False and v.get("macros") and ("params." + v["macros"]) in js:
                errors.append(f"{where}: params.{v['macros']} в JS, но у настройки useInJs: false")
        names = [e["name"] for e in vals.get("embeds", [])]
        for n in {x for x in names if names.count(x) > 1}:
            errors.append(f"{where}: слот «{n}» объявлен дважды — имена слотов должны быть уникальными")
        for n in {x for x in re.findall(r"\[\[(\w+)\]\]", html) if re.findall(r"\[\[(\w+)\]\]", html).count(x) > 1}:
            errors.append(f"{where}: [[{n}]] выведен в HTML несколько раз")
        if cls in ("SectionMetaHtml", "WidgetMetaHtml") and "data-lead-form" not in html:
            plain = re.sub(r"<%.*?%>|\{\{.*?\}\}|\[\[\w+\]\]|<(script|style)\b.*?</\1>|<[^>]+>", " ", html, flags=re.S)
            if re.search(r"[A-Za-zА-Яа-яЁё]{3,}", plain):
                warns.append(f"{where}: в HTML есть текст — тексты кладутся слотами [[имя]] с text(...)")
        declared = {e["name"]: e["type"] for e in vals.get("embeds", [])}
        used = set(re.findall(r"\[\[(\w+)\]\]", html)) | set(re.findall(r'<cr-embed[^>]*name="(\w+)"', html))
        for n in used - set(declared):
            errors.append(f"{where}: слот {n} есть в HTML, но не объявлен в embeds")
        emb = w["data"].get("embeds", {})
        for n, t in declared.items():
            if cls == "WidgetForm2":
                continue
            if n not in emb:
                errors.append(f"{where}: нет data.embeds.{n}")
            elif emb[n].get("tplname") != t:
                errors.append(f"{where}: data.embeds.{n}.tplname должен быть «{t}» (тип слота), а не «{emb[n].get('tplname')}»")
        if re.search(r"document\.(getElementById|querySelector)", js):
            warns.append(f"{where}: JS ищет по всему document — используйте el.querySelector")
        if cls == "WidgetForm2":
            if "_fields_delimiter_" not in html or "_fields_delimiter_" not in css:
                errors.append(f"{where}: нет маркера _fields_delimiter_")
            if "alert(" in vals.get("js", ""):
                warns.append(f"{where}: в настройке js формы остался демо-alert")
    if errors:
        raise LintError("\n".join(errors))
    return warns


def save(obj, path, top=None):
    """Проверяет и пишет одну строку JSON (формат буфера обмена Креатиума)."""
    warns = lint(obj, top)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
    for w in warns:
        print("ВНИМАНИЕ:", w)
    print(f"ok {path} ({os.path.getsize(path)} байт)")
    return path


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "lint":
        bad = 0
        for p in sys.argv[2:]:
            try:
                for w in lint(json.load(open(p, encoding="utf-8"))):
                    print(f"{p}: ВНИМАНИЕ: {w}")
                print(f"{p}: ok")
            except LintError as e:
                bad = 1
                print(f"{p}: ОШИБКИ\n{e}")
        sys.exit(bad)
    print(__doc__)
