(function(){var p=document.querySelector('.progress');if(!p||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
function u(){var h=document.documentElement,m=h.scrollHeight-h.clientHeight;p.style.width=(m>0?h.scrollTop/m*100:0)+'%'}
addEventListener('scroll',u,{passive:true});u()})();

(function(){
  var KEY='hn_consent',banner=document.getElementById('cookie-banner'),accept=document.getElementById('cookie-accept'),reject=document.getElementById('cookie-reject'),settings=document.getElementById('cookie-settings');
  function read(){try{return localStorage.getItem(KEY)}catch(e){return null}}
  function save(v){try{localStorage.setItem(KEY,v)}catch(e){}}
  function update(state){if(typeof gtag==='function')gtag('consent','update',{analytics_storage:state})}
  function show(focusBtn){if(!banner)return;banner.hidden=false;if(focusBtn&&accept)accept.focus()}
  if(read()!=='accepted'&&read()!=='rejected')show(false);
  if(accept)accept.addEventListener('click',function(){save('accepted');update('granted');if(banner)banner.hidden=true});
  if(reject)reject.addEventListener('click',function(){save('rejected');update('denied');if(banner)banner.hidden=true});
  if(settings)settings.addEventListener('click',function(e){e.preventDefault();show(true)});
})();

(function(){var f=document.getElementById('cf'),t=document.getElementById('thanks');if(!f)return;
function ok(){f.hidden=true;t.hidden=false;t.focus()}
if(/[?&]sent=1/.test(location.search))ok();
f.addEventListener('submit',function(e){if(!window.fetch)return;e.preventDefault();var b=f.querySelector('button'),er=document.getElementById('cf-err');er.hidden=true;b.disabled=true;
fetch(f.dataset.ajax,{method:'POST',headers:{Accept:'application/json'},body:new FormData(f)}).then(function(r){return r.json()}).then(function(d){if(d&&(d.success===true||d.success==='true'))ok();else throw 0}).catch(function(){er.hidden=false;b.disabled=false})})})();
