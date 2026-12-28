/* Scroll reveals, counting numbers and small touches. Skipped for people who ask for less motion. */
(function(){
 'use strict';
 if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
 var root=document.documentElement,all=function(s){return [].slice.call(document.querySelectorAll(s));};
 var vh=innerHeight,io=new IntersectionObserver(function(es){es.forEach(function(x){if(!x.isIntersecting)return;io.unobserve(x.target);x.target.classList.add('in');
   setTimeout(function(){x.target.classList.remove('rv','in');x.target.style.removeProperty('--d');},1300);});},{rootMargin:'0px 0px -8% 0px'});
 root.classList.add('motion');
 all('section h2,section .sub,.course,.also li,.plan,.plans>div,.card,.rows li,.rows div,.days li,.stack li,.box:not(.box .box),.prompt,.vid,.prem>div:first-child,.cert img,.brands article,.news li,.social li,.about .face,.signup,.price,.creds li').forEach(function(el){
  if(el.closest('.compose,.doc,.dash,header,details')||el.getBoundingClientRect().top<vh*.92)return;
  var sib=el.parentNode?[].indexOf.call(el.parentNode.children,el):0;
  el.classList.add('rv');el.style.setProperty('--d',Math.min(sib%6,5)*70+'ms');io.observe(el);});
 var nums=new IntersectionObserver(function(es){es.forEach(function(x){if(!x.isIntersecting)return;nums.unobserve(x.target);
  var el=x.target,full=el.textContent,m=full.match(/^(\D*)([\d,]+)(\D*)$/);if(!m)return;var end=+m[2].replace(/,/g,''),t0;if(end<5)return;
  el.style.minWidth=el.offsetWidth+'px';
  (function step(t){t0=t0||t;var p=Math.min(((t||0)-(t0||0))/1100,1),v=Math.round(end*(1-Math.pow(1-p,3)));el.textContent=p<1?m[1]+v.toLocaleString('en-US')+m[3]:full;if(p<1)requestAnimationFrame(step);})();
 });},{threshold:.6});
 all('.facts dd,.stats dd').forEach(function(d){nums.observe(d);});
 var play=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){play.unobserve(x.target);x.target.classList.add('play');}});},{threshold:.25});
 all('.peek,.lesson,.week').forEach(function(d){play.observe(d);});
})();
