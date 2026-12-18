// Only the public site reports page views. Previews and local copies stay offline.
(() => {
  'use strict';
  const id = document.currentScript.dataset.measurementId;
  if (location.origin !== 'https://bwuebben.github.io' || !id || window['ga-disable-' + id]) return;

  // Retain unexpired refusals from the earlier version of the site.
  try {
    const choice = JSON.parse(localStorage.getItem('research-analytics-v1'));
    if (choice?.allow === false && choice.until > Date.now()) return;
  } catch { /* Storage may be unavailable. */ }

  const referrer = document.referrer ? new URL(document.referrer) : null;
  const options = {
    page_location: location.origin + location.pathname,
    page_referrer: referrer && /^https?:$/.test(referrer.protocol) ? referrer.origin : '',
    allow_google_signals: false,
    allow_ad_personalization_signals: false,
    cookie_domain: location.hostname,
    cookie_expires: 180 * 86400,
    cookie_update: false,
    cookie_flags: 'SameSite=Lax;Secure'
  };

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  gtag('consent', 'default', {
    ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied'
  });
  gtag('set', options);
  gtag('js', new Date());
  gtag('config', id, options);

  const tag = document.createElement('script');
  tag.async = true;
  tag.referrerPolicy = 'origin';
  tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
  document.head.append(tag);
})();
