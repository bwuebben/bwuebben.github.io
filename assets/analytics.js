// The local script runs on the public site. Only an explicit opt-in loads Google.
(() => {
  'use strict';
  const id = document.currentScript.dataset.measurementId;
  if (!id || location.origin !== 'https://bwuebben.github.io') return;

  const key = 'research-analytics-v1';
  const lifetime = 180 * 86400;
  const settings = document.getElementById('analytics-choice');
  const disabled = 'ga-disable-' + id;
  const pageInfo = {
    page_location: location.origin + location.pathname,
    page_referrer: document.referrer ? new URL(document.referrer).origin : ''
  };
  let started = false;

  function choice() {
    try {
      const saved = JSON.parse(localStorage.getItem(key));
      if (saved?.until > Date.now() && typeof saved.allow === 'boolean') return saved.allow;
    } catch { /* Storage unavailable or invalid. Keep analytics off. */ }
    return null;
  }

  function stop() {
    window[disabled] = true;
    for (const name of ['_ga', '_ga_' + id.slice(2)]) {
      const expired = name + '=; Path=/; Max-Age=0; SameSite=Lax; Secure';
      document.cookie = expired;
      document.cookie = expired + '; Domain=' + location.hostname;
    }
  }

  function gtag() { window.dataLayer.push(arguments); }

  function paperClick(event) {
    if (window[disabled] || (event.type === 'auxclick' && event.button !== 1)) return;
    const link = event.target.closest?.('a[href]');
    if (!link) return;
    const url = new URL(link.href, location.href);
    const path = url.pathname;
    let name;
    if (url.origin === location.origin && /^\/papers\/[\w-]+\/paper\.pdf$/.test(path)) {
      name = 'paper_pdf_click';
    } else if (url.hostname === 'github.com' && path.startsWith('/bwuebben/') && path.endsWith('.pdf')) {
      name = 'github_pdf_click';
    } else if (url.hostname === 'arxiv.org' && /^\/(abs|pdf)\//.test(path)) {
      name = 'arxiv_click';
    } else if (['papers.ssrn.com', 'ssrn.com'].includes(url.hostname) && url.searchParams.has('abstract_id')) {
      name = 'ssrn_click';
    } else if ((url.hostname === 'doi.org' && path.startsWith('/10.5281/zenodo.')) ||
               (url.hostname === 'zenodo.org' && path.startsWith('/records/'))) {
      name = 'zenodo_click';
    } else return;

    // Only retain SSRN's numeric publication identifier. No fragments or search terms.
    const ssrn = url.searchParams.get('abstract_id');
    const query = name === 'ssrn_click' && /^\d+$/.test(ssrn) ? '?abstract_id=' + ssrn : '';
    const title = link.closest('.entries > li')?.querySelector('.entry-title a');
    const source = title ? new URL(title.href).pathname : location.pathname;
    const slug = source.match(/^\/papers\/([\w-]+)\/(?:index\.html)?$/)?.[1];
    const data = {...pageInfo, link_domain: url.hostname, link_url: url.origin + path + query};
    if (slug && slug !== 'mathematics-ranking') data.paper_id = slug;
    gtag('event', name, data);
  }

  function start() {
    if (started || settings || choice() !== true) return;
    started = true;
    window[disabled] = false;
    window.dataLayer = window.dataLayer || [];
    window.gtag = gtag;
    gtag('consent', 'default', {
      analytics_storage: 'granted', ad_storage: 'denied',
      ad_user_data: 'denied', ad_personalization: 'denied'
    });
    const options = {
      ...pageInfo,
      allow_google_signals: false, allow_ad_personalization_signals: false,
      cookie_domain: location.hostname, cookie_expires: lifetime, cookie_update: false,
    };
    gtag('set', options);
    gtag('js', new Date());
    gtag('config', id, options);
    const script = document.createElement('script');
    script.async = true;
    script.referrerPolicy = 'origin';
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    document.head.append(script);
    document.addEventListener('click', paperClick, true);
    document.addEventListener('auxclick', paperClick, true);
  }

  const notice = document.createElement('section');
  notice.className = 'analytics-notice';
  notice.setAttribute('aria-label', 'Analytics cookies');
  notice.innerHTML = `<span role="status"></span><div>
    <button type="button" value="no">Decline</button>
    <button type="button" value="yes">Allow</button></div>`;
  const message = notice.querySelector('span');
  if (settings) {
    settings.append(notice);
  } else {
    message.innerHTML = 'May I use Google Analytics cookies to count visits and paper link clicks? <a href="/privacy/">Privacy</a>';
    document.querySelector('.site-header').after(notice);
    const footer = document.createElement('div');
    footer.className = 'analytics-settings';
    footer.innerHTML = '<a href="/privacy/">Privacy and cookie settings</a>';
    document.body.append(footer);
  }

  function refresh() {
    const allowed = choice();
    if (settings) message.textContent = allowed ? 'Analytics cookies are allowed.' : 'Analytics cookies are off.';
    else notice.hidden = allowed !== null;
    if (allowed === true) {
      if (started && window[disabled]) location.reload();
      else start();
    } else if (started || allowed === false) stop();
  }

  notice.addEventListener('click', event => {
    if (event.target.tagName !== 'BUTTON') return;
    const allow = event.target.value === 'yes';
    try {
      localStorage.setItem(key, JSON.stringify({allow, until: Date.now() + lifetime * 1000}));
    } catch {
      stop();
      message.textContent = 'Analytics is off. Your browser could not save this choice.';
      return;
    }
    refresh();
  });
  window.addEventListener('storage', event => {
    if (event.key === key || event.key === null) refresh();
  });
  window.addEventListener('pageshow', event => { if (event.persisted) refresh(); });
  refresh();
})();
