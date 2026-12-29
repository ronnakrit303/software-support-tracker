const searchArea = document.querySelector('.catalog-search');

if (searchArea) {
  const search = searchArea.querySelector('input');
  const items = [...document.querySelectorAll('.catalog-list li')];
  const empty = document.querySelector('.catalog-empty');

  searchArea.hidden = false;
  search.addEventListener('input', () => {
    const query = search.value.trim().toLowerCase();
    for (const item of items) {
      item.hidden = !item.textContent.toLowerCase().includes(query);
    }
    empty.hidden = items.some(item => !item.hidden);
  });
}

const homePicker = document.querySelector('.workspace--intro #stack');
const languageSwitch = document.querySelector('.locale-link');

if (homePicker && languageSwitch && window.location.pathname === '/') {
  homePicker.addEventListener('change', () => {
    const target = new URL(languageSwitch.href);
    for (const select of homePicker.querySelectorAll('select')) {
      target.searchParams.set(select.name, select.value);
    }
    languageSwitch.href = target.toString();
  });
}
