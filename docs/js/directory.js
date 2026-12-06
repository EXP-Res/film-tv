(() => {
    const modal = document.getElementById('directoryModal');
    const dialog = bootstrap.Modal.getOrCreateInstance(modal);
    const title = document.getElementById('directoryTitle');
    const status = document.getElementById('directoryStatus');
    const content = document.getElementById('directoryContent');
    let request;
    let trigger;

    function decodeDirectory(bytes) {
        try {
            return new TextDecoder('utf-8', { fatal: true }).decode(bytes);
        } catch {
            return new TextDecoder('gb18030', { fatal: true }).decode(bytes);
        }
    }

    document.addEventListener('click', async event => {
        const link = event.target.closest('a[data-directory-title]');
        if (!link || event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey ||
            event.altKey || event.shiftKey) return;

        event.preventDefault();
        request?.abort();
        const controller = new AbortController();
        request = controller;
        trigger = link;
        title.textContent = `${link.dataset.directoryTitle} · 目录`;
        status.textContent = '正在加载目录…';
        status.hidden = false;
        content.textContent = '';
        content.hidden = true;
        modal.querySelector('.modal-body').scrollTop = 0;
        dialog.show(link);

        try {
            const response = await fetch(link.href, { signal: controller.signal });
            if (!response.ok) throw new Error('Directory unavailable');
            const text = decodeDirectory(await response.arrayBuffer());
            if (controller.signal.aborted) return;
            if (!text.trim()) {
                status.textContent = '暂无目录内容。';
                return;
            }
            content.textContent = text;
            content.hidden = false;
            status.textContent = '目录已加载。';
            status.hidden = true;
        } catch {
            if (!controller.signal.aborted) status.textContent = '目录暂时无法加载，请重试。';
        }
    });

    modal.addEventListener('hide.bs.modal', () => request?.abort());
    modal.addEventListener('hidden.bs.modal', () => trigger?.focus({ preventScroll: true }));
})();
