// Named details elements also work as a group without JavaScript.
(() => {
  const menus = document.querySelectorAll('.site-nav .nav-group');
  function closeOutside(event) {
    for (const menu of menus) {
      if (menu.open && !menu.contains(event.target)) menu.open = false;
    }
  }
  document.addEventListener('click', closeOutside);
  document.addEventListener('focusin', closeOutside);
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape' || event.defaultPrevented) return;
    const menu = document.querySelector('.site-nav .nav-group[open]');
    if (menu) {
      menu.open = false;
      menu.querySelector('summary').focus();
    }
  });

  const contents = document.querySelector('nav[data-return-label]');
  if (!contents) return;
  const back = document.createElement('a');
  back.className = 'back-to-contents';
  back.href = '#' + contents.id;
  back.textContent = contents.dataset.returnLabel + ' ↑';
  contents.closest('main').append(back);
  function updateLink() {
    back.hidden = contents.getBoundingClientRect().bottom > 0;
  }
  window.addEventListener('scroll', updateLink, {passive:true});
  window.addEventListener('resize', updateLink);
  updateLink();
})();
