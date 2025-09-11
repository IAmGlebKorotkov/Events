async function approveUser(userId) {
    const stored = JSON.parse(localStorage.getItem('auth') || 'null');
    const token = stored?.token || stored?.Token;
    const response = await fetch(`${API_BASE}/api/Users/${userId}/approve`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
    });
    if (!response.ok) {
        const text = await response.text();
        let msg = 'Не удалось подтвердить пользователя';
        try { const d = text ? JSON.parse(text) : {}; msg = d?.message || msg; } catch {}
        throw new Error(msg);
    }
}

async function rejectUser(userId) {
    const stored = JSON.parse(localStorage.getItem('auth') || 'null');
    const token = stored?.token || stored?.Token;
    const response = await fetch(`${API_BASE}/api/Users/${userId}/reject`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
    });
    if (!response.ok) {
        const text = await response.text();
        let msg = 'Не удалось отклонить пользователя';
        try { const d = text ? JSON.parse(text) : {}; msg = d?.message || msg; } catch {}
        throw new Error(msg);
    }
}
async function fetchUsers(pendingOnly = false) {
    const stored = JSON.parse(localStorage.getItem('auth') || 'null');
    const token = stored?.token || stored?.Token;
    const url = pendingOnly ? `${API_BASE}/api/Users/pending` : `${API_BASE}/api/Users`;
    const response = await fetch(url, {
        method: 'GET',
        headers: { 'Authorization': `Bearer ${token}` }
    });
    const text = await response.text();
    let data;
    try { data = text ? JSON.parse(text) : []; } catch { data = []; }
    if (!response.ok) {
        const msg = (data && data.message) ? data.message : 'Не удалось загрузить пользователей';
        throw new Error(msg);
    }
    return Array.isArray(data) ? data : [];
}

async function renderUsers() {
    const content = document.getElementById('content');
    content.innerHTML = '';

    const heading = document.createElement('div');
    heading.className = 'welcome';
    heading.textContent = 'Пользователи';
    content.appendChild(heading);

    const toolbar = document.createElement('div');
    toolbar.className = 'users-toolbar';
    toolbar.innerHTML = `
        <div class="tabs" id="usersTabs">
            <button class="tab active" data-tab="all">Все пользователи</button>
            <button class="tab" data-tab="pending">Ожидающие подтверждения</button>
        </div>
        <div class="field" style="margin:0;">
            <label>Роль</label>
            <select id="filterRole" class="field-input">
                <option value="">Все</option>
                <option value="Student">Студент</option>
                <option value="Manager">Менеджер</option>
            </select>
        </div>
        <div class="field" style="margin:0;">
            <label>Поиск</label>
            <input id="searchUsers" type="text" placeholder="Имя, email, компания...">
        </div>
    `;
    content.appendChild(toolbar);

    const listEl = document.createElement('div');
    listEl.className = 'users-list';
    content.appendChild(listEl);

    let state = loadState('usersState', { tab: 'all', role: '', search: '' });

    async function loadAndRender() {
        try {
            const users = await fetchUsers(state.tab === 'pending');
            const filtered = users.filter(u => {
                if (state.role === 'Student' && u.role !== 'Student') return false;
                if (state.role === 'Manager' && u.role !== 'Manager') return false;
                if (state.search) {
                    const q = state.search.toLowerCase();
                    const hay = `${u.name||''} ${u.email||''} ${u.role||''} ${u.companyName||''}`.toLowerCase();
                    if (!hay.includes(q)) return false;
                }
                return true;
            });
            listEl.innerHTML = '';
            if (!filtered.length) {
                const empty = document.createElement('div');
                empty.className = 'company-meta';
                empty.textContent = 'Ничего не найдено.';
                listEl.appendChild(empty);
                return;
            }
            for (const u of filtered) {
                const card = document.createElement('div');
                card.className = 'user-card';
                const approved = u.isApproved;
                const showActions = state.tab === 'pending';
                card.innerHTML = `
                    <div style="display:flex; gap:12px; align-items:center; justify-content:space-between;">
                        ${showActions ? `
                        <div class="actions-row" style="min-width:200px;">
                            <button class="btn-success" data-approve-id="${u.id}">Принять</button>
                            <button class="btn danger" data-reject-id="${u.id}">Отклонить</button>
                        </div>` : '<div></div>'}
                        <div style="flex:1;">
                            <div class="company-title">${u.name || ''}</div>
                            <div class="company-meta">${u.email || ''}</div>
                            <div class="company-meta">Роль: ${u.role}</div>
                            ${u.role === 'Manager' ? `<div class="company-meta">Компания: ${u.companyName || '—'}</div>` : ''}
                        </div>
                        <div>
                            <span class="pill ${approved ? 'green' : 'gray'}">${approved ? 'Подтвержден' : 'Не подтвержден'}</span>
                        </div>
                    </div>
                `;
                listEl.appendChild(card);
            }
            // actions
            listEl.onclick = async (e) => {
                const approveBtn = e.target.closest('button[data-approve-id]');
                const rejectBtn = e.target.closest('button[data-reject-id]');
                try {
                    if (approveBtn) {
                        const id = approveBtn.getAttribute('data-approve-id');
                        await approveUser(id);
                        await loadAndRender();
                        return;
                    }
                    if (rejectBtn) {
                        const id = rejectBtn.getAttribute('data-reject-id');
                        await rejectUser(id);
                        await loadAndRender();
                        return;
                    }
                } catch (err) {
                    setMessage(err.message || 'Ошибка выполнения действия', 'error');
                }
            };
        } catch (err) {
            setMessage(err.message || 'Не удалось загрузить пользователей', 'error');
        }
    }

    // Events
    const tabs = toolbar.querySelector('#usersTabs');
    tabs.querySelectorAll('.tab').forEach(t => t.classList.toggle('active', t.dataset.tab === state.tab));
    const roleSel = toolbar.querySelector('#filterRole');
    roleSel.value = state.role;
    const searchInp = toolbar.querySelector('#searchUsers');
    searchInp.value = state.search;

    tabs.addEventListener('click', (e) => {
        if (e.target.classList.contains('tab')) {
            tabs.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            e.target.classList.add('active');
            state.tab = e.target.dataset.tab;
            saveState('usersState', state);
            loadAndRender();
        }
    });
    roleSel.addEventListener('change', () => { state.role = roleSel.value; saveState('usersState', state); loadAndRender(); });
    searchInp.addEventListener('input', () => { state.search = searchInp.value.trim(); saveState('usersState', state); loadAndRender(); });

    await loadAndRender();
}
const API_BASE = 'http://localhost:5064';
let currentUser = null;

function loadState(key, fallback) {
    try {
        const raw = localStorage.getItem(key);
        if (!raw) return fallback;
        const parsed = JSON.parse(raw);
        return { ...fallback, ...parsed };
    } catch {
        return fallback;
    }
}

function saveState(key, state) {
    try { localStorage.setItem(key, JSON.stringify(state)); } catch {}
}

function setMessage(text, type = '') {
    const box = document.getElementById('messages');
    box.className = `messages ${type}`.trim();
    box.textContent = text || '';
}

function switchTab(tabName) {
    document.querySelectorAll('.tab').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.form').forEach(f => f.classList.remove('active'));
    document.querySelector(`.tab[data-tab="${tabName}"]`).classList.add('active');
    document.getElementById(`${tabName}Form`).classList.add('active');
    setMessage('');
}

function attachPasswordToggles() {
    document.querySelectorAll('.toggle').forEach(btn => {
        btn.addEventListener('click', () => {
            const targetId = btn.dataset.target;
            const input = document.getElementById(targetId);
            if (!input) return;
            const isHidden = input.type === 'password';
            input.type = isHidden ? 'text' : 'password';
            btn.textContent = isHidden ? 'Скрыть' : 'Показать';
            btn.setAttribute('aria-label', isHidden ? 'Скрыть пароль' : 'Показать пароль');
        });
    });
}

async function registerUser(payload) {
    const response = await fetch(`${API_BASE}/api/Auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    });
    const text = await response.text();
    let data;
    try { data = text ? JSON.parse(text) : {}; } catch { data = { message: text }; }
    if (!response.ok) {
        const msg = data?.message || data?.errors?.[0] || 'Ошибка регистрации';
        throw new Error(msg);
    }
    return data;
}

async function loginUser(payload) {
    const response = await fetch(`${API_BASE}/api/Auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    });
    const text = await response.text();
    let data;
    try { data = text ? JSON.parse(text) : {}; } catch { data = { message: text }; }
    if (!response.ok) {
        const msg = data?.message || 'Неверный email или пароль';
        throw new Error(msg);
    }
    return data;
}

function saveAuth(loginResponse) {
    try {
        localStorage.setItem('auth', JSON.stringify(loginResponse));
    } catch {}
}

async function fetchProfile(token) {
    const response = await fetch(`${API_BASE}/api/Auth/profile`, {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${token}`
        }
    });
    const text = await response.text();
    let data;
    try { data = text ? JSON.parse(text) : {}; } catch { data = { message: text }; }
    if (!response.ok) {
        const msg = data?.message || 'Не удалось получить профиль';
        throw new Error(msg);
    }
    return data;
}

function renderAppForUser(user) {
    // Build role/approval-based nav
    currentUser = user;
    const nav = document.getElementById('roleNav');
    nav.innerHTML = '';
    const links = [];
    const role = user.role;
    const isApproved = Boolean(user.isApproved);

    if (!isApproved) {
        links.push(['Профиль', '#profile']);
    } else if (role === 'Deanery') {
        links.push(['Компании', '#companies']);
        links.push(['Пользователи', '#users']);
        links.push(['Профиль', '#profile']);
    } else if (role === 'Manager') {
        links.push(['Профиль', '#profile']);
    } else {
        links.push(['Доступные Мероприятия', '#events-available']);
        links.push(['Мои Мероприятия', '#events-mine']);
        links.push(['Профиль', '#profile']);
    }
    for (const [label, href] of links) {
        const a = document.createElement('a');
        a.href = href; a.textContent = label;
        nav.appendChild(a);
    }

    // Status banner
    const banner = document.getElementById('statusBanner');
    banner.className = 'status hidden';
    if (!isApproved) {
        banner.textContent = 'Ваш аккаунт пока не подтвержден. Доступ ограничен.';
        banner.classList.remove('hidden');
        banner.classList.add('warning');
    } else if (role === 'Manager') {
        banner.textContent = 'Работа менеджеров проходит в Telegram-боте: @Ivents_TSU_bot';
        banner.classList.remove('hidden');
    }

    // Default content: greeting
    renderWelcome(user);

    // Switch views
    document.getElementById('authView').classList.add('hidden');
    document.getElementById('appView').classList.remove('hidden');

    // Bind nav clicks (persistent)
    nav.onclick = (e) => {
        const t = e.target;
        if (t && t.tagName && t.tagName.toLowerCase() === 'a') {
            e.preventDefault();
            const href = t.getAttribute('href');
            if (href === '#profile') return renderProfileView(currentUser);
            if (href === '#companies') return renderCompanies();
            if (href === '#users') return renderUsers();
            if (href === '#events-available') return renderAvailableEvents();
            if (href === '#events-mine') return renderMyEvents();
        }
    };
}

function renderWelcome(user) {
    const content = document.getElementById('content');
    const name = user?.name || 'пользователь';
    content.innerHTML = '';
    const welcome = document.createElement('div');
    welcome.className = 'welcome';
    welcome.textContent = `Привет, ${name}!`;
    content.appendChild(welcome);
}

function renderPlaceholder(title) {
    const content = document.getElementById('content');
    content.innerHTML = '';
    const h = document.createElement('div');
    h.className = 'welcome';
    h.textContent = title;
    content.appendChild(h);
}

//Компании

async function fetchCompanies() {
    const stored = JSON.parse(localStorage.getItem('auth') || 'null');
    const token = stored?.token || stored?.Token;
    const response = await fetch(`${API_BASE}/api/Companies`, {
        method: 'GET',
        headers: { 'Authorization': `Bearer ${token}` }
    });
    const text = await response.text();
    let data;
    try { data = text ? JSON.parse(text) : []; } catch { data = []; }
    if (!response.ok) {
        const msg = (data && data.message) ? data.message : 'Не удалось загрузить компании';
        throw new Error(msg);
    }
    return Array.isArray(data) ? data : [];
}

async function fetchCompanyDetails(companyId) {
    const stored = JSON.parse(localStorage.getItem('auth') || 'null');
    const token = stored?.token || stored?.Token;
    const response = await fetch(`${API_BASE}/api/Companies/${companyId}`, {
        method: 'GET',
        headers: { 'Authorization': `Bearer ${token}` }
    });
    const text = await response.text();
    let data;
    try { data = text ? JSON.parse(text) : null; } catch { data = null; }
    if (!response.ok || !data) {
        const msg = (data && data.message) ? data.message : 'Не удалось загрузить компанию';
        throw new Error(msg);
    }
    return data;
}

async function deleteManager(managerId) {
    const stored = JSON.parse(localStorage.getItem('auth') || 'null');
    const token = stored?.token || stored?.Token;
    const response = await fetch(`${API_BASE}/api/Companies/managers/${managerId}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
    });
    if (!response.ok) {
        const text = await response.text();
        let msg = 'Не удалось удалить менеджера';
        try { const d = text ? JSON.parse(text) : {}; msg = d?.message || msg; } catch {}
        throw new Error(msg);
    }
}



async function createCompany(name) {
    const stored = JSON.parse(localStorage.getItem('auth') || 'null');
    const token = stored?.token || stored?.Token;
    const response = await fetch(`${API_BASE}/api/Companies`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ name })
    });
    if (!response.ok) {
        const text = await response.text();
        let msg = 'Не удалось создать компанию';
        try { const d = text ? JSON.parse(text) : {}; msg = d?.message || msg; } catch {}
        throw new Error(msg);
    }
}

function showCreateCompanyForm(contentEl, listWrapper) {
    const formRow = document.createElement('div');
    formRow.style.display = 'flex';
    formRow.style.gap = '8px';
    formRow.style.margin = '12px 0';
    formRow.innerHTML = `
        <div class="field" style="flex:1; margin:0;">
            <label>Название компании</label>
            <input id="newCompanyName" type="text" placeholder="Например, ЦФТ">
        </div>
        <button id="createCompanyConfirm" class="btn-success">Создать</button>
        <button id="createCompanyCancel" class="btn">Отмена</button>
    `;
    contentEl.insertBefore(formRow, listWrapper);

    const nameInput = formRow.querySelector('#newCompanyName');
    const confirmBtn = formRow.querySelector('#createCompanyConfirm');
    const cancelBtn = formRow.querySelector('#createCompanyCancel');

    const cleanup = () => formRow.remove();

    confirmBtn.onclick = async () => {
        const name = String(nameInput.value || '').trim();
        if (!name) { setMessage('Введите название компании', 'error'); return; }
        confirmBtn.disabled = true;
        try {
            await createCompany(name);
            cleanup();
            await renderCompanies();
            setMessage('Компания создана', 'success');
        } catch (err) {
            confirmBtn.disabled = false;
            setMessage(err.message || 'Ошибка создания компании', 'error');
        }
    };
    cancelBtn.onclick = cleanup;
}

async function renderCompanies() {
    const content = document.getElementById('content');
    content.innerHTML = '';
    const headerRow = document.createElement('div');
    headerRow.style.display = 'flex';
    headerRow.style.justifyContent = 'space-between';
    headerRow.style.alignItems = 'center';
    const heading = document.createElement('div');
    heading.className = 'welcome';
    heading.textContent = 'Админ панель';
    const tabs = document.createElement('div');
    tabs.className = 'tabs';
    tabs.innerHTML = `
        <button class="tab active" data-tab="companies">Компании</button>
        <button class="tab" data-tab="events">Мероприятия</button>
    `;
    headerRow.appendChild(heading);
    headerRow.appendChild(tabs);
    content.appendChild(headerRow);

    const actionsRow = document.createElement('div');
    const createBtn = document.createElement('button');
    createBtn.className = 'btn-success';
    createBtn.textContent = 'Создать компанию';
    actionsRow.appendChild(createBtn);
    content.appendChild(actionsRow);

    const wrapper = document.createElement('div');
    wrapper.className = 'companies-list';
    content.appendChild(wrapper);

    createBtn.onclick = () => showCreateCompanyForm(content, wrapper);

    try {
        const companies = await fetchCompanies();
        if (!companies.length) {
            const empty = document.createElement('div');
            empty.className = 'company-meta';
            empty.textContent = 'Компаний не найдено.';
            wrapper.appendChild(empty);
            return;
        }
        for (const c of companies) {
            const card = document.createElement('div');
            card.className = 'company-card';
            card.innerHTML = `
                <div class="company-title">${c.name}</div>
                <div class="company-meta">Менеджеров: ${c.managersCount ?? 0}</div>
                <div class="company-meta">Событий: ${c.eventsCount ?? 0}</div>
                <div class="company-actions">
                    <button class="btn" data-company-id="${c.id}">Подробнее</button>
                </div>
            `;
            wrapper.appendChild(card);
        }

        wrapper.addEventListener('click', (e) => {
            const btn = e.target.closest('button[data-company-id]');
            if (!btn) return;
            const id = btn.getAttribute('data-company-id');
            renderCompanyDetails(id);
        });
    } catch (err) {
        setMessage(err.message || 'Не удалось загрузить компании', 'error');
    }
    tabs.addEventListener('click', (e) => {
        if (e.target.classList.contains('tab')) {
            tabs.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            e.target.classList.add('active');
            const which = e.target.dataset.tab;
            if (which === 'events') {
                renderAdminEvents();
            } else {
                renderCompanies();
            }
        }
    });
}

// Админ панель
async function fetchAdminEvents(pageNumber = 1, pageSize = 10, search = '', sort = '') {
    const stored = JSON.parse(localStorage.getItem('auth') || 'null');
    const token = stored?.token || stored?.Token;
    const params = new URLSearchParams({ pageNumber: String(pageNumber), pageSize: String(pageSize) });
    if (search) params.set('search', search);
    if (sort) params.set('sort', sort);
    const response = await fetch(`${API_BASE}/api/Users/events/all-with-participants?${params.toString()}`, {
        method: 'GET',
        headers: { 'Authorization': `Bearer ${token}` }
    });
    const text = await response.text();
    let data;
    try { data = text ? JSON.parse(text) : null; } catch { data = null; }
    if (!response.ok || !data) {
        const msg = (data && data.message) ? data.message : 'Не удалось загрузить мероприятия';
        throw new Error(msg);
    }
    return data;
}

async function renderAdminEvents() {
    const content = document.getElementById('content');
    content.innerHTML = '';

    const headerRow = document.createElement('div');
    headerRow.style.display = 'flex';
    headerRow.style.justifyContent = 'space-between';
    headerRow.style.alignItems = 'center';
    const heading = document.createElement('div');
    heading.className = 'welcome';
    heading.textContent = 'Мероприятия';
    const tabs = document.createElement('div');
    tabs.className = 'tabs';
    tabs.innerHTML = `
        <button class="tab" data-tab="companies">Компании</button>
        <button class="tab active" data-tab="events">Мероприятия</button>
    `;
    headerRow.appendChild(heading);
    headerRow.appendChild(tabs);
    content.appendChild(headerRow);

    tabs.addEventListener('click', (e) => {
        if (e.target.classList.contains('tab')) {
            const which = e.target.dataset.tab;
            if (which === 'companies') return renderCompanies();
        }
    });

    const toolbar = document.createElement('div');
    toolbar.className = 'events-toolbar';
    toolbar.innerHTML = `
        <div class="field" style="margin:0;">
            <label>Поиск</label>
            <input id="adminEventsSearch" type="text" placeholder="Название, компания, менеджер...">
        </div>
        <div class="field" style="margin:0;">
            <label>Сортировка</label>
            <select id="adminEventsSort">
                <option value="">Без сортировки</option>
                <option value="deadline">По дедлайну</option>
                <option value="date">По дате проведения</option>
                <option value="name">По названию</option>
                <option value="company">По компании</option>
            </select>
        </div>
        <div class="field" style="margin:0; max-width:140px;">
            <label>Размер страницы</label>
            <input id="adminEventsPageSize" type="number" min="1" step="1" placeholder="10">
        </div>
        <div class="pagination">
            <button id="prevPage" class="btn">Назад</button>
            <span id="pageInfo" class="company-meta"></span>
            <button id="nextPage" class="btn">Вперед</button>
        </div>
    `;
    content.appendChild(toolbar);

    const listEl = document.createElement('div');
    listEl.className = 'events-list';
    content.appendChild(listEl);

    let state = loadState('adminEventsState', { pageNumber: 1, pageSize: 10, search: '', sort: '' });

    async function loadAndRender() {
        try {
            const data = await fetchAdminEvents(state.pageNumber, state.pageSize);
            let { events = [], pageNumber = 1, totalPages = 1 } = data || {};
            // client-side filter
            if (state.search) {
                const q = state.search.toLowerCase();
                events = events.filter(ev => {
                    const hay = `${ev.name||''} ${ev.companyName||''} ${ev.managerName||''} ${ev.location||''} ${ev.description||''}`.toLowerCase();
                    return hay.includes(q);
                });
            }
            // client-side sort
            if (state.sort === 'deadline') {
                events.sort((a,b)=> new Date(a.registrationDeadline) - new Date(b.registrationDeadline));
            } else if (state.sort === 'date') {
                events.sort((a,b)=> new Date(a.dateTime) - new Date(b.dateTime));
            } else if (state.sort === 'name') {
                events.sort((a,b)=> (a.name||'').localeCompare(b.name||''));
            } else if (state.sort === 'company') {
                events.sort((a,b)=> (a.companyName||'').localeCompare(b.companyName||''));
            }
            listEl.innerHTML = '';
            if (!events.length) {
                const empty = document.createElement('div');
                empty.className = 'event-meta';
                empty.textContent = 'Событий не найдено.';
                listEl.appendChild(empty);
            } else {
                for (const ev of events) {
                    const card = document.createElement('div');
                    card.className = 'event-card';
                    const participants = Array.isArray(ev.participants) ? ev.participants : [];
                    card.innerHTML = `
                        <div class="event-info">
                            <div class="event-title">${ev.name || ''}</div>
                            <div class="event-desc">${ev.description || ''}</div>
                            <div class="event-meta">Место: ${ev.location || ''}</div>
                            <div class="event-meta">Время: ${formatDate(ev.dateTime)}</div>
                            <div class="event-meta">Дедлайн: ${formatDate(ev.registrationDeadline)}</div>
                            <div class="event-meta">Компания: ${ev.companyName || ''}</div>
                            <div class="event-meta">Менеджер: ${ev.managerName || ''} (${ev.managerEmail || ''})</div>
                            <div class="event-meta">Зарегистрировано: ${ev.registrationsCount ?? 0}</div>
                            <div class="event-meta">Доступно мест: ${ev.availableSlots ?? 0}</div>
                        </div>
                        <div class="content" style="margin-top:8px;">
                            <div class="company-meta" style="font-weight:700;">Участники</div>
                            ${participants.length ? participants.map(p => `<div class=\"company-meta\">${p.studentName || ''} • ${p.studentEmail || ''} • ${formatDate(p.registrationDate)} • ${p.isApproved ? 'Подтвержден' : 'Не подтвержден'}</div>`).join('') : '<div class="company-meta">Нет участников</div>'}
                        </div>
                    `;
                    listEl.appendChild(card);
                }
            }
            const info = toolbar.querySelector('#pageInfo');
            info.textContent = `Стр. ${pageNumber} из ${totalPages}`;
            toolbar.querySelector('#prevPage').disabled = pageNumber <= 1;
            toolbar.querySelector('#nextPage').disabled = pageNumber >= totalPages;
        } catch (err) {
            setMessage(err.message || 'Не удалось загрузить события', 'error');
        }
    }

    // Bind controls
    const searchInp = toolbar.querySelector('#adminEventsSearch');
    const sortSel = toolbar.querySelector('#adminEventsSort');
    const sizeInp = toolbar.querySelector('#adminEventsPageSize');
    const prevBtn = toolbar.querySelector('#prevPage');
    const nextBtn = toolbar.querySelector('#nextPage');
    // initialize controls from state
    searchInp.value = state.search;
    sortSel.value = state.sort;
    sizeInp.value = String(state.pageSize);
    searchInp.addEventListener('input', () => { state.search = searchInp.value.trim(); state.pageNumber = 1; saveState('adminEventsState', state); loadAndRender(); });
    sortSel.addEventListener('change', () => { state.sort = sortSel.value; state.pageNumber = 1; saveState('adminEventsState', state); loadAndRender(); });
    sizeInp.addEventListener('input', () => { const v = Math.max(1, parseInt(sizeInp.value||'10',10)); state.pageSize = v; state.pageNumber = 1; saveState('adminEventsState', state); loadAndRender(); });
    prevBtn.addEventListener('click', () => { if (state.pageNumber > 1) { state.pageNumber--; saveState('adminEventsState', state); loadAndRender(); } });
    nextBtn.addEventListener('click', () => { state.pageNumber++; saveState('adminEventsState', state); loadAndRender(); });

    await loadAndRender();
}

async function renderCompanyDetails(companyId) {
    const content = document.getElementById('content');
    content.innerHTML = '';

    const backRow = document.createElement('div');
    backRow.style.display = 'flex';
    backRow.style.justifyContent = 'space-between';
    backRow.style.alignItems = 'center';
    const backBtn = document.createElement('button');
    backBtn.className = 'btn';
    backBtn.textContent = 'Назад';
    backBtn.onclick = () => renderCompanies();
    const heading = document.createElement('div');
    heading.className = 'welcome';
    heading.textContent = 'Компания';
    backRow.appendChild(heading);
    backRow.appendChild(backBtn);
    content.appendChild(backRow);

    try {
        const data = await fetchCompanyDetails(companyId);
        const companyBlock = document.createElement('div');
        companyBlock.className = 'content';
        const managers = Array.isArray(data.managers) ? data.managers : [];
        const events = Array.isArray(data.events) ? data.events : [];
        companyBlock.innerHTML = `
            <div class="company-title">${data.name || ''}</div>
            <div style="margin-top:8px; font-weight:700;">Менеджеры</div>
            <div id="managersList" style="display:grid; gap:8px;"></div>
            <div style="margin-top:12px; font-weight:700;">События</div>
            <div id="eventsList" class="events-list"></div>
        `;
        content.appendChild(companyBlock);

        const mList = companyBlock.querySelector('#managersList');
        if (managers.length === 0) {
            const mEmpty = document.createElement('div');
            mEmpty.className = 'company-meta';
            mEmpty.textContent = 'Менеджеров нет.';
            mList.appendChild(mEmpty);
        } else {
            for (const m of managers) {
                const row = document.createElement('div');
                row.style.display = 'flex';
                row.style.justifyContent = 'space-between';
                row.style.alignItems = 'center';
                row.style.border = '1px solid var(--border)';
                row.style.borderRadius = '10px';
                row.style.padding = '8px 10px';
                row.innerHTML = `
                    <div>
                        <div class="company-meta"><strong>${m.name || ''}</strong></div>
                        <div class="company-meta">${m.email || ''} • ${m.isApproved ? 'Подтвержден' : 'Не подтвержден'}</div>
                    </div>
                    <button class="btn danger" data-del-manager-id="${m.id}">Удалить</button>
                `;
                mList.appendChild(row);
            }
        }

        const eList = companyBlock.querySelector('#eventsList');
        if (events.length === 0) {
            const eEmpty = document.createElement('div');
            eEmpty.className = 'event-meta';
            eEmpty.textContent = 'Событий нет.';
            eList.appendChild(eEmpty);
        } else {
            for (const ev of events) {
                const card = document.createElement('div');
                card.className = 'event-card';
                card.innerHTML = `
                    <div class="event-info">
                        <div class="event-title">${ev.name || ''}</div>
                        <div class="event-desc">${ev.description || ''}</div>
                        <div class="event-meta">Место: ${ev.location || ''}</div>
                        <div class="event-meta">Время: ${formatDate(ev.dateTime)}</div>
                        <div class="event-meta">Компания: ${ev.companyName || ''}</div>
                        <div class="event-meta">Зарегистрировано: ${ev.registrationsCount ?? 0}</div>
                    </div>
                `;
                eList.appendChild(card);
            }
        }

        companyBlock.addEventListener('click', async (e) => {
            const btn = e.target.closest('button[data-del-manager-id]');
            if (!btn) return;
            const id = btn.getAttribute('data-del-manager-id');
            try {
                await deleteManager(id);
                // Refresh details view
                await renderCompanyDetails(companyId);
            } catch (err) {
                setMessage(err.message || 'Не удалось удалить менеджера', 'error');
            }
        });
    } catch (err) {
        setMessage(err.message || 'Не удалось загрузить компанию', 'error');
    }
}

async function fetchAllEvents() {
    const stored = JSON.parse(localStorage.getItem('auth') || 'null');
    const token = stored?.token || stored?.Token;
    const response = await fetch(`${API_BASE}/api/Students/events`, {
        method: 'GET',
        headers: { 'Authorization': `Bearer ${token}` }
    });
    const text = await response.text();
    let data;
    try { data = text ? JSON.parse(text) : []; } catch { data = []; }
    if (!response.ok) {
        const msg = (data && data.message) ? data.message : 'Не удалось загрузить мероприятия';
        throw new Error(msg);
    }
    return Array.isArray(data) ? data : [];
}

function formatDate(s) {
    try {
        const d = new Date(s);
        return d.toLocaleString('ru-RU', { dateStyle: 'medium', timeStyle: 'short' });
    } catch { return s; }
}

async function renderAllEvents() {
    const content = document.getElementById('content');
    content.innerHTML = '';
    const wrapper = document.createElement('div');
    wrapper.className = 'events-list';
    content.appendChild(wrapper);

    const heading = document.createElement('div');
    heading.className = 'welcome';
    heading.textContent = 'Все Мероприятия';
    content.prepend(heading);

    try {
        const events = await fetchAllEvents();
        if (!events.length) {
            const empty = document.createElement('div');
            empty.className = 'event-meta';
            empty.textContent = 'Мероприятия не найдены.';
            wrapper.appendChild(empty);
            return;
        }
        for (const ev of events) {
            const card = document.createElement('div');
            card.className = 'event-card';
            card.innerHTML = `
                <div class="event-info">
                    <div class="event-title">${ev.name || ''}</div>
                    <div class="event-desc">${ev.description || ''}</div>
                    <div class="event-meta">Место: ${ev.location || ''}</div>
                    <div class="event-meta">Время: ${formatDate(ev.dateTime)}</div>
                    <div class="event-meta">Компания: ${ev.companyName || ''}</div>
                    <div class="event-meta">Зарегистрировано: ${ev.registrationsCount ?? 0}</div>
                    <div class="event-actions">
                        <button class="btn-primary" data-ev-id="${ev.id}">Зарегистрироваться</button>
                    </div>
                </div>
            `;
            wrapper.appendChild(card);
        }

        wrapper.addEventListener('click', (e) => {
            const btn = e.target.closest('button[data-ev-id]');
            if (!btn) return;
            const id = btn.getAttribute('data-ev-id');
            registerForEvent(id, btn);
        });
    } catch (err) {
        setMessage(err.message || 'Не удалось загрузить мероприятия', 'error');
    }
}

async function fetchAvailableEvents() {
    const stored = JSON.parse(localStorage.getItem('auth') || 'null');
    const token = stored?.token || stored?.Token;
    const response = await fetch(`${API_BASE}/api/Students/events/available`, {
        method: 'GET',
        headers: { 'Authorization': `Bearer ${token}` }
    });
    const text = await response.text();
    let data;
    try { data = text ? JSON.parse(text) : []; } catch { data = []; }
    if (!response.ok) {
        const msg = (data && data.message) ? data.message : 'Не удалось загрузить доступные мероприятия';
        throw new Error(msg);
    }
    return Array.isArray(data) ? data : [];
}

async function renderAvailableEvents() {
    const content = document.getElementById('content');
    content.innerHTML = '';
    const wrapper = document.createElement('div');
    wrapper.className = 'events-list';
    content.appendChild(wrapper);

    const heading = document.createElement('div');
    heading.className = 'welcome';
    heading.textContent = 'Доступные Мероприятия';
    content.prepend(heading);

    try {
        const events = await fetchAvailableEvents();
        if (!events.length) {
            const empty = document.createElement('div');
            empty.className = 'event-meta';
            empty.textContent = 'Сейчас нет доступных мероприятий.';
            wrapper.appendChild(empty);
            return;
        }
        for (const ev of events) {
            const card = document.createElement('div');
            card.className = 'event-card';
            card.innerHTML = `
                <div class="event-info">
                    <div class="event-title">${ev.name || ''}</div>
                    <div class="event-desc">${ev.description || ''}</div>
                    <div class="event-meta">Место: ${ev.location || ''}</div>
                    <div class="event-meta">Время: ${formatDate(ev.dateTime)}</div>
                    <div class="event-meta">Компания: ${ev.companyName || ''}</div>
                    <div class="event-meta">Зарегистрировано: ${ev.registrationsCount ?? 0}</div>
                    <div class="event-actions">
                        <button class="btn-primary" data-ev-id="${ev.id}">Зарегистрироваться</button>
                    </div>
                </div>
            `;
            wrapper.appendChild(card);
        }

        wrapper.addEventListener('click', (e) => {
            const btn = e.target.closest('button[data-ev-id]');
            if (!btn) return;
            const id = btn.getAttribute('data-ev-id');
            registerForEvent(id, btn);
        });
    } catch (err) {
        setMessage(err.message || 'Не удалось загрузить доступные мероприятия', 'error');
    }
}

async function fetchRegisteredEvents() {
    const stored = JSON.parse(localStorage.getItem('auth') || 'null');
    const token = stored?.token || stored?.Token;
    const response = await fetch(`${API_BASE}/api/Students/events/registered`, {
        method: 'GET',
        headers: { 'Authorization': `Bearer ${token}` }
    });
    const text = await response.text();
    let data;
    try { data = text ? JSON.parse(text) : []; } catch { data = []; }
    if (!response.ok) {
        const msg = (data && data.message) ? data.message : 'Не удалось загрузить мои мероприятия';
        throw new Error(msg);
    }
    return Array.isArray(data) ? data : [];
}

async function renderMyEvents() {
    const content = document.getElementById('content');
    content.innerHTML = '';
    const wrapper = document.createElement('div');
    wrapper.className = 'events-list';
    content.appendChild(wrapper);

    const heading = document.createElement('div');
    heading.className = 'welcome';
    heading.textContent = 'Мои Мероприятия';
    content.prepend(heading);

    try {
        const events = await fetchRegisteredEvents();
        if (!events.length) {
            const empty = document.createElement('div');
            empty.className = 'event-meta';
            empty.textContent = 'У вас пока нет зарегистрированных мероприятий.';
            wrapper.appendChild(empty);
            return;
        }
        for (const ev of events) {
            const card = document.createElement('div');
            card.className = 'event-card';
            card.innerHTML = `
                <div class="event-info">
                    <div class="event-title">${ev.name || ''}</div>
                    <div class="event-desc">${ev.description || ''}</div>
                    <div class="event-meta">Место: ${ev.location || ''}</div>
                    <div class="event-meta">Время: ${formatDate(ev.dateTime)}</div>
                    <div class="event-meta">Компания: ${ev.companyName || ''}</div>
                    <div class="event-meta">Зарегистрировано: ${ev.registrationsCount ?? 0}</div>
                    <div class="event-actions">
                        <button class="btn danger" data-unreg-ev-id="${ev.id}">Отказаться</button>
                    </div>
                </div>
            `;
            wrapper.appendChild(card);
        }

        wrapper.addEventListener('click', (e) => {
            const btn = e.target.closest('button[data-unreg-ev-id]');
            if (!btn) return;
            const id = btn.getAttribute('data-unreg-ev-id');
            unregisterFromEvent(id, btn);
        });
    } catch (err) {
        setMessage(err.message || 'Не удалось загрузить мои мероприятия', 'error');
    }
}

async function registerForEvent(eventId, buttonEl) {
    buttonEl.disabled = true;
    buttonEl.textContent = 'Отправка...';
    try {
        const stored = JSON.parse(localStorage.getItem('auth') || 'null');
        const token = stored?.token || stored?.Token;
        // NOTE: replace with actual registration endpoint if different
        const response = await fetch(`${API_BASE}/api/Students/events/${eventId}/register`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (!response.ok) {
            const text = await response.text();
            let msg = 'Не удалось зарегистрироваться';
            try { const d = text ? JSON.parse(text) : {}; msg = d?.message || msg; } catch {}
            throw new Error(msg);
        }
        buttonEl.textContent = 'Зарегистрировано';
    } catch (err) {
        setMessage(err.message || 'Ошибка регистрации на мероприятие', 'error');
        buttonEl.textContent = 'Зарегистрироваться';
        buttonEl.disabled = false;
    }
}

async function unregisterFromEvent(eventId, buttonEl) {
    buttonEl.disabled = true;
    buttonEl.textContent = 'Отправка...';
    try {
        const stored = JSON.parse(localStorage.getItem('auth') || 'null');
        const token = stored?.token || stored?.Token;
        const response = await fetch(`${API_BASE}/api/Students/events/${eventId}/register`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (!response.ok) {
            const text = await response.text();
            let msg = 'Не удалось отказаться от участия';
            try { const d = text ? JSON.parse(text) : {}; msg = d?.message || msg; } catch {}
            throw new Error(msg);
        }
        // refresh the list after success
        await renderMyEvents();
    } catch (err) {
        setMessage(err.message || 'Ошибка при отказе', 'error');
        buttonEl.textContent = 'Отказаться';
        buttonEl.disabled = false;
    }
}

function renderProfileView(user) {
    const content = document.getElementById('content');
    content.innerHTML = '';
    const container = document.createElement('div');
    container.style.display = 'grid';
    container.style.gap = '10px';
    const status = user.isApproved ? 'Подтвержден' : 'Не подтвержден';
    container.innerHTML = `
        <div class="welcome">Профиль</div>
        <div><strong>Имя:</strong> <span id="vName">${user.name || ''}</span></div>
        <div><strong>Email:</strong> <span id="vEmail">${user.email || ''}</span></div>
        <div><strong>Роль:</strong> <span id="vRole">${user.role || ''}</span></div>
        <div><strong>Статус:</strong> <span id="vStatus">${status}</span></div>
        ${user.role === 'Manager' ? '<div>Работа менеджеров проходит в Telegram-боте: <a href="https://t.me/Ivents_TSU_bot" target="_blank" rel="noopener">@Ivents_TSU_bot</a></div>' : ''}
        <div style="display:flex; gap:10px; margin-top:8px;">
            <button id="editProfileBtn" class="btn">Изменить профиль</button>
            <button id="logoutBtn" type="button" class="btn danger">Выйти</button>
        </div>
    `;
    content.appendChild(container);

    document.getElementById('editProfileBtn').addEventListener('click', () => renderProfileEdit(user));
    document.getElementById('logoutBtn').addEventListener('click', () => openConfirmModal('Вы уверены, что хотите выйти?', () => doLogout()));
}

function renderProfileEdit(user) {
    const content = document.getElementById('content');
    content.innerHTML = '';
    const container = document.createElement('div');
    container.style.display = 'grid';
    container.style.gap = '10px';
    container.innerHTML = `
        <div class="welcome">Редактирование профиля</div>
        <form id="profileEdit" class="form-grid">
            <div class="field">
                <label>Имя</label>
                <input name="name" type="text" value="${user.name || ''}" placeholder="Иван Иванов">
            </div>
            <div class="field">
                <label>Email</label>
                <input name="email" type="email" value="${user.email || ''}" placeholder="name@example.com">
            </div>
            <div class="field password-field">
                <label>Пароль</label>
                <div class="password-input">
                    <input id="editPassword" name="password" type="password" placeholder="Новый пароль (необязательно)">
                    <button type="button" class="toggle" data-target="editPassword" aria-label="Показать пароль">Показать</button>
                </div>
            </div>
            <div class="field">
                <label>Telegram ID</label>
                <input name="telegramId" type="text" value="${user.telegramId || ''}" placeholder="123456789">
            </div>
            <div class="actions-row">
                <button type="submit" class="btn">Сохранить</button>
                <button id="cancelEditBtn" type="button" class="btn">Отмена</button>
            </div>
        </form>
    `;
    content.appendChild(container);

    const editForm = container.querySelector('#profileEdit');
    editForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const form = new FormData(editForm);
        const payload = {
            name: String(form.get('name') || user.name || ''),
            email: String(form.get('email') || user.email || ''),
            password: String(form.get('password') || ''),
            role: user.role,
            telegramId: String(form.get('telegramId') || user.telegramId || '')
        };
        try {
            const stored = JSON.parse(localStorage.getItem('auth') || 'null');
            const token = stored?.token || stored?.Token;
            await updateProfile(payload, token);
            const updated = await fetchProfile(token);
            renderProfileView(updated);
            setMessage('Профиль обновлен', 'success');
        } catch (err) {
            setMessage(err.message || 'Ошибка обновления профиля', 'error');
        }
    });

    // reuse existing password toggles logic
    attachPasswordToggles();

    document.getElementById('cancelEditBtn').addEventListener('click', () => renderProfileView(user));
}

async function updateProfile(payload, token) {
    const response = await fetch(`${API_BASE}/api/Auth/profile`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(payload)
    });
    const text = await response.text();
    if (!response.ok) {
        let msg = 'Ошибка сохранения профиля';
        try { const d = text ? JSON.parse(text) : {}; msg = d?.message || msg; } catch {}
        throw new Error(msg);
    }
}

function openConfirmModal(message, onConfirm) {
    const modal = document.getElementById('modal');
    const body = document.getElementById('modalBody');
    const confirm = document.getElementById('modalConfirm');
    const cancel = document.getElementById('modalCancel');
    body.textContent = message;
    modal.classList.remove('hidden');
    const cleanup = () => {
        modal.classList.add('hidden');
        confirm.removeEventListener('click', onConfirmHandler);
        cancel.removeEventListener('click', onCancelHandler);
    };
    const onConfirmHandler = () => { cleanup(); onConfirm?.(); };
    const onCancelHandler = () => cleanup();
    confirm.addEventListener('click', onConfirmHandler);
    cancel.addEventListener('click', onCancelHandler);
}

async function doLogout() {
    try {
        const stored = JSON.parse(localStorage.getItem('auth') || 'null');
        const token = stored?.token || stored?.Token;
        await fetch(`${API_BASE}/api/Auth/logout`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${token}` }
        });
    } catch {}
    try { localStorage.removeItem('auth'); } catch {}
    window.location.reload();
}

document.addEventListener('DOMContentLoaded', () => {
    // Tabs
    document.querySelectorAll('.tab').forEach(btn => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    attachPasswordToggles();

    // Register submit
    const registerForm = document.getElementById('registerForm');
    registerForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        setMessage('Регистрируем...', '');
        const form = new FormData(registerForm);
        const payload = {
            name: String(form.get('name') || '').trim(),
            email: String(form.get('email') || '').trim(),
            password: String(form.get('password') || ''),
            role: 'Student',
            telegramId: '',
            companyName: ''
        };
        try {
            await registerUser(payload);
            setMessage('Регистрация успешна! Теперь войдите.', 'success');
            switchTab('login');
        } catch (err) {
            setMessage(err.message || 'Ошибка регистрации', 'error');
        }
    });

    // Login submit
    const loginForm = document.getElementById('loginForm');
    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        setMessage('Входим...', '');
        const form = new FormData(loginForm);
        const payload = {
            email: String(form.get('email') || '').trim(),
            password: String(form.get('password') || '')
        };
        try {
            const data = await loginUser(payload); // { token, ... }
            saveAuth(data);
            setMessage('Вход выполнен', 'success');
            const token = data?.token || data?.Token;
            if (token) {
                const profile = await fetchProfile(token);
                renderAppForUser(profile);
            } else {
                setMessage('Токен не получен. Проверьте API ответ.', 'error');
            }
        } catch (err) {
            setMessage(err.message || 'Ошибка входа', 'error');
        }
    });

    // Auto-login if token stored
    try {
        const stored = JSON.parse(localStorage.getItem('auth') || 'null');
        const token = stored?.token || stored?.Token;
        if (token) {
            fetchProfile(token)
                .then(profile => renderAppForUser(profile))
                .catch(() => localStorage.removeItem('auth'));
        }
    } catch {}
});


