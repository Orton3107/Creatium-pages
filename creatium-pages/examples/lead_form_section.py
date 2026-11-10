"""Эталон: HTML-секция «текст + форма заявки». Запуск: python3 lead_form_section.py <куда.json>
Новая секция с формой = скопировать этот файл и поменять FIELDS, тексты, CSS.
Все тексты — слоты [[имя]] + text(...), не строки в HTML и не настройки панели."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from creatium import *

# (тег, type, name, подпись в заявке, placeholder, обязательное)
FIELDS = [
    ("input", "text", "name", "Имя", "Ваше имя", True),
    ("input", "tel", "phone", "Телефон", "Телефон", True),
    ("input", "email", "email", "E-mail", "E-mail", False),
    ("textarea", None, "comment", "Комментарий", "Комментарий или запрос", False),
]

def field_html(tag, typ, name, label, ph, req):
    r = " required" if req else ""
    star = " *" if req else ""
    if tag == "textarea":
        return f'  <textarea class="lf-field" name="{name}" data-label="{label}" placeholder="{ph}{star}"{r}></textarea>'
    return f'  <input class="lf-field" type="{typ}" name="{name}" data-label="{label}" placeholder="{ph}{star}"{r}>'

HTML = ('<div class="lf" data-lead-form>\n' + "\n".join(field_html(*f) for f in FIELDS) + "\n"
        '  <button type="button" class="lf-submit" data-lead-submit>{{button_text}}</button>\n'
        '  <div class="lf-note">[[note]]</div>\n'
        '</div>')

CSS = """.lf {
  max-width: {{maxwidth}}px;
  margin: 0 auto;
}

.lf-field {
  display: block;
  width: 100%;
  box-sizing: border-box;
  margin: 0 0 {{gap}}px;
  padding: 16px 18px;
  background: {{field_bg}};
  border: 1px solid {{accent}};
  border-radius: {{radius}}px;
  color: {{accent}};
  font: inherit;
  font-size: {{font_size}}px;
  line-height: 1.3;
  outline: none;
  box-shadow: none;
  transition: border-color .2s, box-shadow .2s;
}

.lf-field::placeholder {
  color: {{accent.a_set(0.7)}};
  opacity: 1;
}

.lf-field:focus {
  box-shadow: 0 0 0 3px {{accent.a_set(0.25)}};
}

.lf-field.is-invalid {
  border-color: #e5484d;
  box-shadow: 0 0 0 3px rgba(229, 72, 77, 0.25);
}

textarea.lf-field {
  min-height: 120px;
  resize: vertical;
}

.lf-submit {
  display: block;
  width: 100%;
  padding: 16px;
  background: {{accent}};
  color: {{btn_text}};
  border: none;
  border-radius: {{radius}}px;
  font: inherit;
  font-size: {{font_size}}px;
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

INFO = ("<b>Как это работает</b><br>Компонент лежит внутри стандартной формы Креатиума без полей. "
           "Кнопка запускает отправку этой формы, а значения полей дописываются в заявку "
           "(раздел «Заявки», CRM, уведомления). Подпись поля в заявке берётся из атрибута "
           "<code>data-label</code>, ID для интеграций — <code>custom-</code> + <code>name</code>. "
           "Поля меняются во вкладке HTML.")

fields = component(
    "Поля заявки", HTML, CSS, LEAD_JS,
    sources={"note": [text("Нажимая кнопку, вы соглашаетесь с политикой конфиденциальности", "p", size=12, align="center")]},
    tab_list=tabs(("main", "Главные"), ("look", "Оформление")),
    variables=[
        var("button_text", "Текст кнопки", "string", "Отправить заявку"),
        var("form_id", "ID формы (необязательно)", "string", "", js=True),
        var("info", "", "info", message=INFO),
        var("accent", "Акцент (рамка, текст, кнопка)", "color", color("#e6c8ad"), "look"),
        var("field_bg", "Фон полей", "color", color("#2b2623"), "look"),
        var("btn_text", "Текст кнопки", "color", color("#1f1b18"), "look"),
        var("font_size", "Размер текста", "number", 16, "look", min=12, max=22),
        var("radius", "Скругление", "number", 0, "look", min=0, max=30),
        var("gap", "Отступ между полями", "number", 16, "look", min=4, max=40),
        var("maxwidth", "Макс. ширина, px", "number", 520, "look", min=280, max=900),
    ])

SEC_HTML = """<div class="lead">
  <div class="lead-text">
    <div class="lead-kicker">[[kicker]]</div>
    <div class="lead-title">[[title]]</div>
    <div class="lead-sub">[[subtitle]]</div>
  </div>
  <div class="lead-form">[[cont]]</div>
</div>"""

SEC_CSS = """.lead {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 60px;
  align-items: center;
}

.lead-kicker {
  margin-bottom: 16px;
}

.lead-title {
  margin-bottom: 20px;
}

<% if (layout == 'center') { %>
.lead { grid-template-columns: 1fr; text-align: center; gap: 40px; }
.lead-text { max-width: 640px; margin: 0 auto; }
<% } %>

.screen-sm .lead,
.screen-xs .lead {
  grid-template-columns: 1fr;
  gap: 32px;
}"""

sec = section(
    "Заявка: текст + форма", SEC_HTML, SEC_CSS, bg="#1f1b18", pad=(90, 90),
    sources={
        "kicker": [text("СОТРУДНИЧЕСТВО", "div", size=13, tracking=0.15)],
        "title": [text("Получите персональное предложение", "h2", size=48, leading=1.1, size_xs=34)],
        "subtitle": [text("Оставьте контакты — подготовим условия и свяжемся в течение дня.", "p", size=18, leading=1.5)],
        "cont": [lead_form(fields)],
    },
    tab_list=tabs(("main", "Главные"), ("look", "Оформление")),
    variables=[
        var("info", "", "info", message="Тексты редактируются прямо на странице — это обычные текстовые виджеты Креатиума."),
        var("layout", "Расположение", "btngroup", "split", "look", values={"split": "Текст слева", "center": "По центру"}),
    ])

if __name__ == "__main__":
    save(sec, sys.argv[1] if len(sys.argv) > 1 else "lead-form-section.json", top="SectionMetaHtml")
