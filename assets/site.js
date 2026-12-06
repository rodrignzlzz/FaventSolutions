(function(){
  var d=document, root=d.documentElement;
  var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(reduce) root.classList.remove('js-anim'); else root.classList.add('js-anim');
  var yr=d.getElementById('yr'); if(yr) yr.textContent=new Date().getFullYear();
  var stage=d.getElementById('stage');

  /* Vitrina del inicio: las piezas pasan de una a otra con el scroll (escenario fijo y parallax).
     Los QR son decorativos (patrón con esquinas de QR; no son códigos reales). */
  function drawQR(svg,seed){
    var n=25, s=seed, o='';
    var rnd=function(){ s=(s*9301+49297)%233280; return s/233280; };
    var cell=function(x,y){ o+='<rect x="'+x+'" y="'+y+'" width="1.03" height="1.03" style="--d:'+(x+y)+'"/>'; };
    var find=function(fx,fy){ for(var y=0;y<7;y++) for(var x=0;x<7;x++){ if(x===0||y===0||x===6||y===6||(x>1&&x<5&&y>1&&y<5)) cell(fx+x,fy+y); } };
    for(var y=0;y<n;y++) for(var x=0;x<n;x++){
      if((x<8&&y<8)||(x>n-9&&y<8)||(x<8&&y>n-9)) continue;
      if(x>14&&x<22&&y>14&&y<22){ if(x>15&&x<21&&y>15&&y<21&&(x===16||y===16||x===20||y===20||(x===18&&y===18))) cell(x,y); continue; }
      if(rnd()>.52) cell(x,y);
    }
    find(0,0); find(n-7,0); find(0,n-7);
    svg.innerHTML=o;
  }
  var track=d.getElementById('vit'), piece=track?track.querySelector('.vit'):null;
  if(track&&piece){
    track.querySelectorAll('.vq').forEach(function(q,i){ drawQR(q,41+i*57); });
    var vps=[].slice.call(track.querySelectorAll('.vp')), N=vps.length;
    var objs=vps.map(function(v){ return v.querySelector('.vp-o'); }), shs=vps.map(function(v){ return v.querySelector('.vp-sh'); });
    var vns=[].slice.call(track.querySelectorAll('.vn')), dots=[].slice.call(track.querySelectorAll('.vit-dots button'));
    var vi=track.querySelector('.vit-i b'), heroIn=track.querySelector('.hero-in'), vstage=track.querySelector('.vit-stage');
    var wide=window.matchMedia('(min-width: 961px)'), cur=-1, start0=0, span=1;
    var clamp=function(v,a,b){ return v<a?a:(v>b?b:v); };
    var ease=function(t){ return t<.5? 4*t*t*t : 1-Math.pow(-2*t+2,3)/2; };
    function measure(){
      var sp=track.querySelector(wide.matches?'.hv-sp':'.hv-sp2'), st=wide.matches?track.querySelector('.hv-stick'):piece;
      if(!sp||reduce){ span=0; return; }
      var top=parseFloat(getComputedStyle(st).top)||0, spTop=sp.getBoundingClientRect().top+window.pageYOffset;
      span=sp.offsetHeight; start0=spTop-st.offsetHeight-top;
    }
    function render(f){
      var W=vstage.offsetWidth||400;
      vps.forEach(function(v,k){
        var dd=k-f, a=Math.abs(dd), o=clamp(1-a*1.6,0,1);
        v.style.opacity=o; v.style.visibility=o<.01?'hidden':'visible';
        objs[k].style.transform='translate3d('+(dd*W*.05).toFixed(1)+'px,'+(dd*W*.38).toFixed(1)+'px,0) rotate('+(dd*7).toFixed(2)+'deg) scale('+(1-a*.14).toFixed(3)+')';
        shs[k].style.transform='translate3d(0,'+(dd*W*.1).toFixed(1)+'px,0) scale('+(1-a*.35).toFixed(3)+')';
        if(vns[k]){ vns[k].style.opacity=clamp(1-a*2.2,0,1); vns[k].style.transform='translate3d(0,'+(dd*22).toFixed(1)+'px,0)'; }
      });
      var r=Math.round(f);
      if(r!==cur){ cur=r;
        vps.forEach(function(v,k){ v.classList.toggle('on',k===r); });
        vns.forEach(function(v,k){ v.classList.toggle('on',k===r); });
        dots.forEach(function(b,k){ if(k===r) b.setAttribute('aria-current','true'); else b.removeAttribute('aria-current'); });
        if(vi) vi.textContent=(r<9?'0':'')+(r+1);
      }
    }
    var at=0;
    function frame(){
      if(!span){ render(at); return; }
      var p=clamp((window.pageYOffset-start0)/span,0,1), raw=p*(N-1), i=Math.min(N-2,Math.floor(raw)), t=raw-i;
      render(i+ease(clamp((t-.2)/.6,0,1)));
      if(heroIn) heroIn.style.transform=wide.matches?'translate3d(0,'+(-p*36).toFixed(1)+'px,0)':'';
    }
    dots.forEach(function(b,k){ b.addEventListener('click',function(){
      if(!span){ at=k; render(k); return; }
      var t=start0+span*(k/(N-1)); window.scrollTo({top:Math.round(t),behavior:'smooth'});
    }); });
    var vt=false; window.addEventListener('scroll',function(){ if(!vt){ vt=true; requestAnimationFrame(function(){ frame(); vt=false; }); } },{passive:true});
    window.addEventListener('resize',function(){ measure(); frame(); });
    wide.addEventListener&&wide.addEventListener('change',function(){ measure(); frame(); });
    measure(); frame();
    if(d.fonts&&d.fonts.ready) d.fonts.ready.then(function(){ measure(); frame(); });
    if('IntersectionObserver' in window) new IntersectionObserver(function(es){ piece.classList.toggle('off',!es[0].isIntersecting); }).observe(piece);
  }

  /* Titular que entra palabra a palabra (solo el del inicio) */
  if(!reduce){
    d.querySelectorAll('[data-split]').forEach(function(el){
      var i=0, nodes=[].slice.call(el.childNodes);
      nodes.forEach(function(n){
        if(n.nodeType!==3) return;
        var frag=d.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach(function(part){
          if(!part) return;
          if(/^\s+$/.test(part)){frag.appendChild(d.createTextNode(part));return;}
          var w=d.createElement('span'); w.className='ww';
          var c=d.createElement('i'); c.style.setProperty('--i',i++); c.textContent=part; w.appendChild(c); frag.appendChild(w);
        });
        el.replaceChild(frag,n);
      });
    });
  }

  /* Entrada: titular y escenario, en cuanto la tipografía está lista (sin pantalla de carga) */
  var started=false;
  function start(){
    if(started) return; started=true;
    var h=d.querySelector('.hero [data-split]'); if(h) h.classList.add('wgo');
    if(piece) setTimeout(function(){ piece.classList.add('in'); },120);
    if(stage){ setTimeout(function(){ stage.classList.add('in'); if(!reduce) setTimeout(function(){ stage.classList.add('play'); },1100); },150); }
  }
  if(reduce){ start(); }
  else {
    if(d.fonts && d.fonts.ready) d.fonts.ready.then(start);
    setTimeout(start,500);
  }

  /* Las pantallas de ejemplo «se encienden» al verse (barras y puntuaciones) */
  var io=('IntersectionObserver' in window)? new IntersectionObserver(function(es){
    es.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target);} });
  },{threshold:.25}) : null;
  d.querySelectorAll('.vis').forEach(function(el){ if(io) io.observe(el); else el.classList.add('in'); });

  /* El bucle del escenario se para cuando no se ve */
  if(stage && 'IntersectionObserver' in window){
    new IntersectionObserver(function(es){ stage.classList.toggle('off',!es[0].isIntersecting); }).observe(stage);
  }

  /* Códigos QR decorativos (patrón con esquinas de QR; no es un código real) */
  function qr(svg,seed){
    var n=25, s=seed, out='';
    function rnd(){ s=(s*9301+49297)%233280; return s/233280; }
    function finder(x,y){ return '<rect x="'+x+'" y="'+y+'" width="7" height="7" fill="#1E2226"/><rect x="'+(x+1)+'" y="'+(y+1)+'" width="5" height="5" fill="#fff"/><rect x="'+(x+2)+'" y="'+(y+2)+'" width="3" height="3" fill="#1E2226"/>'; }
    function inF(x,y){ return (x<8&&y<8)||(x>n-9&&y<8)||(x<8&&y>n-9); }
    for(var y=0;y<n;y++) for(var x=0;x<n;x++){ if(inF(x,y)) continue; if(rnd()>.52) out+='<rect x="'+x+'" y="'+y+'" width="1" height="1"/>'; }
    svg.innerHTML='<rect width="25" height="25" fill="#fff"/><g fill="#1E2226">'+out+'</g>'+finder(0,0)+finder(n-7,0)+finder(0,n-7)+'<rect x="16" y="16" width="5" height="5" fill="#1E2226"/><rect x="17" y="17" width="3" height="3" fill="#fff"/><rect x="18" y="18" width="1" height="1" fill="#1E2226"/>';
  }
  d.querySelectorAll('.qr-svg').forEach(function(s,i){ qr(s,7+i*31); });

  /* Botón de pausa: para el bucle del escenario y el brillo de la pieza */
  var mb=d.querySelector('.motion-btn');
  if(mb && stage) mb.addEventListener('click',function(){
    var p=mb.getAttribute('aria-pressed')!=='true';
    mb.setAttribute('aria-pressed',p); stage.classList.toggle('paused',p); if(piece) piece.classList.toggle('paused',p);
  });

  /* Frase que se enciende con el scroll */
  var st=d.getElementById('st'), words=[], lit=-1;
  if(st){
    var txt=st.textContent; st.textContent='';
    txt.split(' ').forEach(function(w){ var s=d.createElement('span'); s.className='w'; s.textContent=w; st.appendChild(s); st.appendChild(d.createTextNode(' ')); words.push(s); });
    if(reduce) words.forEach(function(w){w.classList.add('on')});
  }

  /* Línea de los pasos */
  var steps=d.getElementById('steps'), fill=steps?steps.querySelector('.steps-line i'):null, line=steps?steps.querySelector('.steps-line'):null;
  var lis=steps?[].slice.call(steps.querySelectorAll('.steps > li')):[];
  var narrow=window.matchMedia('(max-width: 960px)');
  function fitLine(){
    if(!line||!lis.length) return;
    line.style.bottom = narrow.matches ? (lis[lis.length-1].offsetHeight-24)+'px' : '';
  }
  function onScroll(){
    var vh=window.innerHeight;
    if(st && !reduce){
      var r=st.getBoundingClientRect(), p=Math.min(1,Math.max(0,(vh*.85-r.top)/(r.height+vh*.45)));
      var k=Math.round(p*words.length);
      if(k!==lit){ lit=k; words.forEach(function(w,i){ w.classList.toggle('on',i<k); }); }
    }
    if(steps){
      var r2=steps.getBoundingClientRect(), p2=Math.min(1,Math.max(0,(vh*.75-r2.top)/(r2.height*.9)));
      if(reduce) p2=1;
      if(fill) fill.style.transform=(narrow.matches?'scaleY(':'scaleX(')+p2.toFixed(3)+')';
      lis.forEach(function(li,i){ li.classList.toggle('on', p2>0 && p2 >= (lis.length>1? i/(lis.length-1) : 0) - .001); });
    }
  }
  var tick=false; window.addEventListener('scroll',function(){ if(!tick){ tick=true; requestAnimationFrame(function(){ onScroll(); tick=false; }); } },{passive:true});
  window.addEventListener('resize',function(){ fitLine(); onScroll(); }); fitLine(); onScroll();

  /* Resalte que se desliza en el menú */
  var nav=d.querySelector('.nav-links'), hl=d.querySelector('.nl-hl');
  if(nav&&hl){
    var shown=false;
    function moveTo(a){ var r=a.getBoundingClientRect(), nr=nav.getBoundingClientRect(); if(!shown){hl.classList.add('jump');} hl.style.width=r.width+'px'; hl.style.transform='translateX('+(r.left-nr.left)+'px)'; if(!shown){ hl.offsetWidth; hl.classList.remove('jump'); shown=true;} hl.classList.add('on'); }
    nav.querySelectorAll('a').forEach(function(a){ a.addEventListener('mouseenter',function(){moveTo(a)}); a.addEventListener('focus',function(){moveTo(a)}); });
    nav.addEventListener('mouseleave',function(){ hl.classList.remove('on'); shown=false; });
    nav.addEventListener('focusout',function(e){ if(!nav.contains(e.relatedTarget)){ hl.classList.remove('on'); shown=false; } });
  }

  /* Barra del móvil: enlaces a las páginas; la actual viene marcada en el HTML */
  var mtab=d.querySelector('.mtab');
  if(mtab){
    var pill=mtab.querySelector('.mtab-t'), curA=mtab.querySelector('a[aria-current]');
    var contact=d.getElementById('contacto'), hero=d.querySelector('.hero'), mt=false;
    function upd(){
      mt=false;
      if(getComputedStyle(mtab).display==='none') return;
      if(curA){ pill.style.opacity=1; pill.style.width=curA.offsetWidth+'px'; pill.style.transform='translateX('+curA.offsetLeft+'px)'; } else { pill.style.opacity=0; }
      var vh=window.innerHeight, off=false;
      /* Se esconde sobre el titular del inicio y al llegar al formulario, para no tapar sus campos */
      if(hero && hero.getBoundingClientRect().bottom > vh*.6) off=true;
      if(contact && contact.getBoundingClientRect().top < vh*.8) off=true;
      mtab.classList.toggle('off',off);
    }
    window.addEventListener('scroll',function(){ if(!mt){ mt=true; requestAnimationFrame(upd); } },{passive:true}); window.addEventListener('resize',upd); upd();
  }

  /* Formulario: sector en un desplegable y, debajo, lo que se puede pedir en ese sector (datos de #f-data,
     que genera _src/build.py con el catálogo). Se envía a info@favent.es con Web3Forms; si falla, se ofrece
     el mismo mensaje ya escrito por WhatsApp o por email. */
  var CONTACT='info@favent.es', WA='https://wa.me/34633952154';
  // Clave pública de Web3Forms (pensada para ir en la web; la cuenta es la de info@favent.es)
  var W3F_KEY='2b88c1f7-7442-4b12-b03d-1b9379e5c379', W3F='https://api.web3forms.com/submit';
  var form=d.getElementById('form'), fdata=d.getElementById('f-data');
  if(form && fdata){
    var D=JSON.parse(fdata.textContent), byId={};
    D.sectores.forEach(function(x){ byId[x.id]=x; });
    var sel=form.sector, pick=d.getElementById('f-pick'), err=d.getElementById('f-err'), cnt=d.getElementById('f-count');
    var send=d.getElementById('f-send'), fail=d.getElementById('f-fail'), done=d.getElementById('f-done');
    function esc(t){ return String(t).replace(/[&<>"]/g,function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
    function lower(n){ return /^[A-ZÁÉÍÓÚ][a-záéíóúñ]/.test(n)? n.charAt(0).toLowerCase()+n.slice(1) : n; }
    function chip(group,v){ return '<label><input type="checkbox" name="'+group+'" value="'+esc(v)+'"><span>'+esc(v)+'</span></label>'; }
    function card(v,t){ return '<label class="f-card"><input type="checkbox" name="empezar" value="'+esc(v)+'"><span><b>'+esc(v)+'</b><small>'+esc(t)+'</small></span></label>'; }
    function grp(title,inner,extra,cls){ return '<fieldset class="f-grp"><legend class="f-leg">'+title+'</legend>'+(extra||'')+'<div class="'+(cls||'chips')+'">'+inner+'</div></fieldset>'; }
    function render(){
      var x=byId[sel.value]; if(!x) return;
      var keep={}; [].forEach.call(form.querySelectorAll('input[name="web"]:checked,input[name="piezas"]:checked'),function(i){ keep[i.name+'|'+i.value]=1; });
      var start=x.start||D.start;
      var h=grp('Por dónde empezar',start.map(function(p){ return card(p[0],p[1]); }).join(''),'','f-cards');
      h+=grp(x.g===2?'Software':'Software para '+esc(lower(x.n)),x.soft.map(function(p){ return chip('software',p[0]); }).join(''));
      h+=grp('Tu web',D.web.map(function(v){ return chip('web',v); }).join(''));
      h+=grp('Piezas con QR y NFC',D.piezas.map(function(v){ return chip('piezas',v); }).join(''));
      pick.innerHTML='<div class="f-groups">'+h+'</div>';
      [].forEach.call(pick.querySelectorAll('input'),function(i){ if(keep[i.name+'|'+i.value]) i.checked=true; });
      count();
    }
    function chosen(name){ return [].slice.call(form.querySelectorAll('input[name="'+name+'"]:checked')).map(function(i){ return i.value; }); }
    function total(){ return ['empezar','software','web','piezas'].reduce(function(a,n){ return a+chosen(n).length; },0); }
    function count(){ var n=total(); cnt.textContent=n? ' · '+n : ''; cnt.hidden=!n; if(n) hide(d.getElementById('e-pick')); }
    function hide(m){ m.textContent=''; m.hidden=true; }
    var checks=[
      {el:sel, msg:d.getElementById('e-sector'), test:function(v){ return v? '' : 'Elige tu sector (o «Otro sector»).'; }},
      {el:null, msg:d.getElementById('e-pick'), test:function(){ return !sel.value || total()? '' : 'Marca al menos una cosa que te interese.'; }, focus:function(){ var i=pick.querySelector('input'); if(i) i.focus(); }},
      {el:form.nombre, msg:d.getElementById('e-name'), test:function(v){ return v? '' : 'Escribe tu nombre.'; }},
      {el:form.email, msg:d.getElementById('e-mail'), test:function(v){ return !v? 'Escribe tu email para que podamos responderte.' : /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)? '' : 'Revisa el email: debe tener este formato, ana@empresa.com.'; }}
    ];
    function check(c){
      var m=c.test(c.el? c.el.value.trim() : '');
      c.msg.textContent=m; c.msg.hidden=!m;
      if(c.el){ if(m) c.el.setAttribute('aria-invalid','true'); else c.el.removeAttribute('aria-invalid'); }
      return !m;
    }
    checks.forEach(function(c){ if(c.el) c.el.addEventListener('input',function(){ if(c.el.hasAttribute('aria-invalid')) check(c); }); });
    sel.addEventListener('change',function(){ check(checks[0]); render(); });
    pick.addEventListener('change',count);
    // Desde las páginas de sector: /?sector=nautica#contacto
    var pre=(location.search.match(/[?&]sector=([a-z0-9-]+)/)||[])[1];
    if(pre && byId[pre]){ sel.value=pre; render(); }
    else if(sel.value) render();

    function lines(){
      var x=byId[sel.value], o=[['Sector',x? x.n : '']];
      [['Por dónde empezar','empezar'],['Software','software'],['Web','web'],['Piezas','piezas']].forEach(function(g){ var v=chosen(g[1]); if(v.length) o.push([g[0],v.join(', ')]); });
      [['Nombre',form.nombre],['Empresa',form.empresa],['Email',form.email],['Teléfono',form.telefono],['Comentario',form.mensaje]].forEach(function(g){ var v=g[1].value.trim(); if(v) o.push([g[0],v]); });
      return o;
    }
    function text(o){ return 'Hola, quiero una propuesta de Favent Solutions.\n\n'+o.map(function(l){ return l[0]+': '+l[1]; }).join('\n'); }
    function ok(o){
      d.getElementById('f-sum').innerHTML=o.filter(function(l){ return /^(Sector|Por dónde|Software|Web|Piezas)/.test(l[0]); }).map(function(l){ return '<li><span>'+esc(l[0])+'</span>'+esc(l[1])+'</li>'; }).join('');
      form.hidden=true; done.hidden=false; done.focus();
    }
    function ko(o){
      var t=text(o);
      d.getElementById('f-wa').href=WA+'?text='+encodeURIComponent(t);
      d.getElementById('f-mail2').href='mailto:'+CONTACT+'?subject='+encodeURIComponent('Solicitud de propuesta — '+form.nombre.value.trim())+'&body='+encodeURIComponent(t);
      fail.hidden=false; send.disabled=false; send.removeAttribute('aria-busy');
    }
    form.addEventListener('submit',function(e){
      e.preventDefault();
      err.textContent=''; fail.hidden=true;
      var bad=null; checks.forEach(function(c){ if(!check(c) && !bad) bad=c; });
      if(bad){ err.textContent='Revisa los campos marcados. '+bad.msg.textContent; if(bad.el) bad.el.focus(); else bad.focus(); return; }
      var o=lines();
      if(form.botcheck.checked){ ok(o); return; } // un robot rellenó el campo trampa: no se envía nada
      send.disabled=true; send.setAttribute('aria-busy','true');
      var body={access_key:W3F_KEY, subject:'Solicitud de propuesta · '+byId[sel.value].n+' · '+form.nombre.value.trim(), from_name:'Web Favent Solutions',
        name:form.nombre.value.trim(), email:form.email.value.trim(), 'Página':location.href.split('#')[0]};
      o.forEach(function(l){ if(l[0]!=='Nombre' && l[0]!=='Email') body[l[0]]=l[1]; });
      fetch(W3F,{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify(body)})
        .then(function(r){ return r.json().catch(function(){ return null; }); })
        .then(function(j){ if(j && String(j.success)==='true') ok(o); else ko(o); })
        .catch(function(){ ko(o); });
    });
  }
})();
