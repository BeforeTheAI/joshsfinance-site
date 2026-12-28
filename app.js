(function(){
 'use strict';
 var all=function(s,r){return [].slice.call((r||document).querySelectorAll(s));},id=function(i){return document.getElementById(i);};
 function press(list,on){list.forEach(function(b){b.setAttribute('aria-pressed',b===on);});}

 // "3 hours ago" labels
 all('time[datetime]').forEach(function(t){var m=Math.round((Date.now()-new Date(t.dateTime))/6e4);if(isNaN(m)||m<0)return;
  t.title=new Date(t.dateTime).toLocaleString();
  t.textContent=m<2?'just now':m<60?m+' minutes ago':m<120?'1 hour ago':m<1440?Math.floor(m/60)+' hours ago':m<2880?'yesterday':Math.floor(m/1440)+' days ago';});

 // news filter
 var fs=all('[data-filter]');
 fs.forEach(function(b){b.addEventListener('click',function(){press(fs,b);all('main .news li').forEach(function(li){li.hidden=b.dataset.filter!=='all'&&li.dataset.cat!==b.dataset.filter;});});});

 // copy a prompt
 all('[data-copy]').forEach(function(b){b.addEventListener('click',function(){var el=id(b.dataset.copy),label='Copy prompt';
  function say(t){b.textContent=t;setTimeout(function(){b.textContent=label;},2200);}
  function select(){var r=document.createRange();r.selectNodeContents(el);var s=getSelection();s.removeAllRanges();s.addRange(r);say('Selected, now copy it');}
  if(navigator.clipboard)navigator.clipboard.writeText(el.textContent).then(function(){say('Copied');},select);else select();});});

 // free course sign-up: goes to the same BeforeTheTrade list as free.beforethetrade.com
 var ENDPOINT='https://script.google.com/macros/s/AKfycbwxZamp1yyyJY3cIsv75ue1ZaXGPOrernw5LNVe5iRDvc6sMRe-GYqYYHAQ27QekqIYjQ/exec';
 all('[data-signup]').forEach(function(f){f.addEventListener('submit',function(ev){ev.preventDefault();
  var n=f.elements.name.value.trim(),m=f.elements.email.value.trim(),err=f.querySelector('.err'),b=f.querySelector('button'),label=b.textContent;err.textContent='';
  if(f.elements.website.value)return;
  if(!n){err.textContent='Enter your first name.';f.elements.name.focus();return;}
  if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(m)){err.textContent='Enter a full email address, like you@email.com.';f.elements.email.focus();return;}
  b.disabled=true;b.textContent='Sending';
  fetch(ENDPOINT,{method:'POST',mode:'no-cors',body:new URLSearchParams({name:n.slice(0,60),email:m.slice(0,120),src:'jfsite'})}).then(function(){f.hidden=true;f.parentNode.querySelector('.done').hidden=false;})
  .catch(function(){b.disabled=false;b.textContent=label;err.textContent="That didn't go through. Check your connection and try again.";});});});

 // live chart
 var c=id('chart'),bs=all('[data-s]');
 function chart(s){c.innerHTML='';var d=document.createElement('div');d.className='tradingview-widget-container';d.style.height='100%';d.innerHTML='<div class="tradingview-widget-container__widget" style="height:100%"></div>';var j=document.createElement('script');j.src='https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js';j.async=true;j.textContent=JSON.stringify({autosize:true,symbol:s,interval:'240',timezone:'America/New_York',theme:'dark',style:'1',locale:'en',allow_symbol_change:true,withdateranges:true});d.appendChild(j);c.appendChild(d);}
 if(c&&bs.length){bs.forEach(function(b){b.addEventListener('click',function(){press(bs,b);chart(b.dataset.s);});});chart(bs[0].dataset.s);}

 // Fear & Greed
 if(id('fv'))fetch('https://api.alternative.me/fng/?limit=8').then(function(r){return r.json();}).then(function(j){var a=j.data,f=function(x){return x?x.value+' ('+x.value_classification+')':'--';};id('fv').textContent=a[0].value;id('fl').textContent=a[0].value_classification;id('fy').textContent=f(a[1]);id('fw').textContent=f(a[7]);}).catch(function(){id('fl').textContent='Unavailable right now';});
})();
