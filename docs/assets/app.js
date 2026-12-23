(function(){var p=document.querySelector('.progress');if(!p||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
function u(){var h=document.documentElement,m=h.scrollHeight-h.clientHeight;p.style.width=(m>0?h.scrollTop/m*100:0)+'%'}
addEventListener('scroll',u,{passive:true});u()})();

(function(){var f=document.getElementById('cf'),t=document.getElementById('thanks');if(!f)return;
function ok(){f.hidden=true;t.hidden=false;t.focus()}
if(/[?&]sent=1/.test(location.search))ok();
f.addEventListener('submit',function(e){if(!window.fetch)return;e.preventDefault();var b=f.querySelector('button'),er=document.getElementById('cf-err');er.hidden=true;b.disabled=true;
fetch(f.dataset.ajax,{method:'POST',headers:{Accept:'application/json'},body:new FormData(f)}).then(function(r){return r.json()}).then(function(d){if(d&&(d.success===true||d.success==='true'))ok();else throw 0}).catch(function(){er.hidden=false;b.disabled=false})})})();

(function(){
var form=document.getElementById('trk-filters');if(!form)return;
var stage=document.getElementById('flt-stage'),conf=document.getElementById('flt-conf'),count=document.getElementById('flt-count');
var rows=[].slice.call(document.querySelectorAll('.matrix tbody tr'));
function apply(){
 var s=stage.value,c=conf.value,n=0;
 rows.forEach(function(r){
  var ok=(!s||r.getAttribute('data-stage')===s)&&(!c||r.getAttribute('data-confirmation')===c);
  r.hidden=!ok;if(ok)n++;
 });
 if(count)count.textContent=n+' of '+rows.length+' rows shown';
}
stage.addEventListener('change',apply);conf.addEventListener('change',apply);apply();
var copy=document.getElementById('trk-copy'),sum=document.getElementById('trk-summary');
if(copy&&sum)copy.addEventListener('click',function(){
 var t=sum.textContent;
 if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(function(){copy.textContent='Summary copied';setTimeout(function(){copy.textContent='Copy summary'},2000)}).catch(function(){copy.textContent='Copy failed'});
 else copy.textContent=t;
});
})();

(function(){
var form=document.getElementById('cost-calc');if(!form)return;
var ids=['price','deploy','years','hours','uptime','maint','kwh','kwhprice','suphours','supwage'];
function num(id){var el=document.getElementById('cc-'+id);if(!el||el.value==='')return null;var v=parseFloat(el.value);return isFinite(v)?v:null}
function money(n){return n.toLocaleString('en-US',{style:'currency',currency:'USD',maximumFractionDigits:2})}
function fillFromQuery(){
 var q=new URLSearchParams(location.search);
 ids.forEach(function(id){if(q.has(id)){var el=document.getElementById('cc-'+id);if(el)el.value=q.get(id)}});
 if(ids.some(function(id){return q.has(id)}))calc();
}
function calc(){
 var missing=[],vals={};
 ids.forEach(function(id){var v=num(id);if(v===null){missing.push(id);vals[id]=0}else vals[id]=v});
 var out=document.getElementById('cc-out'),rate=document.getElementById('cc-rate'),br=document.getElementById('cc-break'),note=document.getElementById('cc-note');
 out.hidden=false;
 if(vals.years<=0||vals.hours<=0||vals.uptime<=0){
  rate.textContent='Cannot calculate';
  br.innerHTML='';
  note.textContent='Enter years above zero, powered-on hours above zero, and a productive share above zero. Uptime of zero would divide by zero productive hours.';
  return;
 }
 var capital=(vals.price+vals.deploy)/vals.years;
 var energy=vals.kwh*vals.kwhprice*vals.hours;
 var supervision=vals.suphours*vals.supwage*vals.hours;
 var total=capital+vals.maint+energy+supervision;
 var productive=vals.hours*(vals.uptime/100);
 var per=total/productive;
 rate.textContent=money(per)+' per productive hour';
 br.innerHTML='<li>Capital and deployment, per year: '+money(capital)+'</li><li>Maintenance and software, per year: '+money(vals.maint)+'</li><li>Energy, per year: '+money(energy)+'</li><li>Supervision, per year: '+money(supervision)+'</li><li>Productive hours, per year: '+productive.toLocaleString('en-US',{maximumFractionDigits:1})+'</li>';
 note.textContent=(missing.length?'Blank fields treated as zero: '+missing.join(', ')+'. ':'')+'This figure uses only the assumptions on this form. It is not a labour-savings estimate.';
}
form.addEventListener('submit',function(e){e.preventDefault();calc()});
var share=document.getElementById('cc-share');
if(share)share.addEventListener('click',function(){
 var q=new URLSearchParams();
 ids.forEach(function(id){var el=document.getElementById('cc-'+id);if(el&&el.value!=='')q.set(id,el.value)});
 var url=location.origin+location.pathname+(q.toString()?'?'+q.toString():'')+'#operating-cost';
 if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(url).then(function(){share.textContent='Link copied'}).catch(function(){share.textContent=url});
 else share.textContent=url;
});
fillFromQuery();
})();
