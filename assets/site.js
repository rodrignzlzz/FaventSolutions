(function(){
  var d=document, root=d.documentElement;
  var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(reduce) root.classList.remove('js-anim'); else root.classList.add('js-anim');
  var yr=d.getElementById('yr'); if(yr) yr.textContent=new Date().getFullYear();
  var stage=d.getElementById('stage');

  /* Pieza del inicio: una placa con su QR grabado, que se puede ver en cuatro materiales.
     El QR es decorativo (patrón con esquinas de QR; no es un código real). */
  var piece=d.getElementById('piece');
  if(piece){
    var pq=piece.querySelector('.pq-qr');
    if(pq){
      var pn=25, ps=41, po='';
      var prnd=function(){ ps=(ps*9301+49297)%233280; return ps/233280; };
      var pcell=function(x,y){ po+='<rect x="'+x+'" y="'+y+'" width="1.03" height="1.03" style="--d:'+(x+y)+'"/>'; };
      var pfind=function(fx,fy){ for(var y=0;y<7;y++) for(var x=0;x<7;x++){ if(x===0||y===0||x===6||y===6||(x>1&&x<5&&y>1&&y<5)) pcell(fx+x,fy+y); } };
      for(var py=0;py<pn;py++) for(var px=0;px<pn;px++){
        if((px<8&&py<8)||(px>pn-9&&py<8)||(px<8&&py>pn-9)) continue;
        if(px>14&&px<22&&py>14&&py<22){ if(px>15&&px<21&&py>15&&py<21&&(px===16||py===16||px===20||py===20||(px===18&&py===18))) pcell(px,py); continue; }
        if(prnd()>.52) pcell(px,py);
      }
      pfind(0,0); pfind(pn-7,0); pfind(0,pn-7);
      pq.innerHTML=po;
    }
    var mbs=[].slice.call(piece.querySelectorAll('.mats button'));
    mbs.forEach(function(b){ b.addEventListener('click',function(){
      piece.setAttribute('data-mat',b.getAttribute('data-m'));
      mbs.forEach(function(o){ o.setAttribute('aria-pressed',o===b?'true':'false'); });
    }); });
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

  /* Formulario: abre un email ya escrito (la web es estática, sin servidor) */
  var CONTACT='info@favent.es';
  var form=d.getElementById('form');
  if(form){
    var err=d.getElementById('f-err'), ok=d.getElementById('f-ok');
    var checks=[
      {el:form.nombre, msg:d.getElementById('e-name'), test:function(v){ return v? '' : 'Escribe tu nombre.'; }},
      {el:form.email, msg:d.getElementById('e-mail'), test:function(v){ return !v? 'Escribe tu email para que podamos responderte.' : /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)? '' : 'Revisa el email: debe tener este formato, ana@empresa.com.'; }},
      {el:form.mensaje, msg:d.getElementById('e-msg'), test:function(v){ return v? '' : 'Cuéntanos un poco tu proyecto.'; }}
    ];
    function check(c){
      var m=c.test(c.el.value.trim());
      c.msg.textContent=m; c.msg.hidden=!m;
      if(m) c.el.setAttribute('aria-invalid','true'); else c.el.removeAttribute('aria-invalid');
      return !m;
    }
    checks.forEach(function(c){ c.el.addEventListener('input',function(){ if(c.el.hasAttribute('aria-invalid')) check(c); }); });
    form.addEventListener('submit',function(e){
      e.preventDefault();
      err.textContent=''; ok.hidden=true;
      var bad=null; checks.forEach(function(c){ if(!check(c) && !bad) bad=c; });
      if(bad){ err.textContent='Revisa los campos marcados. '+bad.msg.textContent; bad.el.focus(); return; }
      var name=form.nombre.value.trim(), mail=form.email.value.trim(), msg=form.mensaje.value.trim(), co=form.empresa.value.trim();
      var tipos=[].slice.call(form.querySelectorAll('input[name="tipo"]:checked')).map(function(i){return i.value});
      var body='Nombre: '+name+'\nEmail: '+mail+(co?'\nEmpresa: '+co:'')+(tipos.length?'\nNecesito: '+tipos.join(', '):'')+'\n\n'+msg;
      window.location.href='mailto:'+CONTACT+'?subject='+encodeURIComponent('Nuevo proyecto — '+name)+'&body='+encodeURIComponent(body);
      ok.textContent='Hemos abierto tu programa de correo con el mensaje listo. Solo tienes que enviarlo.'; ok.hidden=false;
    });
  }
})();
