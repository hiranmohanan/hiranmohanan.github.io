const root = document.documentElement;
const theme = document.querySelector('#theme');
const system = matchMedia('(prefers-color-scheme: dark)');

function syncTheme() {
  const dark = root.dataset.theme ? root.dataset.theme === 'dark' : system.matches;
  theme.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
  theme.classList.toggle('dark', dark);
}

theme.addEventListener('click', () => {
  root.dataset.theme = theme.classList.contains('dark') ? 'light' : 'dark';
  try { localStorage.setItem('theme', root.dataset.theme); } catch {}
  syncTheme();
});
system.addEventListener('change', syncTheme);
window.addEventListener('pageshow', () => {
  try {
    const saved = localStorage.getItem('theme');
    if (saved === 'light' || saved === 'dark') root.dataset.theme = saved;
  } catch {}
  syncTheme();
});
syncTheme();
theme.hidden = false;

const filters = document.querySelector('#filters');
filters?.addEventListener('click', ({ target }) => {
  if (!target.matches('button')) return;
  for (const button of filters.children)
    button.setAttribute('aria-pressed', String(button === target));
  for (const card of document.querySelectorAll('.project'))
    card.hidden = target.textContent !== 'All' && target.textContent !== card.dataset.category;
});

const illustration = document.querySelector('.illustration');
if (illustration && 'IntersectionObserver' in window) {
  const toggle = illustration.querySelector('.motion-toggle');
  toggle.hidden = false;
  toggle.addEventListener('click', () => {
    const paused = illustration.classList.toggle('paused');
    toggle.setAttribute('aria-label', paused ? 'Resume illustration' : 'Pause illustration');
  });
  new IntersectionObserver(([entry]) => {
    illustration.classList.toggle('visible', entry.isIntersecting);
  }).observe(illustration);
}
