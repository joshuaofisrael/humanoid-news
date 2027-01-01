(function(){var p=document.querySelector('.progress');if(!p||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
function u(){var h=document.documentElement,m=h.scrollHeight-h.clientHeight;p.style.width=(m>0?h.scrollTop/m*100:0)+'%'}
addEventListener('scroll',u,{passive:true});u()})();

/* Legal-gate consent: no gtag / AdSense / Cloudflare beacon until Accept.
   GPC (Sec-GPC) is treated as Reject. Choice stored in localStorage hn_consent. */
(function(){
  var KEY='hn_consent';
  var GA_ID='G-4Q07ZSQ88T';
  var ADS_CLIENT='ca-pub-5681559774142917';
  var CF_TOKEN=(document.documentElement.getAttribute('data-cf-beacon-token')||'').trim();
  var ADS_ENABLED=(document.documentElement.getAttribute('data-ads-enabled')||'false')==='true';
  var banner=document.getElementById('cookie-banner');
  var accept=document.getElementById('cookie-accept');
  var reject=document.getElementById('cookie-reject');
  var settings=document.getElementById('cookie-settings');
  var loaded=false;

  function read(){try{return localStorage.getItem(KEY)}catch(e){return null}}
  function save(v){try{localStorage.setItem(KEY,v)}catch(e){}}
  function gpc(){try{return navigator.globalPrivacyControl===true}catch(e){return false}}
  function stripLocation(){
    try{return location.origin+location.pathname}catch(e){return undefined}
  }
  function show(focusBtn){
    if(!banner)return;
    banner.hidden=false;
    banner.setAttribute('aria-hidden','false');
    if(focusBtn&&accept)accept.focus();
  }
  function hide(){
    if(!banner)return;
    banner.hidden=true;
    banner.setAttribute('aria-hidden','true');
  }
  function loadTracking(){
    if(loaded)return;
    loaded=true;
    window.dataLayer=window.dataLayer||[];
    window.gtag=window.gtag||function(){dataLayer.push(arguments)};
    gtag('consent','default',{analytics_storage:'granted',ad_storage:'granted',ad_user_data:'granted',ad_personalization:'denied',wait_for_update:0});
    gtag('js',new Date());
    gtag('config',GA_ID,{anonymize_ip:true,allow_google_signals:false,page_location:stripLocation()});
    var s=document.createElement('script');
    s.async=true;
    s.src='https://www.googletagmanager.com/gtag/js?id='+encodeURIComponent(GA_ID);
    document.head.appendChild(s);
    if(ADS_ENABLED&&ADS_CLIENT){
      window.adsbygoogle=window.adsbygoogle||[];
      // No certified CMP in this sprint: request non-personalized ads only after Accept.
      (adsbygoogle.requestNonPersonalizedAds=1);
      var a=document.createElement('script');
      a.async=true;
      a.crossOrigin='anonymous';
      a.src='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client='+encodeURIComponent(ADS_CLIENT);
      document.head.appendChild(a);
    }
    if(CF_TOKEN){
      var b=document.createElement('script');
      b.defer=true;
      b.src='https://static.cloudflareinsights.com/beacon.min.js';
      b.setAttribute('data-cf-beacon',JSON.stringify({token:CF_TOKEN}));
      document.body.appendChild(b);
    }
  }
  function revokeTracking(){
    try{window['ga-disable-'+GA_ID]=true}catch(e){}
    if(typeof gtag==='function'){
      gtag('consent','update',{analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
    }
  }
  function applyAccepted(){save('accepted');loadTracking();hide()}
  function applyRejected(){save('rejected');revokeTracking();hide()}

  var stored=read();
  if(gpc()){
    applyRejected();
  }else if(stored==='accepted'){
    loadTracking();
    hide();
  }else if(stored==='rejected'){
    revokeTracking();
    hide();
  }else{
    show(false);
  }

  if(accept)accept.addEventListener('click',function(){applyAccepted()});
  if(reject)reject.addEventListener('click',function(){applyRejected()});
  if(settings)settings.addEventListener('click',function(e){e.preventDefault();show(true)});
})();

(function(){var f=document.getElementById('cf'),t=document.getElementById('thanks');if(!f)return;
function ok(){f.hidden=true;t.hidden=false;t.focus()}
if(/[?&]sent=1/.test(location.search))ok();
f.addEventListener('submit',function(e){if(!window.fetch)return;e.preventDefault();var b=f.querySelector('button'),er=document.getElementById('cf-err');er.hidden=true;b.disabled=true;
fetch(f.dataset.ajax,{method:'POST',headers:{Accept:'application/json'},body:new FormData(f)}).then(function(r){return r.json()}).then(function(d){if(d&&(d.success===true||d.success==='true'))ok();else throw 0}).catch(function(){er.hidden=false;b.disabled=false})})})();
