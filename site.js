(function(){
  var toggle=document.getElementById('menu-toggle'),sb=document.getElementById('sidebar');
  if(toggle&&sb){
    // mobile menu: announces its state, moves focus in, closes on Escape and returns focus to the button
    toggle.setAttribute('aria-controls','sidebar');toggle.setAttribute('aria-expanded','false');
    function setMenu(open,refocus){
      sb.classList.toggle('open',open);toggle.setAttribute('aria-expanded',String(open));
      toggle.setAttribute('aria-label',open?'Close menu':'Open menu');
      if(open){var f=sb.querySelector('#search')||sb.querySelector('a');if(f)f.focus();}
      else if(refocus){toggle.focus();}
    }
    toggle.addEventListener('click',function(){setMenu(!sb.classList.contains('open'),false);});
    var st=document.getElementById('search-toggle');
    if(st)st.addEventListener('click',function(){setMenu(true,false);var s=document.getElementById('search');if(s)s.focus();});
    document.querySelector('.content').addEventListener('click',function(){if(sb.classList.contains('open'))setMenu(false,false);});
    document.addEventListener('keydown',function(e){
      if(e.key==='Escape'&&sb.classList.contains('open')&&getComputedStyle(toggle).display!=='none')setMenu(false,true);});
  }

  // ---------- search: shared engine for the sidebar dropdown and the search.html results page ----------
  var box=document.getElementById('search'),out=document.getElementById('search-results'),idx=null;
  var SV=(box&&box.getAttribute('data-v'))||'0';
  function load(){if(idx)return Promise.resolve(idx);
    return fetch('assets/search.json?v='+SV).then(function(r){return r.json();}).then(function(d){
      // pre-normalise once: lower case, straight quotes, no accents (so `fiance' finds fianc\u00e9)
      d.forEach(function(e){e._t=norm(e.t);e._p=norm(e.p);e._b=norm(e.b||'');});idx=d;return d;});}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function norm(s){s=String(s).toLowerCase().replace(/[\u2018\u2019\u02bc]/g,"'").replace(/[\u201c\u201d]/g,'"');
    // strip accents one character at a time so positions still line up with the original text
    return s.normalize?s.replace(/[^\u0000-~]/g,function(c){return c.normalize('NFD').charAt(0);}):s;}
  var STOP={the:1,a:1,an:1,of:1,and:1,'in':1,to:1,is:1,on:1,'for':1,at:1,by:1,with:1};
  // plural search words also find the singular (symbols -> symbol, which still matches symbols)
  function stem(w){return w.length>4&&/s$/.test(w)&&!/ss$/.test(w)?w.replace(/(ies)$/,'y').replace(/s$/,''):w;}
  function terms(q){var t=norm(q).replace(/["']/g,' ').split(/[^a-z0-9]+/).filter(function(w){return w.length>1&&!STOP[w];}).map(stem);
    return t.length?t:norm(q).split(/\s+/).filter(Boolean);}
  // matches at the start of a word count fully; matches inside a word (fiance in defiance) count a little
  function count(h,w){var n=0,i=h.indexOf(w);while(i>-1&&n<20){n+=(i===0||!/[a-z0-9]/.test(h.charAt(i-1)))?1:0.2;i=h.indexOf(w,i+w.length);}return n;}
  // every term must appear somewhere (title, part or text); titles count most, then the whole phrase, then frequency
  function find(data,q){
    var ts=terms(q),phrase=norm(q).trim(),res=[],seen={};
    if(!ts.length)return res;
    for(var i=0;i<data.length;i++){
      var e=data[i],sc=0,ok=true;
      for(var j=0;j<ts.length;j++){
        var w=ts[j],inT=e._t.indexOf(w)>-1,inP=e._p.indexOf(w)>-1,nb=count(e._b,w);
        if(!inT&&!inP&&!nb){ok=false;break;}
        sc+=(inT?12:0)+(e._t.indexOf(w)===0?4:0)+(inP?3:0)+Math.min(nb,8)+(nb>=1?3:0);
      }
      if(!ok||seen[e.u])continue;
      if(ts.length>1&&e._t.indexOf(phrase)>-1)sc+=20;
      if(ts.length>1&&e._b.indexOf(phrase)>-1)sc+=10;
      seen[e.u]=1;res.push({e:e,s:sc,o:i});
    }
    res.sort(function(a,b){return b.s-a.s||a.o-b.o;});
    return res;
  }
  function hl(s,ts){var e=esc(s),n=norm(e);var marks=[];
    ts.forEach(function(w){var i=n.indexOf(w);while(i>-1){marks.push([i,i+w.length]);i=n.indexOf(w,i+w.length);}});
    if(!marks.length)return e;
    marks.sort(function(a,b){return a[0]-b[0];});
    var o='',last=0;marks.forEach(function(m){if(m[0]<last)return;o+=e.substring(last,m[0])+'<b>'+e.substring(m[0],m[1])+'</b>';last=m[1];});
    return o+e.substring(last);}
  function snip(r,ts,len){var b=r.e.b||'';if(!b)return '';var n=r.e._b,k=-1;
    // section text starts with its own heading; skip it so the snippet doesn't repeat the title
    var h=norm(r.e.t.split(' - ').pop()),from=n.indexOf(h)===0?h.length:0;
    for(var j=0;j<ts.length&&k<0;j++)k=n.indexOf(ts[j],from);
    if(k<0)for(j=0;j<ts.length&&k<0;j++)k=n.indexOf(ts[j]);
    if(k<0)return '';var st=Math.max(k>=from?from:0,k-60);
    if(st>from){var sp=b.indexOf(' ',st);if(sp>-1&&sp<k)st=sp+1;}   // start on a whole word
    while(st<k&&b.charAt(st)===' ')st++;
    return (st>from?'\u2026':'')+b.substring(st,k+len)+(k+len<b.length?'\u2026':'');}
  // Record each search as an anonymous GoatCounter event (no names, no IPs stored by us), so the teacher can see
  // what students look for, and especially what finds nothing. Shows in the GoatCounter dashboard under "search/..."
  function logSearch(q,n,tries){
    tries=tries||0;
    var gc=window.goatcounter;
    if(!gc||!gc.count){if(tries<10)setTimeout(function(){logSearch(q,n,tries+1);},700);return;}
    try{gc.count({path:(n?'search/':'search-no-results/')+norm(q).slice(0,60),title:n+' results',event:true});}catch(e){}
  }
  // where a result lives: the part, then the page when it differs from the heading (several pages have a 'The Lottery' section)
  function where(e){return e.p+(e.g?' › '+e.g:'');}
  function goAll(q){location.href='search.html?q='+encodeURIComponent(q);}
  var HINT='Try a shorter word, a character or story name (Tessie, Miranda, &lsquo;The Witch&rsquo;) or a skill (symbols, contention, Section C).';

  if(box&&out){
    // ARIA combobox: the box owns the suggestion list; the highlighted option is announced via aria-activedescendant
    box.setAttribute('role','combobox');box.setAttribute('aria-expanded','false');
    out.setAttribute('role','listbox');out.setAttribute('aria-label','Search suggestions');
    function show(on){out.classList.toggle('show',on);box.setAttribute('aria-expanded',String(on));
      if(!on){box.removeAttribute('aria-activedescendant');cur=-1;}}
    function run(){
      var q=box.value.trim();
      if(q.length<2){show(false);out.innerHTML='';return;}
      load().then(function(data){
        if(box.value.trim()!==q)return;
        var ts=terms(q),res=find(data,q);
        if(!res.length){out.innerHTML='<div class="nores" role="status">No matches for &ldquo;'+esc(q)+'&rdquo;. '+HINT+'</div>';show(true);return;}
        // the full-results link goes first so it is always visible, even when the list scrolls
        out.innerHTML='<a class="sr-all" role="option" id="sg-all" href="search.html?q='+encodeURIComponent(q)+'">See all '+res.length+' result'+(res.length>1?'s':'')+'</a>'+
          res.slice(0,8).map(function(r,i){var s=snip(r,ts,60);
          return '<a role="option" id="sg-'+i+'" href="'+esc(r.e.u)+'">'+hl(r.e.t,ts)+'<small class="sg-where">'+esc(where(r.e))+'</small>'+(s?'<small class="sg-snip">'+hl(s,ts)+'</small>':'')+'</a>';
        }).join('');
        cur=-1;show(true);
      });
    }
    box.addEventListener('input',run);
    box.addEventListener('focus',run);
    document.addEventListener('click',function(e){
      if(!out.contains(e.target)&&e.target!==box)show(false);});
    // keyboard: arrows move through results; Enter opens the highlighted result, or the full results page; Escape closes
    var cur=-1;
    function items(){return [].slice.call(out.querySelectorAll('a'));}
    function mark(i){var a=items();a.forEach(function(x,j){x.classList.toggle('kb',j===i);x.setAttribute('aria-selected',String(j===i));});
      if(a[i]){a[i].scrollIntoView({block:'nearest'});box.setAttribute('aria-activedescendant',a[i].id);}cur=i;}
    box.addEventListener('input',function(){cur=-1;});
    box.addEventListener('keydown',function(e){
      var a=items();
      if(e.key==='ArrowDown'&&a.length){e.preventDefault();mark(Math.min(cur+1,a.length-1));}
      else if(e.key==='ArrowUp'&&a.length){e.preventDefault();mark(Math.max(cur-1,0));}
      else if(e.key==='Enter'){e.preventDefault();
        if(cur>-1&&a[cur])location.href=a[cur].getAttribute('href');
        else if(box.value.trim())goAll(box.value.trim());}
      else if(e.key==='Escape'){show(false);}
    });
  }

  // full results page
  var list=document.getElementById('sr-list');
  if(list){
    var q0=(new URLSearchParams(location.search).get('q')||'').trim(),sq=document.getElementById('sr-q'),cnt=document.getElementById('sr-count');
    if(sq){sq.value=q0;if(!q0)sq.focus();}
    if(box)box.value=q0;
    if(q0.length<2){cnt.textContent=q0?'Type at least two letters.':'Type a word or phrase and press Enter.';}
    else load().then(function(data){
      var ts=terms(q0),res=find(data,q0);
      logSearch(q0,res.length);
      document.title='Search: '+q0+' \u00b7 '+document.title.split(' \u00b7 ').pop();
      if(!res.length){cnt.innerHTML='No results for &ldquo;'+esc(q0)+'&rdquo;. '+HINT;return;}
      cnt.innerHTML=res.length+' result'+(res.length>1?'s':'')+' for &ldquo;'+esc(q0)+'&rdquo;';
      list.innerHTML=res.slice(0,200).map(function(r){var s=snip(r,ts,180);
        return '<li><a href="'+esc(r.e.u)+'">'+hl(r.e.t,ts)+'</a><span class="sr-part">'+esc(where(r.e))+'</span>'+(s?'<p>'+hl(s,ts)+'</p>':'')+'</li>';
      }).join('');
    }).catch(function(){cnt.textContent='Search could not load. Check your connection and try again.';});
  }
})();
(function(){
  var el=document.getElementById('countdown');
  if(!el)return;
  var target=new Date(el.getAttribute('data-target')).getTime();
  var d=document.getElementById('cd-d'),h=document.getElementById('cd-h'),
      m=document.getElementById('cd-m'),s=document.getElementById('cd-s');
  function pad(n){return n<10?'0'+n:''+n;}
  function tick(){
    var diff=target-Date.now();
    if(diff<=0){
      el.classList.add('cd-done');
      el.querySelector('.eb-label').textContent='The English exam is here. Good luck!';
      el.querySelector('.eb-time').style.display='none';
      clearInterval(iv);return;
    }
    var days=Math.floor(diff/86400000);
    d.textContent=days;
    h.textContent=pad(Math.floor(diff/3600000)%24);
    m.textContent=pad(Math.floor(diff/60000)%60);
    s.textContent=pad(Math.floor(diff/1000)%60);
    var u=days<=7?'cd-final':days<=30?'cd-near':days<=100?'cd-mid':'';
    ['cd-mid','cd-near','cd-final'].forEach(function(c){el.classList.remove(c);});
    if(u)el.classList.add(u);
  }
  var iv=setInterval(tick,1000);tick();
})();
(function(){
  var foot=document.querySelector('.side-foot');
  if(foot){
    var b=document.createElement('button');b.className='theme-toggle';b.id='theme-toggle';
    b.textContent=document.documentElement.getAttribute('data-theme')==='dark'?'Light mode':'Dark mode';
    b.addEventListener('click',function(){
      var d=document.documentElement.getAttribute('data-theme')==='dark';
      document.documentElement.setAttribute('data-theme',d?'':'dark');
      try{localStorage.setItem('siteTheme',d?'light':'dark');}catch(e){}
      b.textContent=d?'Dark mode':'Light mode';
    });
    foot.insertBefore(b,foot.firstChild);
  }
  var t=document.createElement('button');t.id='to-top';t.setAttribute('aria-label','Back to top');t.innerHTML='&#8593;';
  t.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'});});
  document.body.appendChild(t);
  window.addEventListener('scroll',function(){t.classList.toggle('show',window.scrollY>600);},{passive:true});
})();

(function(){
  var bar=document.createElement('div');bar.id='progress-bar';document.body.appendChild(bar);
  function upd(){var h=document.documentElement.scrollHeight-window.innerHeight;
    bar.style.width=(h>200?Math.min(100,window.scrollY/h*100):0)+'%';}
  window.addEventListener('scroll',upd,{passive:true});upd();


  document.addEventListener('click',function(e){
    var img=e.target.closest&&e.target.closest('img.content-img');
    if(!img)return;
    var ov=document.createElement('div');ov.className='lb-overlay';
    var big=document.createElement('img');big.src=img.src;big.alt=img.alt||'';
    ov.appendChild(big);ov.addEventListener('click',function(){ov.remove();});
    document.addEventListener('keydown',function esc2(ev){if(ev.key==='Escape'){ov.remove();document.removeEventListener('keydown',esc2);}});
    document.body.appendChild(ov);
  });

  var sb=document.getElementById('sidebar');
  var act=sb&&(sb.querySelector('.subnav li.active')||sb.querySelector('.toc li.active'));
  if(sb&&act){var r=act.getBoundingClientRect(),rs=sb.getBoundingClientRect();
    if(r.top>rs.bottom-80||r.top<rs.top)sb.scrollTop+=r.top-rs.top-sb.clientHeight/2;}

  try{
    var here=location.pathname.split('/').pop()||'index.html';
    var okPage=/^[A-Za-z0-9._-]+\.html$/; // plain page names only: a crafted URL must never reach an href
    if(here!=='index.html'&&here!=='404.html'&&here!=='search.html'&&okPage.test(here)){
      var tt=(document.title||'').split(' · ')[0];
      localStorage.setItem('lastPage',JSON.stringify({u:here,t:tt}));
      // the last few pages, newest first, for the home page's "recently viewed" line
      var rp=JSON.parse(localStorage.getItem('recentPages')||'[]').filter(function(x){return x&&x.u!==here;});
      rp.unshift({u:here,t:tt});localStorage.setItem('recentPages',JSON.stringify(rp.slice(0,5)));
    }else if(here==='index.html'){
      var lp=JSON.parse(localStorage.getItem('lastPage')||'null');
      var slot=document.getElementById('resume-slot');
      var hero=document.querySelector('.hero');
      if(lp&&lp.u&&okPage.test(lp.u)&&(slot||hero)){
        var a=document.createElement('a');a.className='resume-chip';a.href=lp.u;
        a.innerHTML='<span class="rc-label">Resume</span> '+lp.t.replace(/[<>&]/g,'')+' →';
        if(slot){slot.appendChild(a);}else{hero.parentNode.insertBefore(a,hero.nextSibling);}
        var more=JSON.parse(localStorage.getItem('recentPages')||'[]').filter(function(x){return x&&x.u!==lp.u&&okPage.test(x.u);}).slice(0,3);
        if(slot&&more.length){var p=document.createElement('p');p.className='recent-line';
          p.appendChild(document.createTextNode('Also recently: '));
          more.forEach(function(x,i){var l=document.createElement('a');l.href=x.u;l.textContent=String(x.t||x.u);p.appendChild(l);
            if(i<more.length-1)p.appendChild(document.createTextNode(', '));});
          slot.appendChild(p);}
      }
    }
  }catch(e){}
})();
(function(){
  document.addEventListener('click',function(e){
    var mk=e.target.closest&&e.target.closest('mark.anno');
    document.querySelectorAll('mark.anno.open').forEach(function(m){if(m!==mk)m.classList.remove('open');});
    if(mk){
      mk.classList.toggle('open');
      if(mk.classList.contains('open')){
        var r=mk.getBoundingClientRect();
        mk.classList.toggle('tip-up',r.bottom>window.innerHeight-260);
      }
      e.stopPropagation();
    }
    var lg=e.target.closest&&e.target.closest('.lg[data-cat]');
    if(lg){
      var cat=lg.dataset.cat,was=lg.classList.contains('active');
      document.querySelectorAll('.lg').forEach(function(b){b.classList.remove('active');});
      document.querySelectorAll('mark.anno').forEach(function(m){m.classList.remove('anno-match');});
      document.querySelectorAll('.lg').forEach(function(b){b.setAttribute('aria-pressed',String(b===lg&&!was));});
      if(was){document.body.classList.remove('anno-filtered');}
      else{
        lg.classList.add('active');
        document.body.classList.add('anno-filtered');
        document.querySelectorAll('mark.anno-'+cat).forEach(function(m){m.classList.add('anno-match');});
      }
    }
  });
})();
(function(){
  console.log('%cInspecting the page instead of studying?','font-size:16px;font-weight:bold;color:#7a1f2b');
  console.log('%cVery Section C of you — now analyse how this site positions its audience.','font-size:13px;color:#b7892f');

  function toast(msg,ms){
    var t=document.createElement('div');t.className='egg-toast';t.textContent=msg;
    document.body.appendChild(t);
    requestAnimationFrame(function(){t.classList.add('show');});
    setTimeout(function(){t.classList.remove('show');setTimeout(function(){t.remove();},450);},ms||7000);
  }

  var h=new Date().getHours();
  if(h>=0&&h<4){
    try{
      if(!sessionStorage.getItem('midnightNudge')){
        sessionStorage.setItem('midnightNudge','1');
        setTimeout(function(){toast("It's past midnight. Mrs Appleyard would have had you in bed hours ago. The quote banks will still be here tomorrow.",10000);},2500);
      }
    }catch(e){}
  }

  var sb=document.getElementById('search');
  if(sb){
    sb.addEventListener('input',function(){
      var q=sb.value.trim().toLowerCase().replace(/[^a-z ]/g,'');
      var still=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
      if(q==='a dream within a dream'||q==='dream within a dream'){
        sb.value='';
        if(!still){document.body.classList.add('dream-blur');setTimeout(function(){document.body.classList.remove('dream-blur');},2600);}
        toast("\u2018What we see and what we seem are but a dream, a dream within a dream.\u2019",6000);
      }
      if(q==='the lottery'){
        toast("You drew a blank slip. Lucky. Keep revising.",5000);
      }
      if(/^(do a )?barr?ell? ?roll$/.test(q)&&!still){
        sb.value='';
        document.body.classList.remove('barrel-roll');
        void document.body.offsetWidth;
        document.body.classList.add('barrel-roll');
        setTimeout(function(){document.body.classList.remove('barrel-roll');},1400);
      }
    });
  }
})();


/* Exam checklists: clickable tick boxes, remembered per browser */
(function(){
  var f=(location.pathname.split('/').pop()||'');
  if(!/^(p10-|r25-checklist|p11-final-exam-checklist)/.test(f))return;
  var main=document.getElementById('main');if(!main)return;
  var key='av-check:'+f,state={};
  try{state=JSON.parse(localStorage.getItem(key)||'{}');}catch(e){}
  main.querySelectorAll('section li').forEach(function(li,i){
    if(li.querySelector('ul,ol'))return;
    var cb=document.createElement('input');cb.type='checkbox';cb.checked=!!state[i];
    li.classList.add('chk');if(cb.checked)li.classList.add('done');
    li.insertBefore(cb,li.firstChild);
    li.addEventListener('click',function(e){
      if(e.target.tagName==='A')return;
      if(e.target!==cb)cb.checked=!cb.checked;
      state[i]=cb.checked;li.classList.toggle('done',cb.checked);
      try{localStorage.setItem(key,JSON.stringify(state));}catch(e){}
    });
  });
})();

/* Quote Banks: toggle between grouping by theme and by story (Lottery) or character (Picnic).
   Each item starts with an <em> naming its story/speaker; that is the grouping key. */
(function(){
  var sec=document.querySelector('.quotes-page[data-sortable]');
  if(!sec) return;
  var INV="The Investigators and the Town";
  var MODES={
    story:{label:"Story",strip:true,alias:{},
      order:["The Daemon Lover","Like Mother Used to Make","The Villager","The Witch","The Renegade",
        "After You, My Dear Alphonse","Charles","Flower Garden","Elizabeth","Of Course","The Tooth","The Lottery"]},
    character:{label:"Character",strip:false,
      alias:{"Mademoiselle":"Mademoiselle de Poitiers","Michael":"Michael Fitzhubert","Albert":"Albert Crundall",
        "Sara":"Sara Waybourne","Mr Hussey":INV,"Sergeant Bumpher":INV,"Mrs Bumpher":INV,"A townsman":INV,
        "The doctor":INV,"The head gardener":INV},
      order:["Miranda","Marion","Irma","Edith","Mrs Appleyard","Sara Waybourne","Miss McCraw",
        "Mademoiselle de Poitiers","Miss Lumley","Michael Fitzhubert","Albert Crundall",INV]}
  };
  var mode=MODES[sec.dataset.sortable]||MODES.story, ORDER=mode.order;
  var themes=[].slice.call(sec.querySelectorAll(':scope > section'));
  var groups={};
  themes.forEach(function(ts){
    var h=ts.querySelector('h2,h3,h4,h5'); var theme=h?h.textContent.trim():'';
    ts.querySelectorAll('li').forEach(function(li){
      var em=li.querySelector('p > em:first-child, :scope > em:first-child');
      var key=em?em.textContent.trim():'Other', story=mode.alias[key]||key;
      var c=li.cloneNode(true), cem=c.querySelector('em');
      if(mode.strip&&em&&cem){ // drop the now-redundant "Title:" prefix
        var p=cem.parentNode; p.removeChild(cem);
        if(p.firstChild&&p.firstChild.nodeType===3) p.firstChild.nodeValue=p.firstChild.nodeValue.replace(/^\s*:\s*/,'');
      }
      var tag=document.createElement('span'); tag.className='qb-tag'; tag.textContent=theme;
      (c.querySelector('p')||c).appendChild(tag);
      (groups[story]=groups[story]||[]).push(c);
    });
  });
  var view=document.createElement('div'); view.className='qb-by-story'; view.hidden=true;
  ORDER.concat(Object.keys(groups).filter(function(k){return ORDER.indexOf(k)<0;})).forEach(function(s){
    if(!groups[s]) return;
    var h=document.createElement('h2'); h.className='hl4'; var em=document.createElement('em'); em.textContent=s; h.appendChild(em);
    var ul=document.createElement('ul'); groups[s].forEach(function(li){ul.appendChild(li);});
    view.appendChild(h); view.appendChild(ul);
  });
  var bar=document.createElement('div'); bar.className='qb-sort'; bar.setAttribute('role','group');
  bar.innerHTML='<span>Sort by</span><button type="button" data-v="theme" aria-pressed="true">Theme</button><button type="button" data-v="story" aria-pressed="false">'+mode.label+'</button>';
  var toc=sec.querySelector('.page-toc'), anchor=toc||sec.querySelector('h1');
  anchor.parentNode.insertBefore(bar,anchor.nextSibling);
  sec.appendChild(view);
  function show(v){
    var story=v==='story';
    themes.forEach(function(t){t.hidden=story;}); view.hidden=!story; if(toc) toc.hidden=story;
    bar.querySelectorAll('button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.v===v));});
    try{localStorage.setItem('qb-sort',v);}catch(e){}
  }
  bar.addEventListener('click',function(e){var b=e.target.closest('button'); if(b) show(b.dataset.v);});
  try{ if(localStorage.getItem('qb-sort')==='story') show('story'); }catch(e){}
})();

/* Long pages: an "On this page" button appears once the inline contents box has scrolled away */
(function(){
  var toc=document.querySelector('.content .page-toc');
  if(!toc||document.documentElement.scrollHeight<window.innerHeight*3) return;
  var links=toc.querySelector('ul'); if(!links) return;
  var btn=document.createElement('button');btn.id='toc-fab';btn.type='button';
  btn.textContent='On this page';btn.setAttribute('aria-expanded','false');btn.setAttribute('aria-controls','toc-pop');
  var pop=document.createElement('nav');pop.id='toc-pop';pop.setAttribute('aria-label','On this page');pop.hidden=true;
  pop.appendChild(links.cloneNode(true));
  document.body.appendChild(pop);document.body.appendChild(btn);
  function set(open,refocus){pop.hidden=!open;btn.setAttribute('aria-expanded',String(open));
    if(open){var a=pop.querySelector('a');if(a)a.focus();}else if(refocus){btn.focus();}}
  btn.addEventListener('click',function(){set(pop.hidden,false);});
  pop.addEventListener('click',function(e){if(e.target.closest('a'))set(false,false);});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!pop.hidden)set(false,true);});
  document.addEventListener('click',function(e){if(!pop.hidden&&!pop.contains(e.target)&&e.target!==btn)set(false,false);});
  if('IntersectionObserver' in window){
    new IntersectionObserver(function(en){btn.classList.toggle('show',!en[0].isIntersecting&&en[0].boundingClientRect.top<0);
      if(en[0].isIntersecting)set(false,false);}).observe(toc);
  }else{btn.classList.add('show');}
})();


/* Section links: a small link beside each section heading copies a direct link to it */
(function(){
  var content=document.querySelector('.content'); if(!content) return;
  function note(msg){var n=document.createElement('div');n.className='mini-toast';n.setAttribute('role','status');n.textContent=msg;
    document.body.appendChild(n);setTimeout(function(){n.remove();},2200);}
  content.querySelectorAll('section[id] > h2, section[id] > h3').forEach(function(h){
    if(h.closest('.page-toc,.exam-band,.sc-paper')) return;
    var id=h.parentNode.id, a=document.createElement('a');
    a.className='anchor-link';a.href='#'+id;a.setAttribute('aria-label','Copy link to '+h.textContent.trim());a.textContent='#';
    a.addEventListener('click',function(e){
      e.preventDefault();var url=location.href.split('#')[0]+'#'+id;
      history.replaceState(null,'','#'+id);
      if(navigator.clipboard){navigator.clipboard.writeText(url).then(function(){note('Link copied');},function(){note('Link: '+url);});}
      else{note('Link: '+url);}
    });
    h.appendChild(a);
  });
})();

/* Mark chapters as done: saved in this browser, shown in the sidebar and on part pages */
(function(){
  var KEY='donePages',done={};
  try{done=JSON.parse(localStorage.getItem(KEY)||'{}');}catch(e){}
  function save(){try{localStorage.setItem(KEY,JSON.stringify(done));}catch(e){}}
  var here=location.pathname.split('/').pop()||'index.html';
  function paint(){
    document.querySelectorAll('.subnav a, .ch-card').forEach(function(a){
      var f=(a.getAttribute('href')||'').split('#')[0];
      var on=!!done[f];a.classList.toggle('is-done',on);
      var sr=a.querySelector('.done-sr');
      if(on&&!sr){sr=document.createElement('span');sr.className='vh done-sr';sr.textContent=' (done)';a.appendChild(sr);}
      if(!on&&sr)sr.remove();
    });
    document.querySelectorAll('.toc li.grp').forEach(function(g){
      var links=g.querySelectorAll('.subnav a'),n=0;
      links.forEach(function(a){if(done[(a.getAttribute('href')||'').split('#')[0]])n++;});
      var b=g.querySelector('.done-count');
      if(!b){b=document.createElement('span');b.className='done-count';var s=g.querySelector('.grp-row a');if(s)s.appendChild(b);}
      b.textContent=n?n+'/'+links.length:'';
      if(n)b.setAttribute('aria-label',n+' of '+links.length+' chapters done');else b.removeAttribute('aria-label');
    });
  }
  var pos=document.querySelector('.content .ch-pos'), pn=document.querySelector('.content .prevnext');
  if(pos&&pn){
    var btn=document.createElement('button');btn.type='button';btn.className='done-btn';
    function label(){var on=!!done[here];btn.setAttribute('aria-pressed',String(on));
      btn.textContent=on?'✓ Done. Select to undo':'Mark this chapter as done';}
    btn.addEventListener('click',function(){if(done[here])delete done[here];else done[here]=1;save();label();paint();});
    label();pn.parentNode.insertBefore(btn,pn);
  }
  paint();
})();

/* Ask Appleyard bubble: the floating button (and the highlight button) open the chat in a panel on this page. */
(function(){
  var fab = document.getElementById('max-fab');
  if (!fab || document.documentElement.classList.contains('ac-embed')) return;
  var box = null, frame = null, lastFocus = null;
  var page = location.pathname.split('/').pop() || 'index.html';
  function build(){
    box = document.createElement('div'); box.id = 'aa-bubble'; box.hidden = true;
    box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'Ask Appleyard');
    box.innerHTML = '<div class="aa-head"><b>Ask Appleyard</b><a href="ask-appleyard.html?from=' + encodeURIComponent(page) + '">Open full page</a>' +
      '<button type="button" aria-label="Close chat">&times;</button></div><iframe title="Ask Appleyard chat"></iframe>';
    frame = box.querySelector('iframe');
    box.querySelector('button').addEventListener('click', close);
    document.body.appendChild(box);
  }
  function open(q){
    if (!box) build();
    lastFocus = document.activeElement;
    var url = 'ask-appleyard.html?embed=1&from=' + encodeURIComponent(page) + (q ? '&q=' + encodeURIComponent(q) : '');
    if (q || !frame.getAttribute('src')) frame.setAttribute('src', url);
    box.hidden = false; box.querySelector('button').focus();
  }
  function close(){ box.hidden = true; if (lastFocus && lastFocus.focus) lastFocus.focus(); }
  fab.addEventListener('click', function(e){
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
    e.preventDefault(); if (box && !box.hidden) close(); else open();
  });
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && box && !box.hidden) close(); });
  document.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('#max-sel');
    if (!a) return;
    e.preventDefault();
    open(new URL(a.href, location.href).searchParams.get('q'));
  });
})();

/* Ask Appleyard about selected text (as Ask Max did). Only where the bot is on: pages with its button. */
(function(){
  if (!document.getElementById('max-fab')) return;
  var btn = null;
  function hide(){ if (btn){ btn.remove(); btn = null; } }
  function show(e){
    if (btn && e.target === btn) return;
    var touch = e.type === 'touchend';
    setTimeout(function(){
      hide();
      var sel = window.getSelection();
      var txt = sel ? sel.toString().trim() : '';
      if (txt.length < 12 || txt.length > 300) return;
      var main = document.getElementById('main');
      if (!main || !sel.anchorNode || !main.contains(sel.anchorNode)) return;
      var rect = sel.getRangeAt(0).getBoundingClientRect();
      var page = location.pathname.split('/').pop() || 'index.html';
      btn = document.createElement('a');
      btn.id = 'max-sel';
      btn.textContent = 'Ask Appleyard about this';
      btn.href = 'ask-appleyard.html?from=' + encodeURIComponent(page) +
        '&q=' + encodeURIComponent('From the guide: "' + txt + '" - can you explain this?');
      btn.style.top = (window.scrollY + (touch ? rect.bottom + 12 : rect.top - 42)) + 'px';
      btn.style.left = Math.min(window.innerWidth - 200, Math.max(10, rect.left + rect.width / 2 - 90)) + window.scrollX + 'px';
      document.body.appendChild(btn);
    }, touch ? 400 : 10);
  }
  document.addEventListener('mouseup', show);
  document.addEventListener('touchend', show);
  document.addEventListener('mousedown', function(e){ if (btn && e.target !== btn) hide(); });
})();

/* Sidebar sections: the arrow button expands or collapses a section's pages; the title is a plain link. */
document.querySelectorAll('.toc .grp-toggle').forEach(function(b){
  b.addEventListener('click',function(){
    var ul=document.getElementById(b.getAttribute('aria-controls')),open=b.getAttribute('aria-expanded')==='true';
    b.setAttribute('aria-expanded',String(!open));if(ul)ul.hidden=open;
  });
});

/* Offline copy: sw.js sits at the site root so it covers every page. */
if ('serviceWorker' in navigator && location.protocol !== 'file:') navigator.serviceWorker.register('sw.js').catch(function(){});
