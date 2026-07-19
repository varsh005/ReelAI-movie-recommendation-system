// ReelAI global script - navbar scroll behavior, dropdown, message auto-dismiss

document.addEventListener('DOMContentLoaded', function () {
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        const onScroll = () => {
            if (window.scrollY > 40) navbar.classList.add('scrolled');
            else navbar.classList.remove('scrolled');
        };
        window.addEventListener('scroll', onScroll);
        onScroll();
    }

    // Mobile menu toggle
    const toggle = document.querySelector('.mobile-menu-toggle');
    const links = document.querySelector('.nav-links');
    if (toggle && links) {
        toggle.addEventListener('click', () => {
            links.classList.toggle('mobile-open');
        });
    }

    // Auto-remove toast messages after animation ends
    document.querySelectorAll('.msg').forEach((msg) => {
        setTimeout(() => msg.remove(), 5000);
    });

    // Horizontal row scroll with buttons (if present)
    document.querySelectorAll('.row-scroll').forEach((row) => {
        row.addEventListener('wheel', (e) => {
            if (Math.abs(e.deltaY) > Math.abs(e.deltaX)) {
                e.preventDefault();
                row.scrollLeft += e.deltaY;
            }
        }, { passive: false });
    });
});
