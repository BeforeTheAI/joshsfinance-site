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
 function chart(s){c.innerHTML='';var d=document.createElement('div');d.className='tradingview-widget-container';d.style.height='100%';d.innerHTML='<div class="tradingview-widget-container__widget" style="height:calc(100% - 32px)"></div><div class="tradingview-widget-copyright"><a href="https://www.tradingview.com/" rel="noopener nofollow" target="_blank"><span class="blue-text">Track all markets on TradingView</span></a></div>';var j=document.createElement('script');j.src='https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js';j.async=true;j.textContent=JSON.stringify({autosize:true,symbol:s,interval:'240',timezone:'America/New_York',theme:'dark',style:'1',locale:'en',allow_symbol_change:true,withdateranges:true});d.appendChild(j);c.appendChild(d);}
 if(c&&bs.length){bs.forEach(function(b){b.addEventListener('click',function(){press(bs,b);chart(b.dataset.s);});});chart(bs[0].dataset.s);}

 // XRP calculator (price from Coinbase; what people type stays in the browser)
 var X=id('xc');
 if(X){var supply=+X.dataset.supply*1e9,live=0,ts=all('[data-xt]');
  var num=function(i){var t=id(i).value.replace(/[$,\s]/g,'');return /^\d*\.?\d+$|^\d+\.$/.test(t)?+t:NaN;};
  var money=function(n){return (n<0?'-$':'$')+Math.abs(n).toLocaleString('en-US',{minimumFractionDigits:Math.abs(n)<1000&&n%1?2:0,maximumFractionDigits:Math.abs(n)<1000?2:0});};
  var big=function(n){return n>=1e12?'$'+(n/1e12).toLocaleString('en-US',{maximumFractionDigits:2})+' trillion':n>=1e9?'$'+(n/1e9).toFixed(1)+' billion':money(n);};
  var calc=function(){var a=num('xa'),t=num('xt'),b=num('xb'),g=num('xg'),set=function(i,ok,v,no){id(i).textContent=ok?v():no;};
   set('xv',a>=0&&t>=0,function(){return money(a*t);},'--');
   set('xm',t>=0,function(){return big(t*supply);},'--');
   set('xq',g>=0&&t>0,function(){return Math.ceil(g/t).toLocaleString('en-US')+' XRP';},'--');
   set('xp',a>=0&&t>=0&&b>=0,function(){var d=a*(t-b);return money(d)+(b>0?' ('+(d<0?'':'+')+Math.round((t/b-1)*100).toLocaleString('en-US')+'%)':'');},id('xb').value?'--':'Add your buy price');
   if(live){set('xn',a>=0,function(){return money(a*live);},'--');set('xx',t>=0,function(){return (t/live).toFixed(1)+'x the current price';},'--');}
   ts.forEach(function(k){k.setAttribute('aria-pressed',+k.dataset.xt===t);});};
  X.querySelector('form').addEventListener('submit',function(ev){ev.preventDefault();});
  all('input',X).forEach(function(i){i.addEventListener('input',calc);});
  ts.forEach(function(k){k.addEventListener('click',function(){id('xt').value=k.dataset.xt;calc();});});calc();
  fetch('https://api.coinbase.com/v2/prices/XRP-USD/spot').then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(j){live=+j.data.amount;if(!(live>0))throw 0;id('xs').textContent='XRP is $'+live.toFixed(4)+' on Coinbase as of '+new Date().toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit'})+'.';calc();})
  .catch(function(){live=0;id('xn').textContent=id('xx').textContent='Unavailable';id('xs').textContent='The live price is unavailable right now. Everything else still works.';});}

 // Fear & Greed
 if(id('fv'))fetch('https://api.alternative.me/fng/?limit=8').then(function(r){return r.json();}).then(function(j){var a=j.data,f=function(x){return x?x.value+' ('+x.value_classification+')':'--';};id('fv').textContent=a[0].value;id('fl').textContent=a[0].value_classification;id('fy').textContent=f(a[1]);id('fw').textContent=f(a[7]);}).catch(function(){id('fl').textContent='Unavailable right now';});
})();
