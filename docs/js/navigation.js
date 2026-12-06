(() => {
    const header = document.querySelector('.site-header');
    const navigation = header.querySelector('.quick-nav');
    const activeSection = navigation.querySelector('[aria-current="page"]');
    const backToTop = document.getElementById('backToTop');

    function updateHeaderLayout() {
        document.documentElement.style.setProperty('--catalog-header-offset', `${header.offsetHeight + 14}px`);
        const navBounds = navigation.getBoundingClientRect();
        const activeBounds = activeSection.getBoundingClientRect();
        if (activeBounds.left < navBounds.left || activeBounds.right > navBounds.right) {
            navigation.scrollLeft += activeBounds.left - navBounds.left;
        }
    }

    updateHeaderLayout();
    if ('ResizeObserver' in window) new ResizeObserver(updateHeaderLayout).observe(header);

    if (!activeSection.dataset.section) {
        function redirectLegacySection() {
            if (!/^#section-\d+$/.test(location.hash)) return;
            const section = navigation.querySelector(`[data-section="${location.hash.slice(1)}"]`);
            if (section) {
                const url = new URL(section.href);
                url.search = location.search;
                location.replace(url.href);
            }
        }

        redirectLegacySection();
        window.addEventListener('hashchange', redirectLegacySection);
    }

    function updateBackToTop() {
        backToTop.classList.toggle('show', window.scrollY > 300);
    }

    updateBackToTop();
    window.addEventListener('scroll', updateBackToTop, { passive: true });
    backToTop.addEventListener('click', () => {
        const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' });
    });
})();
