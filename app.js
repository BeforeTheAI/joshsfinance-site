(function(){
 var c=document.getElementById('chart'),bs=[].slice.call(document.querySelectorAll('[data-s]'));
 function chart(s){c.innerHTML='';var d=document.createElement('div');d.className='tradingview-widget-container';d.style.height='100%';d.innerHTML='<div class="tradingview-widget-container__widget" style="height:100%"></div>';var j=document.createElement('script');j.src='https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js';j.async=true;j.textContent=JSON.stringify({autosize:true,symbol:s,interval:'240',timezone:'America/New_York',theme:'dark',style:'1',locale:'en',allow_symbol_change:true,withdateranges:true});d.appendChild(j);c.appendChild(d);}
 bs.forEach(function(b){b.addEventListener('click',function(){bs.forEach(function(x){x.setAttribute('aria-pressed',x===b);});chart(b.dataset.s);});});chart(bs[0].dataset.s);
 var g=function(i){return document.getElementById(i);};
 fetch('https://api.alternative.me/fng/?limit=8').then(function(r){return r.json();}).then(function(j){var a=j.data,f=function(x){return x?x.value+' ('+x.value_classification+')':'--';};g('fv').textContent=a[0].value;g('fl').textContent=a[0].value_classification;g('fy').textContent=f(a[1]);g('fw').textContent=f(a[7]);}).catch(function(){g('fv').textContent='--';g('fl').textContent='Unavailable right now';});
})();
