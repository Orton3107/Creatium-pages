// Разметка: корень с data-lead-form, кнопка с data-lead-submit, у полей name + data-label.
var root = el.querySelector('[data-lead-form]') || el.querySelector('.lf') || el;
var btn = root.querySelector('[data-lead-submit]') || root.querySelector('.lf-submit');
var inputs = Array.prototype.slice.call(root.querySelectorAll('input[name], textarea[name], select[name]'));
var form = null;
var busyTimer = null;

// Форма Креатиума — ближайший предок-компонент с методом submit().
// Так каждый экземпляр находит свою форму, id не нужен.
function findForm() {
  if (params.form_id) {
    try {
      var byId = page.getComponent(params.form_id);
      if (byId && typeof byId.submit === 'function') return byId;
    } catch (e) {}
  }
  for (var n = el.parentElement; n; n = n.parentElement) {
    if (!n.classList || !n.classList.contains('node')) continue;
    var c = null;
    try { c = page.getComponent(n); } catch (e) {}
    if (c && typeof c.submit === 'function' && typeof c.on === 'function') return c;
  }
  return null;
}

function setBusy(on) {
  btn.disabled = on;
  clearTimeout(busyTimer);
  // если заявка не ушла (нет сети и т.п.), через 10 с кнопка снова активна
  if (on) busyTimer = setTimeout(function () { btn.disabled = false; }, 10000);
}

function attach() {
  if (form) return form;
  form = findForm();
  if (!form) return null;

  // Дописываем свои поля в заявку
  form.on('before-submit', function (event) {
    // Группируем по name: радиокнопки и группы галочек дают одно поле заявки
    var groups = {}, order = [];
    inputs.forEach(function (i) {
      if (!i.name || i.type === 'button' || i.type === 'submit') return;
      if (!groups[i.name]) { groups[i.name] = []; order.push(i.name); }
      groups[i.name].push(i);
    });
    order.forEach(function (name) {
      var list = groups[name], first = list[0], v;
      if (first.type === 'radio') {
        var on = list.filter(function (i) { return i.checked; })[0];
        v = on ? on.value : '';
      } else if (first.type === 'checkbox') {
        v = list.length === 1
          ? (first.checked ? 'Да' : 'Нет')
          : list.filter(function (i) { return i.checked; }).map(function (i) { return i.value; }).join(', ');
      } else {
        v = String(first.value || '').trim();
      }
      if (v === '') return;
      var holder = first.getAttribute('data-label') ? first : first.closest('[data-label]');
      event.fields.push({
        name: (holder && holder.getAttribute('data-label')) || first.placeholder || name, // подпись в заявке
        uid: 'custom-' + name,                                                            // ID для интеграций
        value: v
      });
    });
  });

  // Заявка отправлена — очищаем поля
  form.on('submit', function () {
    inputs.forEach(function (i) {
      if (i.type === 'checkbox' || i.type === 'radio') i.checked = false; else if (i.tagName === 'SELECT') i.selectedIndex = 0; else i.value = '';
    });
    setBusy(false);
  });
  return form;
}

function validate() {
  for (var k = 0; k < inputs.length; k++) {
    var i = inputs[k];
    i.setCustomValidity('');
    if (i.type === 'tel' && i.value.trim() !== '' && i.value.replace(/\D/g, '').length < 10) {
      i.setCustomValidity('Введите номер телефона полностью');
    }
    if (!i.checkValidity()) {
      i.classList.add('is-invalid');
      i.reportValidity();
      i.focus();
      return false;
    }
  }
  return true;
}

inputs.forEach(function (i) {
  i.addEventListener('input', function () {
    i.classList.remove('is-invalid');
    i.setCustomValidity('');
  });
  if (i.tagName !== 'TEXTAREA') {
    i.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { e.preventDefault(); btn.click(); }
    });
  }
});

btn.addEventListener('click', function () {
  if (btn.disabled || !validate()) return;
  if (!attach()) {
    console.warn('[lead-form] Компонент должен лежать внутри формы Креатиума');
    page.showErrorMessage('Форма не настроена', 'Положите компонент внутрь формы Креатиума.');
    return;
  }
  setBusy(true);
  form.submit();
});

attach();