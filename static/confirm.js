const token = location.hash.slice(1);
history.replaceState(null, '', location.pathname);
if (/^[A-Za-z0-9_-]{43}$/.test(token)) {
  const field = document.getElementById('token');
  field.value = token;
  field.form.querySelector('button').disabled = false;
  document.getElementById('instructions').textContent = 'Confirm your email to finish creating your account.';
}
