document.addEventListener('DOMContentLoaded', () => {
  const hero = document.querySelector('.hero');
  hero.animate(
    [
      { transform: 'translateY(24px)', opacity: 0 },
      { transform: 'translateY(0)', opacity: 1 }
    ],
    { duration: 700, easing: 'ease-out', fill: 'forwards' }
  );
});
