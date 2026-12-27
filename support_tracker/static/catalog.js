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
