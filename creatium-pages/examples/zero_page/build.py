"""Эталон: лендинг «Вайб-кодер» целиком на зеро-блоках (5 секций, lg/md/sm/xs, форма в заявки).
Собран, вставлен импортом, опубликован и проверен на сайте 12.11.2026 (страница 2168740).
Запуск: python3 build.py <папка>. Порядок работы — references/editor-workflow.md, «Сборка страницы целиком».

Приёмы, которые стоит переиспользовать:
- Sec.put(bp, key, x, y, w) ставит слой и возвращает его низ: раскладка каждого брейкпоинта — поток сверху вниз
  по колонкам z_cols(bp), отступы из шкалы, все y кратны 4;
- высота текста сначала оценивается (est), после публикации — замеряется на сайте и кладётся в meas.json
  (по брейкпоинтам: «секция|секция», в каждой — высоты текстов и контейнеров в порядке слоёв);
- кнопка: button(..., align="full", pad=(0, 0)) — ровно ширина слоя, высота 56;
- форма: контейнер x − 25, y − 20, w + 50 и overflow=False — поля по колонке текста."""
import json, math, os, re, sys

SKILL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, os.path.join(SKILL, "scripts"))
from creatium import *  # noqa

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
# Поправочные коэффициенты ширины символа (доля кегля) — уточняются замером на сайте (k.json)
K = {"h": 0.60, "p": 0.52}
KF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "k.json")
if os.path.exists(KF):
    K.update(json.load(open(KF)))

INK, PAPER, ACC = "#111210", "#F2EFE8", "#FF5A1F"
MUTE_D, MUTE_L = "#8E8B83", "#66625A"
LINE_D, LINE_L = "#2B2B27", "#D6D0C4"
CARD_L = "#F8F6F1"
BPS = ("lg", "md", "sm", "xs")
col = {bp: z_cols(bp) for bp in BPS}
W = {"lg": 1200, "md": 960, "sm": 720, "xs": 320}


def est(content, size, w, lead, kind):
    """Высота текста: перенос по словам при ширине символа size*K."""
    cw = size * K[kind]
    per = max(1, int(w / cw))
    lines = 0
    for para in re.split(r"<br\s*/?>|\n", content):
        words = re.sub(r"<[^>]+>", "", para).split()
        cur = 0
        lines += 1
        for wd in words:
            need = len(wd) + (1 if cur else 0)
            if cur + need > per and cur:
                lines += 1
                cur = len(wd)
            else:
                cur += need
    return math.ceil(lines * size * lead)


def r4(v):
    return int(round(v / 4.0) * 4)


class Sec:
    def __init__(self, name, bg):
        self.name, self.bg, self.items, self.order = name, bg, {}, []
        self.pos = {bp: {} for bp in BPS}
        self.height = {}

    def add(self, key, kind, **spec):
        self.items[key] = dict(kind=kind, **spec)
        self.order.append(key)

    def text(self, key, content, sizes, tag="p", lead=1.4, color=None, tracking=None, align=None, font=None, align_xs=None):
        if isinstance(sizes, (int, float)):
            sizes = {bp: sizes for bp in BPS}
        self.add(key, "text", content=content, sizes=sizes, tag=tag, lead=lead, color=color,
                 tracking=tracking, align=align, font=font, align_xs=align_xs)

    def th(self, key, bp, w):
        it = self.items[key]
        m = MEAS.get(self.name, {}).get(bp, {}).get(key)
        if m:
            return m
        kind = "h" if re.fullmatch(r"h\d", it["tag"]) else "p"
        return est(it["content"], it["sizes"][bp], w, it["lead"], kind)

    def put(self, bp, key, x, y, w, h=None, origin=None):
        """Ставит слой; для текста возвращает низ (y + расчётная высота)."""
        self.pos[bp][key] = dict(x=x, y=r4(y), w=w, h=h, origin=origin)
        if self.items[key]["kind"] == "text":
            return r4(y) + self.th(key, bp, w)
        if self.items[key]["kind"] == "cont" and h is None:
            m = MEAS.get(self.name, {}).get(bp, {}).get(key)
            if m:
                return r4(y) + m
        return r4(y) + (h or 0)

    def build(self):
        layers = []
        for key in self.order:
            it = self.items[key]
            g = {bp: self.pos[bp].get(key) for bp in BPS}
            lg = g["lg"]
            hidden = tuple(bp for bp in BPS if g[bp] is None)
            over = {}
            for bp in ("md", "sm", "xs"):
                if g[bp] is None:
                    continue
                d = dict(x=g[bp]["x"], y=g[bp]["y"], w=g[bp]["w"])
                if g[bp]["h"] is not None:
                    d["h"] = g[bp]["h"]
                if g[bp]["origin"] != lg["origin"]:
                    d["origin"] = g[bp]["origin"] or ("left", "top")
                over[bp] = d
            common = dict(hidden_on=hidden, name=key, **over)
            if lg["origin"]:
                common["origin"] = lg["origin"]
            k = it["kind"]
            if k == "text":
                s = it["sizes"]
                L = z_text(it["content"], lg["x"], lg["y"], lg["w"], it["tag"], size=s["lg"],
                           size_md=s["md"] if s["md"] != s["lg"] else None,
                           size_sm=s["sm"] if s["sm"] != s["md"] else None,
                           size_xs=s["xs"] if s["xs"] != s["sm"] else None,
                           leading=it["lead"], tracking=it["tracking"], align=it["align"],
                           color_hex=it["color"], font=it["font"], align_xs=it.get("align_xs"), **common)
            elif k == "rect":
                L = z_rect(lg["x"], lg["y"], lg["w"], lg["h"], it["color"], radius=it.get("radius"),
                           border_color=it.get("border"), **common)
            elif k == "html":
                common.pop("name")
                L = z_html(it["title"], it["html"], it["css"], lg["x"], lg["y"], lg["w"], lg["h"],
                           variables=it.get("variables"), height_mode="fixed", **common)
            elif k == "cont":
                if it.get("overflow") is not None:
                    common["overflow"] = it["overflow"]
                L = z_container(it["widgets"], lg["x"], lg["y"], lg["w"], **common)
            layers.append(L)
        return zero_section(layers, height=self.height, bg=self.bg)


def btn(label, c):
    return [button(label, color_hex=c, radius=8, size_pad=(18, 28), pad=(0, 0), align="full")]


BTN_H = 56  # кнопка: size_pad 18 + строка 20, без внешних отступов виджета (замер: 76 − 2×10)
MEAS = {}
_MF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "meas.json")
_RAW = json.load(open(_MF)) if os.path.exists(_MF) else {}


def apply_meas(sec):
    """meas.json: по брейкпоинтам строки «секция|секция», в каждой — высоты текстовых слоёв и контейнеров
    в порядке слоёв (как они стоят на сайте). Кнопки замерялись с отступами виджета 10+10 — вычитаем."""
    idx = [i for i, s_ in enumerate(SEC_NAMES) if s_ == sec.name][0]
    keys = [k for k in sec.order if sec.items[k]["kind"] in ("text", "cont")]
    for bp, raw in _RAW.items():
        vals = [int(v) for v in raw.split("|")[idx].split(",")]
        if len(vals) != len(keys):
            raise ValueError(f"{sec.name}/{bp}: {len(vals)} замеров на {len(keys)} слоёв")
        d = MEAS.setdefault(sec.name, {}).setdefault(bp, {})
        for k, v in zip(keys, vals):
            if sec.items[k]["kind"] == "cont" and k.startswith("btn"):
                v = BTN_H
            d[k] = v


SEC_NAMES = ["hero", "services", "process", "formats", "contact"]
secs = []

# ---------------------------------------------------------------- 1. Первый экран
s = Sec("hero", INK)
s.text("logo", "vibe/coder", {"lg": 20, "md": 20, "sm": 20, "xs": 18}, "div", 1.2, font="font-header")
s.text("status", "Беру 2 новых проекта в месяц", 14, "div", 1.3, MUTE_D, align="right")
s.text("kicker", "ВАЙБ-КОДЕР · ПРОДУКТЫ С ИИ", {"lg": 14, "md": 14, "sm": 13, "xs": 12}, "div", 1.3, ACC, 0.2)
s.text("h1", "Собираю рабочие продукты за дни, а не за месяцы",
       {"lg": 64, "md": 52, "sm": 48, "xs": 34}, "h1", 1.05)
s.text("lead", "Пишу код вместе с ИИ: от идеи и прототипа до запущенного сервиса с оплатой, базой и админкой. "
       "Вы видите результат каждый день, а не в конце срока.", {"lg": 20, "md": 18, "sm": 18, "xs": 16},
       "p", 1.5, MUTE_D)
s.add("btn1", "cont", widgets=btn("Обсудить проект", ACC))
s.add("btn2", "cont", widgets=btn("Что я делаю", LINE_D))
TERM_HTML = """<div class="only-for-editor"></div>
<div class="term">
  <div class="term-bar"><i></i><i></i><i></i><span>~/projects/studio-crm</span></div>
  <div class="term-body">
    <p class="l l1"><b>$</b>собрать «CRM для студии»</p>
    <p class="l l2 ok"><b>✓</b>база данных · 6 таблиц</p>
    <p class="l l3 ok"><b>✓</b>вход по почте и роли</p>
    <p class="l l4 ok"><b>✓</b>оплата и чеки</p>
    <p class="l l5 ok"><b>✓</b>уведомления в Telegram</p>
    <p class="l l6 ok"><b>✓</b>деплой на сервер</p>
    <p class="l l7"><b>→</b>первая версия онлайн<span class="cur"></span></p>
  </div>
</div>"""
TERM_CSS = """.term {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  background: {{bg}};
  border: 1px solid {{line}};
  border-radius: 12px;
  overflow: hidden;
  color: #F2EFE8;
  font-family: 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace;
}

.term-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 14px 16px;
  border-bottom: 1px solid {{line}};
}

.term-bar i {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: {{line}};
}

.term-bar span {
  margin-left: 8px;
  font-size: 12px;
  color: #8E8B83;
}

.term-body {
  padding: 24px;
  font-size: 15px;
  line-height: 1.9;
}

.l {
  margin: 0;
  opacity: 0;
  animation: termIn .4s ease forwards;
}

.l b {
  display: inline-block;
  width: 24px;
  color: {{accent}};
  font-weight: 400;
}

.ok {
  color: #B9B5AC;
}

.l1 { animation-delay: .2s; }
.l2 { animation-delay: .6s; }
.l3 { animation-delay: .9s; }
.l4 { animation-delay: 1.2s; }
.l5 { animation-delay: 1.5s; }
.l6 { animation-delay: 1.8s; }
.l7 { animation-delay: 2.2s; }

.cur {
  display: inline-block;
  width: 9px;
  height: 18px;
  margin-left: 6px;
  vertical-align: -3px;
  background: {{accent}};
  animation: blink 1s steps(1) infinite;
}

@keyframes termIn {
  from { opacity: 0; transform: translateY(4px); }
  to { opacity: 1; transform: none; }
}

@keyframes blink {
  50% { opacity: 0; }
}

@media (prefers-reduced-motion: reduce) {
  .l { animation: none; opacity: 1; }
  .cur { animation: none; }
}

.only-for-editor + .term .l {
  opacity: 1;
  animation: none;
}

.screen-xs .term-body {
  padding: 16px;
  font-size: 12px;
  line-height: 1.8;
}

.screen-xs .l b {
  width: 18px;
}"""
s.add("terminal", "html", title="Терминал", html=TERM_HTML, css=TERM_CSS, variables=[
    var("accent", "Акцент", "color", color(ACC)),
    var("bg", "Фон окна", "color", color("#1A1B18")),
    var("line", "Линии", "color", color(LINE_D))])
s.add("line", "rect", color=LINE_D)
s.text("stack", "Next.js · React · Supabase · Python · n8n · Telegram API · Claude · GPT",
       {"lg": 14, "md": 14, "sm": 14, "xs": 13}, "div", 1.6, MUTE_D, 0.05)

apply_meas(s)
for bp in BPS:
    c, Wb = col[bp], W[bp]
    m = c(0, 1)[0]
    s.put(bp, "logo", m, 32, 300)
    if bp != "xs":
        s.put(bp, "status", -m, 36, 320, origin=("right", "top"))
    top = {"lg": 168, "md": 144, "sm": 128, "xs": 104}[bp]
    if bp in ("lg", "md"):
        lx, lw = c(0, 7)
        px, pw = c(0, 6) if bp == "lg" else c(0, 7)
        y = s.put(bp, "kicker", lx, top, lw) + 20
        y = s.put(bp, "h1", lx, y, lw) + 28
        y = s.put(bp, "lead", px, y, pw) + 40
        bw = 240 if bp == "lg" else 220
        s.put(bp, "btn1", lx, y, bw, None)
        s.put(bp, "btn2", lx + bw + 20, y, bw, None)
        left_end = y + BTN_H
        tx, tw = c(7, 5)
        s.put(bp, "terminal", tx, top, tw, 380)
        y = max(left_end, top + 380) + 64
    else:
        full = c(0, 6) if bp == "sm" else c(0, 4)
        y = s.put(bp, "kicker", full[0], top, full[1]) + 16
        y = s.put(bp, "h1", full[0], y, full[1]) + 24
        pw = c(0, 5)[1] if bp == "sm" else full[1]
        y = s.put(bp, "lead", full[0], y, pw) + 32
        if bp == "sm":
            s.put(bp, "btn1", m, y, 240)
            s.put(bp, "btn2", m + 260, y, 240)
            y += BTN_H + 48
        else:
            s.put(bp, "btn1", m, y, 300)
            s.put(bp, "btn2", m, y + BTN_H + 12, 300)
            y += 2 * BTN_H + 12 + 40
        th_ = 340 if bp == "sm" else 290
        s.put(bp, "terminal", full[0], y, full[1], th_)
        y += th_ + 48
    s.put(bp, "line", m, y, Wb - 2 * m, 1)
    y = s.put(bp, "stack", m, y + 24, Wb - 2 * m) + 40
    s.height[bp] = r4(y)
secs.append(s)

# ---------------------------------------------------------------- 2. Услуги
SERVICES = [
    ("MVP веб-сервиса", "Личный кабинет, база данных, оплата и админка. Рабочая версия, которую не стыдно показать клиентам и инвесторам."),
    ("Лендинги и сайты", "Сайт под запуск продукта или рекламу: на Креатиуме, Tilda или в коде. С формами, аналитикой и интеграциями."),
    ("Телеграм-боты", "Запись, приём заявок, оплата, рассылки и мини-приложения прямо внутри Telegram."),
    ("Автоматизации", "Связываю CRM, таблицы, почту и сервисы через n8n, Make или API, чтобы рутина делалась сама."),
    ("ИИ-ассистенты", "Чат-боты и агенты на Claude и GPT: отвечают по вашей базе знаний и выполняют действия в ваших системах."),
]
s = Sec("services", PAPER)
s.text("kicker", "УСЛУГИ", {"lg": 14, "md": 14, "sm": 13, "xs": 12}, "div", 1.3, ACC, 0.2)
s.text("h2", "Что я собираю", {"lg": 48, "md": 40, "sm": 40, "xs": 32}, "h2", 1.1)
s.text("intro", "Беру задачу целиком: от формулировки до работающего продукта. Если её решает готовый сервис, "
       "скажу об этом сразу.", {"lg": 18, "md": 17, "sm": 18, "xs": 16}, "p", 1.5, MUTE_L)
for i, (t, d) in enumerate(SERVICES, 1):
    s.add(f"line{i}", "rect", color=LINE_L)
    s.text(f"num{i}", f"0{i}", {"lg": 16, "md": 16, "sm": 16, "xs": 14}, "div", 1.3, ACC)
    s.text(f"title{i}", t, {"lg": 28, "md": 24, "sm": 24, "xs": 20}, "h3", 1.15)
    s.text(f"desc{i}", d, {"lg": 16, "md": 16, "sm": 16, "xs": 15}, "p", 1.5, MUTE_L)
s.add("line_end", "rect", color=LINE_L)

apply_meas(s)
for bp in BPS:
    c = col[bp]
    top = {"lg": 120, "md": 104, "sm": 96, "xs": 72}[bp]
    pad = top
    if bp in ("lg", "md"):
        lx, lw = c(0, 4)
        y = s.put(bp, "kicker", lx, top, lw) + 16
        y = s.put(bp, "h2", lx, y, lw) + 24
        left_end = s.put(bp, "intro", lx, y, lw)
        x0, w0 = (c(4, 8)[0], c(4, 8)[1]) if bp == "lg" else (c(4, 8)[0], c(4, 8)[1])
        y = top
        tx = x0 + 80 if bp == "lg" else x0 + 60
        tw = 300 if bp == "lg" else 230
        dx = x0 + w0 - (340 if bp == "lg" else 300)
        dw = 340 if bp == "lg" else 300
        for i in range(1, 6):
            s.put(bp, f"line{i}", x0, y, w0, 1)
            s.put(bp, f"num{i}", x0, y + 36, 56)
            e1 = s.put(bp, f"title{i}", tx, y + 32, tw)
            e2 = s.put(bp, f"desc{i}", dx, y + 36, dw)
            y = max(e1, e2) + 36
        s.put(bp, "line_end", x0, y, w0, 1)
        y = max(y, left_end)
    else:
        x0, w0 = c(0, 6) if bp == "sm" else c(0, 4)
        y = s.put(bp, "kicker", x0, top, w0) + 16
        y = s.put(bp, "h2", x0, y, w0) + 20
        y = s.put(bp, "intro", x0, y, c(0, 5)[1] if bp == "sm" else w0) + 48
        ind = 60 if bp == "sm" else 48
        for i in range(1, 6):
            s.put(bp, f"line{i}", x0, y, w0, 1)
            s.put(bp, f"num{i}", x0, y + 28, ind - 8)
            e = s.put(bp, f"title{i}", x0 + ind, y + 24, w0 - ind) + 12
            y = s.put(bp, f"desc{i}", x0 + ind, e, min(w0 - ind, 560)) + 28
        s.put(bp, "line_end", x0, y, w0, 1)
    s.height[bp] = r4(y + pad)
secs.append(s)

# ---------------------------------------------------------------- 3. Процесс
STEPS = [
    ("ДЕНЬ 1", "Созвон и бриф", "30 минут: разбираем задачу и решаем, что войдёт в первую версию, а что подождёт."),
    ("ДНИ 2–3", "Прототип", "Кликабельная версия на ваших данных. Смотрите и правите, пока изменения стоят дёшево."),
    ("КАЖДЫЙ ДЕНЬ", "Итерации", "Короткий отчёт и ссылка на свежую версию. Видно, на что ушло время."),
    ("ФИНАЛ", "Запуск и передача", "Домен, сервер, доступы и инструкция. Код и аккаунты остаются у вас."),
]
s = Sec("process", INK)
s.text("kicker", "ПРОЦЕСС", {"lg": 14, "md": 14, "sm": 13, "xs": 12}, "div", 1.3, ACC, 0.2)
s.text("h2", "Как идёт работа", {"lg": 48, "md": 40, "sm": 40, "xs": 32}, "h2", 1.1)
s.text("sub", "Вы видите продукт с первых дней и можете поменять курс, пока это дёшево.",
       {"lg": 18, "md": 17, "sm": 18, "xs": 16}, "p", 1.5, MUTE_D)
for i, (lab, t, d) in enumerate(STEPS, 1):
    s.add(f"track{i}", "rect", color=LINE_D)
    s.add(f"mark{i}", "rect", color=ACC)
    s.text(f"label{i}", lab, {"lg": 13, "md": 13, "sm": 13, "xs": 12}, "div", 1.3, ACC, 0.15)
    s.text(f"title{i}", t, {"lg": 24, "md": 22, "sm": 22, "xs": 20}, "h3", 1.2)
    s.text(f"desc{i}", d, {"lg": 16, "md": 15, "sm": 16, "xs": 15}, "p", 1.5, MUTE_D)

apply_meas(s)
for bp in BPS:
    c = col[bp]
    top = {"lg": 120, "md": 104, "sm": 96, "xs": 72}[bp]
    if bp in ("lg", "md"):
        lx, lw = c(0, 7)
        y = s.put(bp, "kicker", lx, top, lw) + 16
        h2y = y
        y = s.put(bp, "h2", lx, y, lw)
        sx, sw = c(7, 5)
        e = s.put(bp, "sub", sx, h2y + 4, sw)
        y = max(y, e) + 72
        cols_ = [c(3 * i, 3) for i in range(4)]
        rows = [(0, 1, 2, 3)]
    else:
        x0, w0 = c(0, 6) if bp == "sm" else c(0, 4)
        y = s.put(bp, "kicker", x0, top, w0) + 16
        y = s.put(bp, "h2", x0, y, w0) + 20
        y = s.put(bp, "sub", x0, y, c(0, 5)[1] if bp == "sm" else w0) + 56
        cols_ = [c(0, 3), c(3, 3)] * 2 if bp == "sm" else [c(0, 4)] * 4
        rows = [(0, 1), (2, 3)] if bp == "sm" else [(0,), (1,), (2,), (3,)]
    for row in rows:
        ends = []
        for i in row:
            x, w = cols_[i]
            n = i + 1
            s.put(bp, f"track{n}", x, y, w, 2)
            s.put(bp, f"mark{n}", x, y, 48, 2)
            e = s.put(bp, f"label{n}", x, y + 24, w) + 12
            e = s.put(bp, f"title{n}", x, e, w) + 12
            ends.append(s.put(bp, f"desc{n}", x, e, w))
        y = max(ends) + (48 if len(rows) > 1 else 0)
    s.height[bp] = r4(y + (top if len(rows) == 1 else top - 48))
secs.append(s)

# ---------------------------------------------------------------- 4. Форматы
CARDS = [
    ("01 · ПОД КЛЮЧ", "Проект с фиксированным объёмом",
     "Фиксируем, что входит в первую версию, и срок. Я собираю и запускаю, вы принимаете по этапам.",
     "— оценка и срок после брифа<br>— оплата по этапам<br>— 2 недели поддержки после запуска",
     "Обсудить проект", INK, False),
    ("02 · ПО ПОДПИСКЕ", "Разработчик на месяц",
     "Пакет часов на развитие продукта: новые функции, правки и интеграции без нового договора на каждую задачу.",
     "— пакет часов на месяц<br>— задачи в общем чате<br>— отчёт по каждой задаче",
     "Узнать условия", ACC, True),
]
s = Sec("formats", PAPER)
s.text("kicker", "ФОРМАТЫ", {"lg": 14, "md": 14, "sm": 13, "xs": 12}, "div", 1.3, ACC, 0.2)
s.text("h2", "Два способа работать вместе", {"lg": 48, "md": 40, "sm": 40, "xs": 32}, "h2", 1.1)
for i, (tag, t, d, bl, bt, bc, dark) in enumerate(CARDS, 1):
    s.add(f"card{i}", "rect", color=INK if dark else CARD_L, radius=16, border=None if dark else LINE_L)
    s.text(f"tag{i}", tag, {"lg": 13, "md": 13, "sm": 13, "xs": 12}, "div", 1.3, ACC, 0.15)
    s.text(f"title{i}", t, {"lg": 32, "md": 28, "sm": 28, "xs": 24}, "h3", 1.15, PAPER if dark else INK)
    s.text(f"desc{i}", d, {"lg": 17, "md": 16, "sm": 17, "xs": 15}, "p", 1.5, MUTE_D if dark else MUTE_L)
    s.text(f"list{i}", bl, {"lg": 16, "md": 16, "sm": 16, "xs": 15}, "p", 1.8, PAPER if dark else INK)
    s.add(f"btn{i}", "cont", widgets=btn(bt, bc))

apply_meas(s)
for bp in BPS:
    c = col[bp]
    top = {"lg": 120, "md": 104, "sm": 96, "xs": 72}[bp]
    x0, w0 = c(0, 12) if bp in ("lg", "md") else (c(0, 6) if bp == "sm" else c(0, 4))
    y = s.put(bp, "kicker", x0, top, w0) + 16
    y = s.put(bp, "h2", x0, y, c(0, 8)[1] if bp in ("lg", "md") else w0) + 56
    p = {"lg": 40, "md": 32, "sm": 40, "xs": 24}[bp]
    if bp in ("lg", "md"):
        boxes = [c(0, 6), c(6, 6)]
        ys = [y, y]
    else:
        boxes = [(x0, w0), (x0, w0)]
        ys = [y, None]
    ends = []
    for i in (1, 2):
        bx, bw = boxes[i - 1]
        cy = ys[i - 1] if ys[i - 1] is not None else ends[-1] + 24
        iw = bw - 2 * p
        e = s.put(bp, f"tag{i}", bx + p, cy + p, iw) + 16
        e = s.put(bp, f"title{i}", bx + p, e, iw) + 16
        e = s.put(bp, f"desc{i}", bx + p, e, iw) + 24
        e = s.put(bp, f"list{i}", bx + p, e, iw) + 32
        s.items[f"btn{i}"]["_y"] = e
        s.put(bp, f"btn{i}", bx + p, e, min(iw, 260))
        ends.append(r4(e + BTN_H + p))
        s.pos[bp][f"card{i}"] = dict(x=bx, y=r4(cy), w=bw, h=None, origin=None)
    if bp in ("lg", "md"):     # одинаковая высота карточек, кнопки по одной линии
        bot = max(ends)
        by = max(s.pos[bp]["btn1"]["y"], s.pos[bp]["btn2"]["y"])
        for i in (1, 2):
            s.pos[bp][f"btn{i}"]["y"] = by
            s.pos[bp][f"card{i}"]["h"] = by + BTN_H + p - s.pos[bp][f"card{i}"]["y"]
        y = by + BTN_H + p
    else:
        for i in (1, 2):
            s.pos[bp][f"card{i}"]["h"] = ends[i - 1] - s.pos[bp][f"card{i}"]["y"]
        y = ends[-1]
    s.height[bp] = r4(y + top)
# карточки — первыми (под текстом)
s.order = ["card1", "card2"] + [k for k in s.order if not k.startswith("card")]
secs.append(s)

# ---------------------------------------------------------------- 5. Контакт + форма
FIELDS = [("input", "text", "name", "Имя", "Как к вам обращаться", True),
          ("input", "text", "contact", "Контакт", "Telegram или телефон", True),
          ("textarea", None, "task", "Задача", "Что хотите запустить? Пары предложений достаточно", False)]


def field_html(tag, typ, name, label, ph, req):
    r = " required" if req else ""
    if tag == "textarea":
        return f'  <textarea class="lf-field" name="{name}" data-label="{label}" placeholder="{ph}"{r}></textarea>'
    return f'  <input class="lf-field" type="{typ}" name="{name}" data-label="{label}" placeholder="{ph}"{r}>'


F_HTML = ('<div class="lf" data-lead-form>\n' + "\n".join(field_html(*f) for f in FIELDS) + "\n"
          '  <button type="button" class="lf-submit" data-lead-submit>{{button_text}}</button>\n'
          '  <div class="lf-note">[[note]]</div>\n</div>')
F_CSS = """.lf-field {
  display: block;
  width: 100%;
  box-sizing: border-box;
  margin: 0 0 12px;
  padding: 16px 18px;
  background: {{field_bg}};
  border: 1px solid {{line}};
  border-radius: 8px;
  color: {{text_c}};
  font: inherit;
  font-size: 16px;
  line-height: 1.3;
  outline: none;
  box-shadow: none;
  transition: border-color .2s;
}

.lf-field::placeholder {
  color: {{text_c.a_set(0.45)}};
  opacity: 1;
}

.lf-field:focus {
  border-color: {{accent}};
}

.lf-field.is-invalid {
  border-color: #e5484d;
}

textarea.lf-field {
  min-height: 128px;
  resize: vertical;
}

.lf-submit {
  display: block;
  width: 100%;
  margin-top: 8px;
  padding: 18px;
  background: {{accent}};
  color: {{btn_text}};
  border: none;
  border-radius: 8px;
  font: inherit;
  font-size: 16px;
  cursor: pointer;
  transition: opacity .2s;
}

.lf-submit:hover {
  opacity: 0.9;
}

.lf-submit[disabled] {
  opacity: 0.6;
  cursor: wait;
}

.lf-note {
  margin-top: 12px;
}"""
fields = component(
    "Поля заявки", F_HTML, F_CSS, LEAD_JS,
    sources={"note": [text("Нажимая кнопку, вы соглашаетесь с политикой конфиденциальности", "p", size=12)]},
    tab_list=tabs(("main", "Главные"), ("look", "Оформление")),
    variables=[
        var("button_text", "Текст кнопки", "string", "Отправить заявку"),
        var("form_id", "ID формы (необязательно)", "string", "", js=True),
        var("accent", "Акцент", "color", color(ACC), "look"),
        var("field_bg", "Фон полей", "color", color("#1A1B18"), "look"),
        var("line", "Рамка полей", "color", color(LINE_D), "look"),
        var("text_c", "Текст полей", "color", color(PAPER), "look"),
        var("btn_text", "Текст кнопки", "color", color(INK), "look"),
    ])
FORM_H = 428   # замер на сайте (с внутренними отступами формы)
FP = 25        # отступ виджета формы до полей: widget-form2 5 + form1-cover 15 + metahtml 5

s = Sec("contact", INK)
s.text("kicker", "КОНТАКТ", {"lg": 14, "md": 14, "sm": 13, "xs": 12}, "div", 1.3, ACC, 0.2)
s.text("h2", "Расскажите, что хотите запустить", {"lg": 56, "md": 44, "sm": 44, "xs": 32}, "h2", 1.05)
s.text("sub", "Отвечу в течение дня: что реально сделать, за какой срок и с чего начать. "
       "Техзадание не нужно, хватит пары предложений.", {"lg": 18, "md": 17, "sm": 18, "xs": 16}, "p", 1.5, MUTE_D)
s.text("contacts", "Telegram: @username<br>Почта: hello@example.com", {"lg": 18, "md": 17, "sm": 18, "xs": 16},
       "p", 1.7)
s.add("form", "cont", widgets=[lead_form(fields, form_name="Заявка: вайб-кодинг")], overflow=False)
s.add("fline", "rect", color=LINE_D)
s.text("copy", "© 2026 vibe/coder", 14, "div", 1.4, MUTE_D)
s.text("made", "Сайт собран на Креатиуме вместе с ИИ", 14, "div", 1.4, MUTE_D, align="right", align_xs="left")

apply_meas(s)
for bp in BPS:
    c, Wb = col[bp], W[bp]
    m = c(0, 1)[0]
    top = {"lg": 120, "md": 104, "sm": 96, "xs": 72}[bp]
    if bp in ("lg", "md"):
        lx, lw = c(0, 6) if bp == "lg" else c(0, 7)
        y = s.put(bp, "kicker", lx, top, lw) + 16
        fy = y
        y = s.put(bp, "h2", lx, y, lw) + 24
        y = s.put(bp, "sub", lx, y, lw) + 32
        y = s.put(bp, "contacts", lx, y, lw)
        fx, fw = c(7, 5)
        s.put(bp, "form", fx - FP, fy - 20, fw + 2 * FP)
        y = max(y, fy - 20 + FORM_H) + 96
    else:
        x0, w0 = c(0, 6) if bp == "sm" else c(0, 4)
        y = s.put(bp, "kicker", x0, top, w0) + 16
        y = s.put(bp, "h2", x0, y, w0) + 20
        y = s.put(bp, "sub", x0, y, c(0, 5)[1] if bp == "sm" else w0) + 24
        y = s.put(bp, "contacts", x0, y, w0) + 40
        fw = c(0, 5)[1] if bp == "sm" else w0
        s.put(bp, "form", x0 - FP, y - 20, fw + 2 * FP)
        y += FORM_H - 20 + 72
    s.put(bp, "fline", m, y, Wb - 2 * m, 1)
    y = s.put(bp, "copy", m, y + 24, 300)
    if bp in ("lg", "md", "sm"):
        s.put(bp, "made", -m, y - 20, 360, origin=("right", "top"))
    else:
        y = s.put(bp, "made", m, y + 8, 300)
    s.height[bp] = r4(y + 40)
secs.append(s)

os.makedirs(OUT, exist_ok=True)
for i, s in enumerate(secs, 1):
    save(s.build(), os.path.join(OUT, f"{i}-{s.name}.json"), top="SectionZero")
    print(s.name, s.height)
