const menuButton = document.querySelector('.menu-toggle');
const mobileMenu = document.getElementById('mobile-nav');
const languageMenu = document.querySelector('.language-picker');
const menuText = menuButton.querySelector('span');
const closedMenuText = menuText.textContent;
const closedMenuLabel = menuButton.getAttribute('aria-label');
const closeLabels = {
  ja: { text: 'CLOSE', label: 'メニューを閉じる' },
  en: { text: 'CLOSE', label: 'Close menu' },
  ko: { text: '닫기', label: '메뉴 닫기' },
}[document.documentElement.lang];
function setMenu(open) {
  menuButton.setAttribute('aria-expanded', String(open));
  mobileMenu.hidden = !open;
  if (open) languageMenu.open = false;
  menuText.textContent = open ? closeLabels.text : closedMenuText;
  menuButton.setAttribute('aria-label', open ? closeLabels.label : closedMenuLabel);
}
menuButton.addEventListener('click', () => setMenu(mobileMenu.hidden));
mobileMenu.addEventListener('click', e => {
  if (e.target.closest('a')) setMenu(false);
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && !mobileMenu.hidden) { setMenu(false); menuButton.focus(); }
});
document.addEventListener('click', e => {
  if (!mobileMenu.hidden && !e.target.closest('.masthead')) setMenu(false);
});
window.matchMedia('(min-width: 1051px)').addEventListener('change', e => { if (e.matches) setMenu(false); });

languageMenu.addEventListener('toggle', () => {
  if (languageMenu.open) setMenu(false);
});
document.addEventListener('click', event => {
  if (!languageMenu.contains(event.target)) languageMenu.open = false;
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && languageMenu.open) {
    languageMenu.open = false;
    languageMenu.querySelector('summary').focus();
  }
});
function syncSection() {
  for (const link of languageMenu.querySelectorAll('a')) link.hash = location.hash;
  const target = document.getElementById(location.hash.slice(1));
  const disclosure = target?.closest('details');
  if (disclosure && !disclosure.open) {
    disclosure.open = true;
    target.scrollIntoView();
  }
}
syncSection();
window.addEventListener('hashchange', syncSection);

const inquiry = document.getElementById('inquiry');
const mail = document.getElementById('email-action');
const emailAddress = mail.getAttribute('href').split('?')[0];
inquiry.addEventListener('change', () => {
  mail.href = emailAddress + '?subject=' + encodeURIComponent(mail.dataset.prefix + inquiry.value);
});
