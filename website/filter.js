const search = document.querySelector('#search');
const statusFilter = document.querySelector('#status');
const cards = [...document.querySelectorAll('[data-report]')];
const empty = document.querySelector('#empty');

function filterReports() {
  const term = search.value.trim().toLowerCase();
  const status = statusFilter.value;
  let visible = 0;
  for (const card of cards) {
    const matchesText = card.textContent.toLowerCase().includes(term);
    card.hidden = !matchesText || (status !== '' && card.dataset.state !== status);
    if (!card.hidden) visible++;
  }
  empty.hidden = visible !== 0;
}

search.addEventListener('input', filterReports);
statusFilter.addEventListener('change', filterReports);
document.querySelector('.filters').hidden = false;
