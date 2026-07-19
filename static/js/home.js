// Home page interactions: hero background randomizer safeguard, lazy fade-in for cards

document.addEventListener('DOMContentLoaded', function () {
    const cards = document.querySelectorAll('.movie-card');
    const observer = ('IntersectionObserver' in window) ? new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1 }) : null;

    cards.forEach((card) => {
        card.style.opacity = '0';
        card.style.transition = 'opacity 0.4s ease';
        if (observer) observer.observe(card);
        else card.style.opacity = '1';
    });
});
