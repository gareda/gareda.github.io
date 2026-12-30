const sectorFilter = document.querySelector('select');
const projectCards = document.querySelectorAll('[data-sector]');

function filterProjects() {
  let count = 0;
  for (const card of projectCards) {
    card.hidden = sectorFilter.value !== '' && card.dataset.sector !== sectorFilter.value;
    if (!card.hidden) count++;
  }
  document.querySelector('output').textContent = `${count} de ${projectCards.length}`;
}

sectorFilter.parentElement.hidden = false;
sectorFilter.addEventListener('change', filterProjects);
window.addEventListener('pageshow', filterProjects);
