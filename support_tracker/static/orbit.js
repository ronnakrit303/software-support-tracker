const motionPreference = window.matchMedia('(prefers-reduced-motion: no-preference)');
const panel = document.querySelector('.orbit-panel');
const control = panel.querySelector('.orbit-control');
const [icon, label] = control.children;

function updateControl() {
  const paused = panel.classList.contains('is-paused');
  icon.textContent = paused ? '▶' : 'Ⅱ';
  label.textContent = paused ? control.dataset.play : control.dataset.pause;
}

control.addEventListener('click', () => {
  panel.classList.toggle('is-paused');
  updateControl();
});

function allowMotion() {
  control.hidden = !motionPreference.matches;
  panel.classList.toggle('can-animate', motionPreference.matches);
}

motionPreference.addEventListener('change', allowMotion);
allowMotion();
