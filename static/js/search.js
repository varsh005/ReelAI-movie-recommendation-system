// Search page: auto-submit filters on change

document.addEventListener('DOMContentLoaded', function () {
    const genreSelect = document.querySelector('#genre-filter');
    const sortSelect = document.querySelector('#sort-filter');
    const form = document.querySelector('#search-filter-form');

    if (genreSelect && form) {
        genreSelect.addEventListener('change', () => form.submit());
    }
    if (sortSelect && form) {
        sortSelect.addEventListener('change', () => form.submit());
    }
});
