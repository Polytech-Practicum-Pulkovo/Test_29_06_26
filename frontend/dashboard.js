const login = sessionStorage.getItem('userLogin');
if (!login) window.location.href = '/';

function logout() {
  sessionStorage.removeItem('userLogin');
  window.location.href = '/';
}

async function loadUserData() {
  try {
    const res = await fetch(`/api/user/${encodeURIComponent(login)}`);
    if (!res.ok) throw new Error();
    const u = await res.json();
    document.getElementById('content').innerHTML = `
      <table>
        <tr><td>ФИО:</td>        <td>${u.full_name}</td></tr>
        <tr><td>Логин:</td>      <td>${u.login}</td></tr>
        <tr><td>Email:</td>      <td>${u.email}</td></tr>
        <tr><td>Телефон:</td>    <td>${u.phone}</td></tr>
        <tr><td>Отдел:</td>      <td>${u.department}</td></tr>
        <tr><td>Должность:</td>  <td>${u.position}</td></tr>
        <tr><td>Создан:</td>     <td>${new Date(u.created_at).toLocaleDateString('ru-RU')}</td></tr>
      </table>`;
  } catch {
    document.getElementById('content').textContent = 'Ошибка загрузки данных';
  }
}

loadUserData();
