let animationFrame = 0;

const stopScrolling = () => {
  if (animationFrame) cancelAnimationFrame(animationFrame);
  animationFrame = 0;
};

for (const eventName of ['wheel', 'touchstart', 'pointerdown', 'keydown']) {
  window.addEventListener(eventName, stopScrolling, { passive: true });
}

document.querySelectorAll(
  'a[href="#inicio"], a[href="#experiencia"], a[href="#proyectos"], a[href="#certificaciones"], a[href="#eventos"]',
).forEach((link) => {
  const section = document.querySelector(link.getAttribute('href'));
  if (!section) return;

  link.addEventListener('click', (event) => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;

    event.preventDefault();
    stopScrolling();

    const start = window.scrollY;
    const topPadding = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
    const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
    const destination = link.hash === '#inicio' ? 0 : Math.max(0, Math.min(
      section.getBoundingClientRect().top + start - topPadding,
      maxScroll,
    ));
    const duration = 1600;
    let startTime;

    const animate = (time) => {
      if (startTime === undefined) startTime = time;
      const progress = Math.min((time - startTime) / duration, 1);
      const eased = progress < 0.5
        ? 4 * progress ** 3
        : 1 - ((-2 * progress + 2) ** 3) / 2;

      window.scrollTo(0, start + (destination - start) * eased);

      if (progress < 1) {
        animationFrame = requestAnimationFrame(animate);
      } else {
        animationFrame = 0;
        history.pushState(null, '', link.getAttribute('href'));
      }
    };

    animationFrame = requestAnimationFrame(animate);
  });
});
