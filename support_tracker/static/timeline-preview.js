const preview = document.querySelector('.support-preview');
const control = preview.querySelector('.preview-motion');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

function updateMotion() {
  control.hidden = reducedMotion.matches;
  preview.classList.toggle('has-motion', !reducedMotion.matches);
}

control.addEventListener('click', () => {
  const paused = preview.classList.toggle('is-paused');
  control.textContent = paused ? control.dataset.play : control.dataset.pause;
});

const visibility = new IntersectionObserver(([entry]) => {
  preview.classList.toggle('is-offscreen', !entry.isIntersecting);
});
visibility.observe(preview);
document.addEventListener('visibilitychange', () => {
  preview.classList.toggle('is-hidden', document.hidden);
});
reducedMotion.addEventListener('change', updateMotion);
updateMotion();
