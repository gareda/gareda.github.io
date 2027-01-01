const experienceLink = document.querySelector('a[href="#experiencia"]');
const experienceSection = document.getElementById('experiencia');
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

if (experienceLink && experienceSection && !reduceMotion.matches) {
  let animationFrame = 0;

  const stopScrolling = () => {
    if (animationFrame) cancelAnimationFrame(animationFrame);
    animationFrame = 0;
  };

  for (const eventName of ['wheel', 'touchstart', 'pointerdown', 'keydown']) {
    window.addEventListener(eventName, stopScrolling, { passive: true });
  }

  experienceLink.addEventListener('click', (event) => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;

    event.preventDefault();
    stopScrolling();

    const start = window.scrollY;
    const topPadding = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
    const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
    const destination = Math.max(0, Math.min(
      experienceSection.getBoundingClientRect().top + start - topPadding,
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
        history.pushState(null, '', '#experiencia');
      }
    };

    animationFrame = requestAnimationFrame(animate);
  });
}
