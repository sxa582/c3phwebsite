(() => {
  'use strict';
  const section = document.querySelector('#social-updates');
  const host = document.querySelector('#c3ph-x-feed');
  const status = document.querySelector('#social-feed-status');
  if (!section || !host || !status) return;
  let started = false;
  let timeout;
  const unavailable = () => {
    status.textContent = 'The X feed is unavailable in this browser. Use the profile link to see the latest posts.';
  };
  const observer = new MutationObserver(() => {
    if (host.querySelector('iframe.twitter-timeline')) {
      clearTimeout(timeout);
      status.textContent = 'Posts are provided by X. If the feed is blank, use the profile link below.';
      observer.disconnect();
    }
  });
  const load = () => {
    if (started) return;
    started = true;
    observer.observe(host, {childList:true,subtree:true});
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://platform.twitter.com/widgets.js';
    script.charset = 'utf-8';
    script.onerror = unavailable;
    document.head.appendChild(script);
    timeout = setTimeout(() => {
      if (!host.querySelector('iframe.twitter-timeline')) unavailable();
    }, 12000);
  };
  if ('IntersectionObserver' in window) {
    const visibility = new IntersectionObserver(entries => {
      if (entries.some(entry => entry.isIntersecting)) {
        visibility.disconnect();
        load();
      }
    }, {rootMargin:'350px'});
    visibility.observe(section);
  } else load();
})();
