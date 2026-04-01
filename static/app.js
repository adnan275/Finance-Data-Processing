function showToast(msg, isError = false) {
  const toast = document.getElementById('toast');
  if(!toast) return;
  toast.textContent = msg;
  toast.className = `toast show ${isError ? 'error' : ''}`;
  setTimeout(() => {
    toast.className = 'toast';
  }, 3000);
}

const API_BASE = '';

function getToken() {
  return localStorage.getItem('access_token');
}

async function apiCall(endpoint, options = {}) {
  const token = getToken();
  const headers = { 'Content-Type': 'application/json' };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: { ...headers, ...options.headers }
  });

  if (response.status === 401) {
    localStorage.removeItem('access_token');
    window.location.href = '/';
    throw new Error('Unauthorized');
  }

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || 'API request failed');
  }
  return data;
}

function formatCurrency(num) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(num);
}

const loginForm = document.getElementById('loginForm');
if (loginForm) {
  loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const btn = document.getElementById('loginBtn');

    try {
      btn.textContent = 'Signing in...';
      btn.disabled = true;

      const payload = { email, password };
      const response = await fetch('/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.detail);

      localStorage.setItem('access_token', data.access_token);
      window.location.href = '/dashboard';
    } catch (err) {
      showToast(err.message, true);
      btn.textContent = 'Sign In';
      btn.disabled = false;
    }
  });
}

async function initDashboard() {
  if (!getToken()) {
    window.location.href = '/';
    return;
  }

  document.getElementById('logoutBtn')?.addEventListener('click', () => {
    localStorage.removeItem('access_token');
    window.location.href = '/';
  });

  try {

    const user = await apiCall('/users/me');
    document.getElementById('userName').textContent = user.full_name;
    document.getElementById('userRole').textContent = user.role;

    const summary = await apiCall('/dashboard/summary');
    document.getElementById('sumIncome').textContent = formatCurrency(summary.total_income);
    document.getElementById('sumExpense').textContent = formatCurrency(summary.total_expenses);
    document.getElementById('sumNet').textContent = formatCurrency(summary.net_balance);
    document.getElementById('sumCount').textContent = summary.total_records;

    const records = await apiCall('/dashboard/recent?limit=10');
    const tbody = document.getElementById('recordsBody');

    if (records.length === 0) {
      tbody.innerHTML = '<tr><td colspan="5" style="text-align: center; color: var(--text-muted);">No records found.</td></tr>';
      return;
    }

    tbody.innerHTML = records.map(r => `
      <tr>
        <td>${r.date}</td>
        <td><span class="badge ${r.type}">${r.type}</span></td>
        <td>${r.category}</td>
        <td style="color: var(--text-muted);">${r.notes || ''}</td>
        <td style="text-align: right; font-weight: 500;">${formatCurrency(r.amount)}</td>
      </tr>
    `).join('');

  } catch (err) {
    if(err.message !== 'Unauthorized') {
      showToast('Failed to load dashboard data', true);
    }
  }
}
