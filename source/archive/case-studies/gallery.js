const gallery = document.querySelector('#gallery');
const sources = document.querySelector('.sources');
const arrows = document.querySelector('.arrows');
const [previous, next] = arrows.children;

function updateArrows() {
  const end = gallery.scrollWidth - gallery.clientWidth;
  previous.setAttribute('aria-disabled', gallery.scrollLeft <= 1);
  next.setAttribute('aria-disabled', gallery.scrollLeft >= end - 1);
}

function move(direction) {
  const slides = gallery.querySelectorAll('a:not([hidden])');
  if (slides.length < 2) return;
  const step = slides[1].offsetLeft - slides[0].offsetLeft;
  gallery.scrollBy({ left: direction * step });
}

previous.addEventListener('click', () => move(-1));
next.addEventListener('click', () => move(1));
gallery.addEventListener('keydown', event => {
  if (event.altKey || event.ctrlKey || event.metaKey) return;
  if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
  event.preventDefault();
  const direction = event.key === 'ArrowRight' ? 1 : -1;
  if (event.target === gallery) return move(direction);
  const slides = [...gallery.querySelectorAll('a:not([hidden])')];
  slides[slides.indexOf(event.target) + direction]?.focus();
});

function selectSource(button) {
  for (const option of sources.children)
    option.setAttribute('aria-pressed', option === button);
  for (const slide of gallery.children)
    slide.hidden = slide.dataset.store !== button.dataset.source;
  gallery.scrollTo({ left: 0, behavior: 'instant' });
  updateArrows();
}

if (sources) {
  sources.hidden = false;
  for (const button of sources.children)
    button.addEventListener('click', () => selectSource(button));
  selectSource(sources.firstElementChild);
}
arrows.hidden = false;
gallery.addEventListener('scroll', updateArrows, { passive: true });
new ResizeObserver(updateArrows).observe(gallery);
updateArrows();
