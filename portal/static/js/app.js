(() => {
  const menuButton = document.querySelector('[data-menu-button]');
  const menu = document.querySelector('[data-menu]');
  if (menuButton && menu) {
    menuButton.addEventListener('click', () => menu.classList.toggle('open'));
  }

  document.querySelectorAll('[data-dismiss]').forEach((button) => {
    button.addEventListener('click', () => button.closest('.flash')?.remove());
  });

  const chatBody = document.querySelector('[data-chat-body]');
  if (chatBody) chatBody.scrollTop = chatBody.scrollHeight;

  const statusSelect = document.querySelector('#status-select');
  const approvalFields = document.querySelector('[data-approval-fields]');
  const syncApprovalFields = () => {
    if (!statusSelect || !approvalFields) return;
    const approved = statusSelect.value === 'approved';
    approvalFields.style.display = approved ? 'block' : 'none';
    approvalFields.querySelectorAll('input[name="initial_password"]').forEach((input) => {
      input.required = approved;
    });
  };
  if (statusSelect && approvalFields) {
    statusSelect.addEventListener('change', syncApprovalFields);
    syncApprovalFields();
  }
})();
