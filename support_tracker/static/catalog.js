const form = document.querySelector('#stack');

if (form) {
  const picker = form.querySelector('.picker');
  const panel = form.querySelector('#product-search');
  const search = panel.querySelector('input');
  const results = panel.querySelector('.search-results');
  const count = panel.querySelector('#catalog-count');
  const pages = panel.querySelector('.search-pages');
  const previous = pages.querySelector('[data-page="previous"]');
  const next = pages.querySelector('[data-page="next"]');
  const empty = form.querySelector('.picker-empty');
  const actions = form.querySelectorAll('.stack-form-actions button');
  const selectionCount = form.querySelector('.stack-count');
  const language = document.querySelector('.locale-link');
  const plannerLink = document.querySelector('.planner-link');
  const initialPlan = plannerLink.href;
  const rowTemplate = form.querySelector('#product-row');
  const versionGroup = form.querySelector('#unconfirmed-versions');
  const pageSize = 8;
  let page = 0;

  const normalize = value => value.toLowerCase().replace(/[\p{P}\p{Z}\p{S}]/gu, '');
  const catalog = new Map(JSON.parse(form.querySelector('#catalog-data').textContent).map(product => [
    product.slug, { ...product, terms: [normalize(product.name), normalize(product.slug)] },
  ]));
  const stack = new Map([...picker.querySelectorAll('[data-product]')].map(row => [
    row.dataset.product, row,
  ]));

  function renderResults() {
    const query = normalize(search.value);
    const matches = [...catalog.values()].filter(product =>
      !stack.has(product.slug) && product.terms.some(term => term.includes(query)),
    );
    page = Math.min(page, Math.max(0, Math.ceil(matches.length / pageSize) - 1));
    const start = page * pageSize;
    results.replaceChildren(...matches.slice(start, start + pageSize).map(product => {
      const item = document.createElement('li');
      const button = document.createElement('button');
      button.type = 'button';
      button.dataset.add = product.slug;
      button.textContent = product.name;
      const plus = document.createElement('span');
      plus.textContent = '+';
      plus.setAttribute('aria-hidden', 'true');
      button.append(plus);
      item.append(button);
      return item;
    }));
    count.textContent = matches.length
      ? count.dataset.range.replace('{first}', start + 1)
        .replace('{last}', Math.min(start + pageSize, matches.length)).replace('{total}', matches.length)
      : count.dataset.empty;
    pages.hidden = matches.length <= pageSize;
    previous.disabled = page === 0;
    next.disabled = start + pageSize >= matches.length;
  }

  function updateStack() {
    empty.hidden = stack.size !== 0;
    actions.forEach(button => { button.disabled = stack.size === 0; });
    selectionCount.textContent = selectionCount.dataset.format.replace('{count}', stack.size);
    const query = new URLSearchParams([...stack].map(([slug, row]) => [slug, row.querySelector('select').value]));
    const plan = new URL(initialPlan);
    plan.search = query.toString();
    if (document.documentElement.lang === 'en') plan.searchParams.set('lang', 'en');
    plannerLink.href = stack.size ? plan.href : initialPlan;
    const target = new URL(language.href);
    target.search = query.toString();
    target.searchParams.set('selection', 'custom');
    if (language.hreflang === 'en') target.searchParams.set('lang', 'en');
    language.href = target.href;
  }

  function addProduct(slug) {
    if (stack.has(slug)) return;
    const product = catalog.get(slug);
    const row = rowTemplate.content.firstElementChild.cloneNode(true);
    const label = row.querySelector('label');
    const select = row.querySelector('select');
    const remove = row.querySelector('.remove-product');
    row.dataset.product = slug;
    label.htmlFor = slug;
    label.textContent = product.name;
    select.id = slug;
    select.name = slug;
    select.append(...product.reviewed.map(cycle => new Option(cycle, cycle)));
    if (product.unreviewed.length) {
      const group = versionGroup.content.firstElementChild.cloneNode(true);
      group.append(...product.unreviewed.map(cycle => new Option(cycle, cycle)));
      select.append(group);
    }
    select.value = product.default;
    remove.setAttribute('aria-label', remove.dataset.label.replace('{name}', product.name));
    picker.append(row);
    stack.set(slug, row);
    renderResults();
    updateStack();
    select.focus();
  }

  panel.hidden = false;
  search.addEventListener('input', () => {
    page = 0;
    renderResults();
  });
  panel.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      event.preventDefault();
      search.value = '';
      page = 0;
      renderResults();
      search.focus();
    } else if (event.target === search && (event.key === 'Enter' || event.key === 'ArrowDown')) {
      event.preventDefault();
      results.querySelector('button')?.focus();
    }
  });
  results.addEventListener('click', event => {
    const button = event.target.closest('[data-add]');
    if (button) addProduct(button.dataset.add);
  });
  pages.addEventListener('click', event => {
    const direction = event.target.dataset.page;
    if (!direction) return;
    page += direction === 'next' ? 1 : -1;
    renderResults();
    results.querySelector('button')?.focus();
  });
  picker.addEventListener('click', event => {
    const button = event.target.closest('.remove-product');
    if (!button) return;
    event.preventDefault();
    const row = button.closest('[data-product]');
    const neighbor = row.nextElementSibling ?? row.previousElementSibling;
    stack.delete(row.dataset.product);
    row.remove();
    updateStack();
    renderResults();
    (neighbor?.querySelector('select') ?? search).focus();
  });
  picker.addEventListener('change', updateStack);
  renderResults();
  updateStack();
}
