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
    """Текст/классы/id в AST-формате."""
    return {"datamix": {"ast": V}, "children": [{"type": "Code", "code": text}]}


# ---------- цвета ----------
def color(hexstr=None, source=None, alpha=1):
    """color('#e6c8ad') — свой цвет (HSLA 0–1). color(source='global') — акцент сайта."""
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
def var(macros, name, type_, value=None, tab="main", js=False, cond="", **extra):
    """Одна настройка панели. extra: min/max (number), values (select/btngroup), message (info)."""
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


def tabs(*pairs):
    """tabs(('main','Главные'), ('look','Оформление'))"""
    return [{"id": i, "name": n} for i, n in pairs]


# ---------- виджеты ----------
def _settings(name, html, css, js, variables, tab_list, embeds, cdn, lazy):
    return {"handlers": "settings", "vals": {
        "name": name, "html": html, "css": css or "", "meta_js": js or "",
        "meta_js_lazy": lazy, "meta_js_state": "",
        "embeds": embeds, "meta_cdn": cdn or [""],
        "tabs": tab_list or tabs(("main", "Главные")),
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
              cdn=None, style=None, lazy=False):
    """HTML-компонент (WidgetMetaHtml) — вставляется ВНУТРЬ секции."""
    if embeds is None:
        embeds = _auto_embeds(html)
    return {"uid": uid(), "className": "WidgetMetaHtml", "data": {
        "datamix": dict(WIDGET_DATAMIX),
        "style": {"handlers": "style", "vals": style or {"padTop_x_all": 0, "padBottom_x_all": 0}},
        "settings": _settings(name, html, css, js, variables, tab_list, embeds, cdn, lazy),
        "state": {}, "embeds": _embeds_data(embeds, sources), "templates": templates(),
        "cells": {"query": {}, "variable": "table"}}, "redactor": V}


def section(name, html, css="", js="", variables=None, tab_list=None, embeds=None, sources=None,
            cdn=None, pad=(80, 80), pad_xs=(50, 50), bg=None, container=True, lazy=False):
    """HTML-секция (SectionMetaHtml) — вставляется на уровне секций.
    bg='#1f1b18' задаёт фон через стили Креатиума: тогда контрастный текст вложенных виджетов считается правильно."""
    if embeds is None:
        embeds = _auto_embeds(html)
    style = {"padTop_x_all": pad[0], "padBottom_x_all": pad[1],
             "padTop_x_xs": pad_xs[0], "padBottom_x_xs": pad_xs[1]}
    if bg:
        style.update({"bgType": "color", "bgColor": dict(color(bg), source="self", router="color"),
                      "bgColor_Alpha": 1})
    s = _settings(name, html, css, js, variables, tab_list, embeds, cdn, lazy)
    s["vals"]["relativeParent"] = "container" if container else "fullwidth"  # [?] значение для «на всю ширину» не проверено
    return {"uid": uid(), "className": "SectionMetaHtml", "data": {
        "datamix": dict(SECTION_DATAMIX),
        "style": {"handlers": "style", "vals": style},
        "common": {"handlers": "common", "vals": {"commonColor": {"datamix": {"color": V}, "data": [0, 0, 0, 1]}}},
        "settings": s,
        "state": {}, "embeds": _embeds_data(embeds, sources), "templates": templates(),
        "cells": {"query": {}, "variable": "table"}},
        "redactor": V, "variants": [], "multilandings": []}


# ---------- текст во встраиваниях ----------
def _text_color():
    return {"datamix": {"color": V}, "data": [0, 0, 0, 1], "source": "contrast",
            "contrast": {"type": "frontcolor"}, "inherit": False, "opacity": 1}


def text(content, tag="p", size=None, leading=None, tracking=None, font=None,
         align=None, size_xs=None, align_xs=None):
    """Нативный WidgetText Креатиума (формат проверен: text-vidget.html).
    Любой текст секции/компонента кладётся так: в HTML слот [[имя]], в sources — {"имя": [text(...)]}.
    tag: h1–h6 / p / div. Цвет — контрастный к фону секции (как у виджета по умолчанию).
    font по умолчанию: 'font-header' для h1–h6, иначе не задаётся (шрифт текста сайта)."""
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
    lg["color"] = _text_color()
    t = {"datamix": {"html": V}, "html": ast(content), "tag": tag, "lg": lg,
         "md": {"color": _text_color()}, "sm": {"color": _text_color()}, "xs": {"color": _text_color()}}
    if size_xs is not None or align_xs:
        ov = {"align": bool(align_xs), "font": False, "weight": False, "size": size_xs is not None,
              "intervals": False, "columns": False, "color": False}
        t["xs"] = {"override": ov, **({"align": align_xs} if align_xs else {}),
                   **({"size": size_xs} if size_xs is not None else {}), "color": _text_color()}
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


def image(src, size=(1200, 800), alt="", width=100, radius=0, pad=(0, 0)):
    """Нативный WidgetImage по шаблону image.json. size — реальные пиксели картинки."""
    return widget("image", {
        "style": {"vals": {"padTop_x_all": pad[0], "padBottom_x_all": pad[1]}},
        "settings": {"vals": {
            "src": {"datamix": {"img": V}, "file": src, "size": list(size)},
            "alt": ast(alt) if alt else {"datamix": {"ast": V}, "children": []},
            "size_x_all": width, "normalradius": radius}}})


def button(label, color_hex=None, radius=None, pad=None, size_pad=None):
    """Нативный WidgetButton по шаблону button.json (экспорт пользователя).
    Действие (окно, ссылка, прокрутка…) пользователь выбирает сам в панели кнопки — здесь его не трогаем.
    color_hex: свой цвет кнопки (иначе акцент сайта); radius: скругление всех углов;
    pad: (верх, низ) отступы виджета; size_pad: (верт, гориз) внутренние отступы кнопки.
    Демо-alert шаблона (js кнопки и формы во встроенном окне) очищается."""
    vals = {"contentText": ast(label), "js": ""}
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


def lint(obj, top=None):
    """Возвращает список предупреждений; при ошибках бросает LintError."""
    errors, warns = [], []
    if top and obj.get("className") != top:
        errors.append(f"верхний уровень должен быть {top}, а не {obj.get('className')}")
    for path, w in _walk(obj):
        cls = w["className"]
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
        for kind, code in (("html", html), ("css", css)):
            for expr in re.findall(r"\{\{(.*?)\}\}", code, re.S):
                ident = re.match(r"\s*([A-Za-z_]\w*)", expr)
                if ident and ident.group(1) not in macros and not ident.group(1).startswith("_") \
                        and ident.group(1) not in ("Math", "true", "false", "null") and cls != "WidgetForm2":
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
