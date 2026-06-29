document.getElementById('loginForm').addEventListener('submit', async (e) => {
  e.preventDefault();

  const login     = document.getElementById('login').value.trim();
  const password  = document.getElementById('password').value;
  const errorMsg  = document.getElementById('errorMsg');
  const submitBtn = document.getElementById('submitBtn');

  errorMsg.classList.remove('visible');
  submitBtn.disabled    = true;
  submitBtn.textContent = 'Проверка...';

  try {
    const res = await fetch('/api/auth', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ login, password }),
    });

    if (!res.ok) throw new Error(`HTTP ${res.status}`);

    const { authenticated } = await res.json();

    if (authenticated) {
      sessionStorage.setItem('userLogin', login);
      window.location.href = '/dashboard.html';
    } else {
      errorMsg.textContent = 'Неверный логин или пароль';
      errorMsg.classList.add('visible');
    }
  } catch (err) {
    errorMsg.textContent = 'Ошибка подключения к серверу';
    errorMsg.classList.add('visible');
  } finally {
    submitBtn.disabled    = false;
    submitBtn.textContent = 'Войти';
  }
});
