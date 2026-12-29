/* Google Analytics 4: one property for joshsfinance.com, beforethetrade.com and beforetheai.com */
(function(){
 'use strict';
 var ID='G-L6HE3Y5XGY';
 if(navigator.globalPrivacyControl||navigator.doNotTrack==='1')return;
 window.dataLayer=window.dataLayer||[];
 function gtag(){dataLayer.push(arguments);}
 window.gtag=gtag;
 var off={ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'};
 gtag('consent','default',Object.assign({analytics_storage:'granted'},off));
 gtag('consent','default',Object.assign({analytics_storage:'denied',region:['AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IE','IT','LV','LT','LU','MT','NL','PL','PT','RO','SK','SI','ES','SE','IS','LI','NO','GB','CH']},off));
 gtag('js',new Date());
 var c={allow_google_signals:false,allow_ad_personalization_signals:false},src=new URLSearchParams(location.search).get('src');
 if(src&&/^[a-z0-9_-]{1,30}$/i.test(src)&&!/utm_/.test(location.search)){c.campaign_name=src;c.campaign_medium='link';c.campaign_source=/^(yt|pin|short)/.test(src)?'youtube':/site$/.test(src)?'own_site':'social';}
 gtag('config',ID,c);
 var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+ID;document.head.appendChild(s);
 var PAID=/beforethetrade-2573|beforetheai-7069|whop\.com/,FREE=/beforethetrade-6948|beforetheai-6063/;
 document.addEventListener('click',function(e){
  var a=e.target.closest&&e.target.closest('a[href]');
  if(a&&(PAID.test(a.href)||FREE.test(a.href)))gtag('event','join_click',{plan:PAID.test(a.href)?'paid':'free',button:a.id||a.textContent.trim().slice(0,40)});
  if(a&&a.closest('.news'))gtag('event','news_click',{source:a.hostname.replace(/^www\./,''),category:a.closest('li').dataset.cat});
  var b=e.target.closest&&e.target.closest('[data-send]');
  if(b){var m=document.getElementById('ms');if(m&&m.value.trim())gtag('event','contact_message',{method:b.dataset.send});}
 });
 document.addEventListener('submit',function(e){
  var f=e.target;if(f.id!=='f'&&!f.hasAttribute('data-signup'))return;
  var n=0,t=setInterval(function(){var d=document.getElementById('done')||f.parentNode.querySelector('.done');
   if(d&&d.offsetParent!==null){clearInterval(t);gtag('event','generate_lead',{form:f.dataset.list==='news'?'newsletter':'free_email_course'});}else if(++n>30)clearInterval(t);},400);
 });
})();
