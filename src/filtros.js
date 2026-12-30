const sector = document.querySelector('select');
const projects = document.querySelectorAll('[data-sector]');

function filterProjects() {
  let count = 0;
  for (const project of projects) {
    project.hidden = sector.value !== '' && project.dataset.sector !== sector.value;
    if (!project.hidden) count++;
  }
  document.querySelector('output').textContent = `${count} de ${projects.length}`;
}

sector.parentElement.hidden = false;
sector.addEventListener('change', filterProjects);
window.addEventListener('pageshow', filterProjects);
