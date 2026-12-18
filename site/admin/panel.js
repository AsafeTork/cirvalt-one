// CIRVALT MODULE
// ID: CV-CORP-IMPACT-87dfafc8-2119-461d-be1b-ca8365659182
// DOMAIN: IMPACT
// PURPOSE: site/admin/panel.js
// CIRVALT MODULE: CV-IMPACT-SECTION-9a30d56f-bd72-4832-801d-4f7595652a14 | Responsabilidade: site/admin/panel.js. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
(() => {
  const $ = (selector) => document.querySelector(selector);
  const $$ = (selector) => [...document.querySelectorAll(selector)];
  const wantsDisplay = new URLSearchParams(location.search).get('telao') === '1';
  const state = { adminToken: sessionStorage.getItem('cirvalt-admin-token') || '' };
  const apiUrl = (path) => new URL(path, location.origin).toString();
  let csrfToken = '';
  const gate = $('#admin-gate');
  const frame = $('#admin-frame');
  const loginFeedback = $('#login-feedback');
  function showLogin(message, tone = 'neutral') {
    gate.hidden = false; frame.hidden = true; $('#admin-logout').hidden = true;
    $('#admin-email').disabled = false; $('#admin-password').disabled = false; $('#admin-submit').disabled = false;
    loginFeedback.textContent = message;
    loginFeedback.classList.toggle('error', tone === 'error');
    loginFeedback.classList.toggle('unavailable', tone === 'unavailable');
  }
  function showUnavailable(message) {
    showLogin(message, 'unavailable');
    $('#admin-email').disabled = true; $('#admin-password').disabled = true; $('#admin-submit').disabled = true;
    $('#admin-setup-open').hidden = true;
  }
  function showPanel() {
    gate.hidden = true; frame.hidden = false; $('#admin-logout').hidden = false;
  }
  async function api(path, options = {}) {
    const method = (options.method || 'GET').toUpperCase();
    const headers = {'Content-Type':'application/json', ...(options.headers || {})};
    if (!['GET','HEAD','OPTIONS'].includes(method) && csrfToken) headers['X-CSRF-Token'] = csrfToken;
    if (state.adminToken) headers.Authorization = `Bearer ${state.adminToken}`;
    const response = await fetch(apiUrl(path), {cache:'no-store', credentials:'same-origin', ...options, headers});
    const data = response.status === 204 ? {} : await response.json().catch(() => ({}));
    if (response.status === 401 && path.startsWith('/v1/admin/') && path !== '/v1/admin/login') {
      state.adminToken = ''; sessionStorage.removeItem('cirvalt-admin-token');
      showLogin('Sessão expirada. Entre novamente.');
    }
    if (!response.ok) throw Object.assign(new Error(data.detail || data.error || `HTTP ${response.status}`), {status:response.status});
    return data;
  }
  async function bootstrapAdmin() {
    try {
      const csrf = await fetch(apiUrl('/v1/csrf'), {cache:'no-store'});
      if (!csrf.ok) throw new Error('Painel indisponível: o serviço administrativo não está conectado a esta publicação.');
      csrfToken = (await csrf.json()).csrf_token || '';
      let sessionStatus;
      try { await api('/v1/admin/session'); sessionStatus = 200; } catch (error) { sessionStatus = error.status || 503; }
      if (sessionStatus === 200) {
        if (wantsDisplay) { location.replace('/telao/'); return; }
        showPanel(); await refreshAll();
        return;
      }
      if (sessionStatus === 401) showLogin('Entre com sua conta administrativa.');
      else throw new Error('Não foi possível verificar o acesso administrativo.');
      if (sessionStatus === 401) {
        const status = await fetch(apiUrl('/v1/admin/bootstrap-status'), {cache:'no-store'});
        if (status.ok) $('#admin-setup-open').hidden = !(await status.json()).available;
      }
    } catch (error) { showUnavailable(error.message || 'Painel administrativo indisponível nesta publicação.'); }
  }
  $('#admin-setup-open').addEventListener('click', () => {
    $('#admin-login').hidden = true; $('#admin-setup-open').hidden = true;
    $('#admin-setup').hidden = false; $('#setup-name').focus();
  });
  $('#admin-setup-cancel').addEventListener('click', () => {
    $('#admin-setup').hidden = true; $('#admin-login').hidden = false;
    $('#admin-setup-open').hidden = false; $('#admin-email').focus();
  });
  $('#admin-setup').addEventListener('submit', async (event) => {
    event.preventDefault();
    const button = $('#setup-submit'); const feedback = $('#setup-feedback');
    if ($('#setup-password').value !== $('#setup-password-confirm').value) {
      feedback.textContent = 'As senhas não coincidem.'; feedback.classList.add('error'); return;
    }
    button.disabled = true; button.textContent = 'Configurando…'; feedback.textContent = 'Criando o acesso…'; feedback.classList.remove('error');
    try {
      const form = new FormData(event.currentTarget);
      await api('/v1/admin/bootstrap', {method:'POST', body:JSON.stringify({
        display_name:form.get('display_name'), email:form.get('email'),
        password:form.get('password'), privacy_acknowledged:$('#setup-privacy').checked,
      })});
      csrfToken = (await (await fetch(apiUrl('/v1/csrf'), {cache:'no-store'})).json()).csrf_token || csrfToken;
      $('#setup-password').value = ''; $('#setup-password-confirm').value = '';
      showPanel(); await refreshAll();
    } catch (error) {
      const messages = {
        admin_setup_localhost_only: 'A configuração inicial não está disponível nesta origem.',
        admin_setup_closed: 'A configuração inicial já foi concluída. Entre com a conta autorizada.',
        privacy_notice_required: 'Confirme o aviso de privacidade para continuar.',
        account_unavailable: 'Este e-mail já possui uma conta. Entre pelo login administrativo.',
      };
      feedback.textContent = messages[error.message] || `Não foi possível configurar: ${error.message}`; feedback.classList.add('error');
    } finally { button.disabled = false; button.textContent = 'Criar administrador'; }
  });
  $('#admin-login').addEventListener('submit', async (event) => {
    event.preventDefault();
    const button = $('#admin-submit'); button.disabled = true; button.textContent = 'Verificando…';
    loginFeedback.textContent = 'Validando acesso…'; loginFeedback.classList.remove('error');
    try {
      const form = new FormData(event.currentTarget);
      const login = await api('/v1/admin/login', {method:'POST', body:JSON.stringify({email:form.get('email'), password:form.get('password')})});
      state.adminToken = login.token || ''; sessionStorage.setItem('cirvalt-admin-token', state.adminToken);
      $('#admin-password').value = '';
      if (wantsDisplay && state.adminToken) { location.replace('/telao/'); return; }
      csrfToken = (await (await fetch(apiUrl('/v1/csrf'), {cache:'no-store'})).json()).csrf_token || csrfToken;
      showPanel(); await refreshAll();
    } catch (error) {
      const message = error.message === 'admin_credentials_invalid' ? 'E-mail, senha ou permissão administrativa inválidos.' : error.message;
      showLogin(message || 'Não foi possível entrar. Tente novamente.', 'error');
    } finally { button.disabled = false; button.textContent = 'Entrar no painel'; }
  });
  $('#admin-logout').addEventListener('click', async () => {
    try { await api('/v1/admin/logout', {method:'POST', body:'{}'}); } catch (_) {}
    state.adminToken = ''; sessionStorage.removeItem('cirvalt-admin-token');
    showLogin('Sessão encerrada.');
  });
  function selectTab(name, focus = false) {
    $$('.rail-tab').forEach((tab) => {
      const selected = tab.dataset.tab === name;
      tab.setAttribute('aria-selected', String(selected));
      tab.tabIndex = selected ? 0 : -1;
    });
    $$('.view').forEach((view) => { view.hidden = view.dataset.view !== name; });
    history.replaceState(null, '', name === 'station' ? '#estacao' : '#visao');
    if (focus) $(`#panel-${name}`).focus();
  }
  $$('.rail-tab').forEach((tab, index, tabs) => {
    tab.addEventListener('click', () => selectTab(tab.dataset.tab));
    tab.addEventListener('keydown', (event) => {
      if (!['ArrowDown','ArrowUp','Home','End'].includes(event.key)) return;
      event.preventDefault();
      const next = event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1 : (index + (event.key === 'ArrowDown' ? 1 : -1) + tabs.length) % tabs.length;
      tabs[next].focus(); tabs[next].click();
    });
  });

  function setSimpleStatus(ok, detail = '') {
    $('#health-value').textContent = ok ? 'Disponível' : 'Indisponível';
    $('#health-detail').textContent = detail || 'API e banco P01';
    $('#health-dot').className = `dot ${ok ? 'ok' : 'fail'}`;
    $('#api-state').innerHTML = `<span class="dot ${ok ? 'ok' : 'fail'}"></span>${ok ? 'Disponível' : 'Indisponível'}`;
    $('#db-state').textContent = ok ? 'Conectado' : 'Sem conexão';
    $('#db-state').className = `badge ${ok ? 'connected' : 'unavailable'}`;
  }
  async function refreshRanking() {
    try {
      const response = await api('/v1/ranking');
      $('#ranking-count').textContent = String(response.count ?? response.entries?.length ?? 0);
      const rows = $('#ranking-rows'); rows.replaceChildren();
      if (!response.entries?.length) {
        const tr = document.createElement('tr'); const td = document.createElement('td'); td.colSpan = 3;
        const empty = document.createElement('div'); empty.className = 'empty';
        const strong = document.createElement('strong'); strong.textContent = 'Sem participantes públicos';
        const copy = document.createElement('span'); copy.textContent = 'O ranking aparecerá após adesões válidas.';
        empty.append(strong, copy); td.append(empty); tr.append(td); rows.append(tr); return;
      }
      response.entries.forEach((entry, index) => {
        const tr = document.createElement('tr');
        [String(index + 1), entry.display_name, String(entry.points)].forEach((value) => { const td = document.createElement('td'); td.textContent = value; tr.append(td); });
        rows.append(tr);
      });
    } catch (_) { $('#ranking-count').textContent = '—'; }
  }
  async function refreshAll() {
    await Promise.all([api('/healthz').then(()=>setSimpleStatus(true)).catch(()=>setSimpleStatus(false,'API ou banco indisponível')), refreshRanking()]);
  }
  $$('[data-refresh]').forEach(button => button.addEventListener('click', refreshAll));
  if (location.hash === '#estacao') selectTab('station'); else selectTab('overview');
  bootstrapAdmin();
})();
