(function(){
 'use strict';
 var f=document.querySelector('[data-compose]');if(!f)return;
 var to=f.dataset.user+'@'+f.dataset.host,say=f.querySelector('[role=status]'),msg=f.elements.message;
 function link(kind){
  var su=f.elements.topic.value+' ('+f.dataset.host+')',b=msg.value.trim(),q=encodeURIComponent;
  return kind==='gmail'?'https://mail.google.com/mail/?view=cm&fs=1&to='+q(to)+'&su='+q(su)+'&body='+q(b):'mailto:'+to+'?subject='+q(su)+'&body='+q(b);}
 f.addEventListener('submit',function(e){e.preventDefault();});
 f.querySelectorAll('[data-send]').forEach(function(b){b.addEventListener('click',function(){
  if(!msg.value.trim()){say.textContent='Write your message first.';msg.focus();return;}
  say.textContent='Your message is ready in your email. Press send there to finish.';
  if(b.dataset.send==='gmail')window.open(link('gmail'),'_blank','noopener');else location.href=link('mail');});});
 f.querySelector('[data-copy-mail]').addEventListener('click',function(){
  var ok=function(){say.textContent='Copied '+to;},no=function(){say.textContent='Our address is '+to;};
  if(navigator.clipboard)navigator.clipboard.writeText(to).then(ok,no);else no();});
})();
