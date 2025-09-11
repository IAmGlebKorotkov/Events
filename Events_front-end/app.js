const API_BASE = 'http://localhost:5064';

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
        links.push(['Все Мероприятия', '#events-all']);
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

    // Bind nav clicks
    nav.addEventListener('click', (e) => {
        if (e.target.tagName.toLowerCase() === 'a') {
            e.preventDefault();
            const href = e.target.getAttribute('href');
            if (href === '#profile') return renderProfileView(user);
            if (href === '#companies') return renderPlaceholder('Компании');
            if (href === '#users') return renderPlaceholder('Пользователи');
            if (href === '#events-all') return renderPlaceholder('Все Мероприятия');
            if (href === '#events-available') return renderPlaceholder('Доступные Мероприятия');
            if (href === '#events-mine') return renderPlaceholder('Мои Мероприятия');
        }
    }, { once: true });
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


