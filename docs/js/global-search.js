(() => {
    const search = document.querySelector('[data-catalog-search]');
    const form = search.querySelector('form');
    const input = form.querySelector('input');
    const panel = document.getElementById('catalogSearchPanel');
    const status = panel.querySelector('[role="status"]');
    const results = panel.querySelector('ul');
    const indexUrl = new URL(search.dataset.catalogSearch, document.baseURI);
    let index;
    let revision = 0;

    function words(value) {
        return value.normalize('NFKD').toLowerCase()
            .replace(/\p{M}/gu, '')
            .match(/[a-z0-9]+|\p{Script=Han}+|[\p{L}\p{N}]/gu) || [];
    }

    function loadIndex() {
        if (!index) {
            index = fetch(indexUrl)
                .then(response => {
                    if (!response.ok) throw new Error('Search index unavailable');
                    return response.json();
                })
                .then(entries => entries.map(entry => {
                    const title = words(entry.title).join('');
                    const subtitle = words(entry.subtitle).join('');
                    const details = [entry.section, entry.description, entry.language, entry.subtitles, ...entry.formats];
                    const searchable = [title, subtitle, ...details.map(detail => words(detail).join(''))];
                    return { ...entry, titleKey: title, subtitleKey: subtitle, searchable };
                }))
                .catch(error => {
                    index = undefined;
                    throw error;
                });
        }
        return index;
    }

    function closeResults() {
        if (panel.hidden) return;
        revision++;
        panel.hidden = true;
    }

    function renderResults(matches) {
        const rows = matches.map(entry => {
            const row = document.createElement('li');
            const link = document.createElement('a');
            const title = document.createElement('span');
            const details = document.createElement('span');
            link.href = new URL(entry.url, indexUrl);
            title.textContent = entry.title;
            details.textContent = [entry.section, entry.subtitle || entry.description].filter(Boolean).join(' · ');
            details.className = 'catalog-search-detail';
            link.append(title, details);
            row.append(link);
            return row;
        });
        results.replaceChildren(...rows);
        results.hidden = !rows.length;
        status.textContent = rows.length ? `找到 ${rows.length} 条影视条目` : '未找到相关影视条目';
    }

    async function updateResults(focusFirst = false) {
        const terms = words(input.value);
        if (!terms.length) {
            closeResults();
            return;
        }

        const request = ++revision;
        panel.hidden = false;
        if (results.hidden) status.textContent = '正在搜索…';
        try {
            const entries = await loadIndex();
            if (request !== revision) return;
            const query = terms.join('');
            const rank = entry => {
                if (entry.titleKey === query) return 0;
                if (entry.titleKey.includes(query)) return 1;
                if (entry.subtitleKey.includes(query)) return 2;
                return 3;
            };
            const matches = entries.filter(entry => terms.every(term => entry.searchable.some(value => value.includes(term))));
            matches.sort((a, b) => rank(a) - rank(b));
            renderResults(matches);
            panel.scrollTop = 0;
            if (focusFirst) results.querySelector('a')?.focus();
        } catch {
            if (request !== revision) return;
            results.replaceChildren();
            results.hidden = true;
            status.textContent = '搜索暂时不可用，请重试。';
        }
    }

    form.addEventListener('submit', event => {
        event.preventDefault();
        updateResults(true);
    });
    input.addEventListener('focus', () => updateResults());
    input.addEventListener('input', event => {
        if (!event.isComposing) updateResults();
    });
    input.addEventListener('compositionend', () => updateResults());

    search.addEventListener('keydown', event => {
        if (panel.hidden || event.isComposing) return;
        if (event.key === 'Escape') {
            event.preventDefault();
            input.focus();
            closeResults();
        } else if (event.key === 'ArrowDown' && event.target === input && !results.hidden) {
            event.preventDefault();
            results.querySelector('a')?.focus();
        }
    });

    document.addEventListener('pointerdown', event => {
        if (!search.contains(event.target)) closeResults();
    });
    search.addEventListener('focusout', event => {
        if (event.relatedTarget && !search.contains(event.relatedTarget)) closeResults();
    });
    results.addEventListener('click', event => {
        if (event.target.closest('a') && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) {
            closeResults();
        }
    });

    search.hidden = false;
})();
