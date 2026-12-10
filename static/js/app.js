
document.addEventListener('DOMContentLoaded', () => {
  // Add a small confirmation before cancelling an appointment.
  document.querySelectorAll('form[data-confirm]').forEach(form => {
    form.addEventListener('submit', event => {
      if (!window.confirm(form.dataset.confirm || 'Are you sure?')) event.preventDefault();
    });
  });

  // Automatically dismiss feedback messages.
  document.querySelectorAll('.flash').forEach(message => {
    window.setTimeout(() => {
      message.style.transition = 'opacity .35s ease, transform .35s ease';
      message.style.opacity = '0';
      message.style.transform = 'translateY(-5px)';
      window.setTimeout(() => message.remove(), 400);
    }, 5500);
  });

  // Keep the selected appointment date from being earlier than today.
  const dateInput = document.querySelector('#date');
  if (dateInput) {
    const today = new Date();
    const localToday = new Date(today.getTime() - today.getTimezoneOffset() * 60000)
      .toISOString().slice(0, 10);
    dateInput.min = dateInput.min || localToday;
  }
});
