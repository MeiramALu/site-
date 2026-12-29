// Мобильное меню
const burger = document.querySelector('.burger');
const nav = document.querySelector('.nav');
function toggleMenu(open) {
  nav.classList.toggle('open', open);
  burger.setAttribute('aria-expanded', open);
  burger.querySelector('span').textContent = open ? 'Закрыть' : 'Меню';
  document.body.classList.toggle('menu-open', open);
}
burger.addEventListener('click', () => toggleMenu(!nav.classList.contains('open')));
nav.addEventListener('click', e => { if (e.target.closest('a')) toggleMenu(false); });
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && nav.classList.contains('open')) { toggleMenu(false); burger.focus(); }
});

// Поиск в шапке: в каталоге фильтрует страницу, на остальных показывает подсказки
const search = document.querySelector('#search');
const found = document.querySelector('#found');
const norm = s => s.toLowerCase().replace(/ё/g, 'е');
const stem = s => norm(s).split(/\s+/).filter(Boolean).map(w => w.length > 4 ? w.replace(/[аеиоуыэюяьй]+$/, '') : w);

if (document.querySelector('.cat-layout')) {
  const count = document.querySelector('.count');
  const filter = () => {
    const words = stem(search.value);
    let total = 0;
    document.querySelectorAll('.group').forEach(g => {
      const title = g.querySelector('h2').textContent;
      let n = 0;
      g.querySelectorAll('.item').forEach(i => {
        const text = norm(title + ' ' + i.textContent);
        i.hidden = !words.every(w => text.includes(w));
        if (!i.hidden) n++;
      });
      g.hidden = !n;
      total += n;
    });
    document.querySelector('.empty').hidden = total > 0;
    count.textContent = words.length ? `По запросу «${search.value.trim()}» найдено: ${total}` : '';
  };
  search.addEventListener('input', () => { filter(); scrollTo({top: 0, behavior: 'instant'}); });
  search.form.addEventListener('submit', e => { e.preventDefault(); search.blur(); });
  filter();

  // Подсветка текущего раздела в боковом меню
  const side = new Map([...document.querySelectorAll('.side a')].map(a => [a.hash.slice(1), a]));
  const spy = new IntersectionObserver(list => list.forEach(e => {
    if (!e.isIntersecting) return;
    side.forEach(a => a.removeAttribute('aria-current'));
    const a = side.get(e.target.id);
    a.setAttribute('aria-current', 'true');
    a.parentElement.scrollTo({left: a.offsetLeft - 20, behavior: 'smooth'});
  }), {rootMargin: '-30% 0px -65% 0px'});
  document.querySelectorAll('.group').forEach(g => spy.observe(g));
} else {
  let timer, last = 0, active = -1;
  const options = () => [...found.querySelectorAll('a')];
  const close = () => { found.hidden = true; active = -1; search.setAttribute('aria-expanded', 'false'); search.removeAttribute('aria-activedescendant'); };
  const mark = n => {
    const o = options();
    if (!o.length) return;
    active = (n + o.length) % o.length;
    o.forEach((a, i) => a.setAttribute('aria-selected', i === active));
    search.setAttribute('aria-activedescendant', o[active].id);
    o[active].scrollIntoView({block: 'nearest'});
  };
  const row = (r, i) => {
    const a = document.createElement('a');
    a.href = r.url; a.id = 'found-' + i; a.setAttribute('role', 'option'); a.tabIndex = -1;
    if (r.image) { const img = new Image(64, 48); img.src = r.image; img.alt = ''; a.append(img); }
    const t = document.createElement('span'), s = document.createElement('small');
    t.textContent = r.name; s.textContent = r.type; t.append(s); a.append(t);
    return a;
  };
  const load = async () => {
    const q = search.value.trim(), id = ++last;
    if (q.length < 2) return close();
    try {
      const data = await (await fetch(search.dataset.url + '?q=' + encodeURIComponent(q))).json();
      if (id !== last) return;
      active = -1;
      if (data.items.length) {
        const all = row({url: search.form.action + '?q=' + encodeURIComponent(q), name: `Показать все: ${data.total}`, type: ''}, 'all');
        all.className = 'all';
        found.replaceChildren(...data.items.map(row), all);
      } else {
        const p = document.createElement('p');
        p.textContent = 'Ничего не нашлось. Оставьте заявку, и мы проверим вручную.';
        found.replaceChildren(p);
      }
      found.hidden = false;
      search.setAttribute('aria-expanded', 'true');
    } catch { close(); }  // без подсказок поиск всё равно работает по Enter
  };
  search.setAttribute('role', 'combobox');
  search.setAttribute('aria-controls', 'found');
  search.setAttribute('aria-expanded', 'false');
  search.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(load, 180); });
  search.addEventListener('focus', () => { if (search.value) load(); });
  search.addEventListener('keydown', e => {
    if (e.key === 'Escape') { close(); return; }
    if (found.hidden) return;
    if (e.key === 'ArrowDown') { e.preventDefault(); mark(active + 1); }
    if (e.key === 'ArrowUp') { e.preventDefault(); mark(active < 0 ? -1 : active - 1); }
    if (e.key === 'Enter' && active >= 0) { e.preventDefault(); options()[active].click(); }
  });
  document.addEventListener('pointerdown', e => { if (!search.form.contains(e.target)) close(); });
  search.form.addEventListener('focusout', e => { if (!search.form.contains(e.relatedTarget)) close(); });
}

// Появление блоков при прокрутке: только то, что ниже экрана, чтобы ничего не мигало
if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const show = new IntersectionObserver(list => {
    list.filter(e => e.isIntersecting).forEach((e, i) => {
      e.target.style.transitionDelay = Math.min(i, 5) * 70 + 'ms';
      e.target.classList.add('seen');
      show.unobserve(e.target);
      setTimeout(() => { e.target.classList.remove('wait', 'seen'); e.target.style.transitionDelay = ''; }, 1200);
    });
  }, {rootMargin: '0px 0px -8% 0px'});
  // сначала все замеры, потом все правки классов: иначе браузер пересчитывает раскладку на каждом блоке
  const below = [...document.querySelectorAll('.card, .cat, .service, .steps li, .logo-tile, .about dl div, .map-card, .timeline li, .values div, .doc-list li, .client-list li, .partner-list>li')]
    .filter(el => el.getBoundingClientRect().top > innerHeight);
  below.forEach(el => { el.classList.add('wait'); show.observe(el); });
}

// Опросный лист: набор полей зависит от типа оборудования, справа виден текст запроса
const req = document.querySelector('#request');
if (req) {
  const FIELDS = JSON.parse(document.querySelector('#fields').textContent);
  const values = JSON.parse(document.querySelector('#values').textContent);
  const type = req.elements.type;
  const box = document.querySelector('#params');
  const out = document.querySelector('#out');
  const status = req.querySelector('.status');

  const build = () => {
    const line = (k, v) => v && v.trim() ? `${k}: ${v.trim()}\n` : '';
    const f = req.elements;
    let t = `Оборудование: ${type.selectedOptions[0].textContent}\n` + line('Марка или модель', f.model.value) + line('Количество', f.qty.value);
    box.querySelectorAll('input').forEach(i => { t += line(i.dataset.name, i.value); });
    t += line('Комментарий', f.comment.value);
    const who = line('Компания', f.company.value) + line('Имя', f.name.value) + line('Телефон или почта', f.contact.value);
    return (t + (who ? '\n' + who : '')).trim();
  };
  const render = () => { out.textContent = build(); };
  const fields = () => {
    box.replaceChildren(...FIELDS[type.selectedOptions[0].dataset.kind].map(name => {
      const l = document.createElement('label');
      const i = document.createElement('input');
      i.dataset.name = name;
      i.name = 'param:' + name;
      i.maxLength = 300;
      i.value = values[name] || '';
      l.append(name, i);
      return l;
    }));
    render();
  };
  type.addEventListener('change', fields);
  req.addEventListener('input', () => { status.textContent = ''; render(); });
  document.querySelector('#copy').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(build());
      status.textContent = 'Текст скопирован';
    } catch {
      getSelection().selectAllChildren(out);
      status.textContent = 'Текст выделен. Нажмите Ctrl+C, чтобы скопировать';
    }
  });
  fields();
}

// Тень у шапки только после прокрутки: вверху страницы шапка сливается с баннером
const bar = document.querySelector('.top');
const shade = () => bar.classList.toggle('scrolled', scrollY > 8);
addEventListener('scroll', shade, {passive: true});
shade();

// Телефон: насколько поднять шапку, чтобы скрылся только ряд с логотипом
const logo = bar.querySelector('.logo');
const lift = () => bar.style.setProperty('--lift', `-${logo.offsetTop + logo.offsetHeight}px`);
addEventListener('resize', lift);
lift();
