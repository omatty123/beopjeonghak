(() => {
  const form = document.querySelector('.catalog-search');
  const input = document.getElementById('book-search');
  const count = document.getElementById('book-count');
  const groups = Array.from(document.querySelectorAll('.catalog-group'));
  const empty = document.querySelector('.catalog-empty');
  const normalize = text => text.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '');
  const books = Array.from(document.querySelectorAll('.catalog-book'), link => ({
    row: link.parentElement,
    terms: normalize(link.textContent)
  }));
  function search() {
    const terms = input.value.trim().split(/\s+/).map(normalize);
    let visible = 0;
    for (const {row, terms: title} of books) {
      row.hidden = !terms.every(term => title.includes(term));
      if (!row.hidden) visible++;
    }
    for (const group of groups) {
      group.hidden = !group.querySelector('li:not([hidden])');
      const index = document.querySelector('.catalog-index a[href="#' + group.id + '"]');
      index.hidden = group.hidden;
    }
    empty.hidden = visible !== 0;
    count.textContent = visible + (visible === 1 ? ' book' : ' books');
  }
  form.hidden = false;
  form.addEventListener('submit', event => event.preventDefault());
  input.addEventListener('input', search);
  form.addEventListener('reset', () => {
    input.value = '';
    search();
    input.focus();
  });
  search();
})();
