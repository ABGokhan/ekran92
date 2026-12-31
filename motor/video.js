/* Video çekimi: render.py bu dosyayı şablona ekler ve saati kare kare kendisi ilerletir. */
window.__log=window.__log||[];
const ay=window.__ayar;
const vAc=t=>{sign(384,150,1.25,RED);const y=360+(1-ease(t/.5))*230;put('HABER',384,y,150,t>1?RED:'#e9e6da','center');x.globalAlpha=cl((t-.9)/.25);put(D.tarih.toLocaleUpperCase('tr'),384,450,52,CREAM,'center');x.globalAlpha=1};
const vSon=t=>{sign(384,150,1.15,RED,0);put(D.kapanis.baslik,384,330,96,CREAM,'center');x.globalAlpha=cl((t-.8)/.4);put(D.soru,384,430,40,RED,'center',680);x.globalAlpha=1};
window.__kur=()=>{const sec=ay.haberler.map(s=>D.haberler.find(h=>h.slug===s));sec.forEach(h=>{pan(h);if(h.gorsel)gor(h.gorsel)});scenes.splice(0,scenes.length,{a:()=>0},{a:vAc},...sec.map(sahne),{a:vSon});on=true};
window.__cut=(i,h,sf,du)=>{ox.clearRect(0,0,W,H);ox.drawImage(buf,0,0);cur=i;half=h;soft=sf;dur=du;sw=clock();t0=sw+(sf?0:.5)};
const J=(w,s)=>`${w} ${s}px Jost`,R1=mk(1080,1920),R2=mk(1080,1080);
const tv=(s,y,t)=>{s.fillStyle='#17171c';s.beginPath();s.roundRect(26,y-34,1028,838,46);s.fill();s.fillStyle='#34343d';s.fillRect(70,y-34,940,4);
 s.save();s.beginPath();s.roundRect(60,y,960,720,34);s.clip();s.drawImage(cv,60,y,960,720);s.fillStyle='#0003';for(let i=0;i<720;i+=4)s.fillRect(60,y+i+2,960,2);const g=s.createRadialGradient(540,y+360,380,540,y+360,640);g.addColorStop(0,'#0000');g.addColorStop(1,'#000b');s.fillStyle=g;s.fillRect(60,y,960,720);s.restore();
 s.fillStyle='#08080b';s.beginPath();s.roundRect(80,y+744,300,34,8);s.fill();s.fillStyle='#e9e6da';s.font=J(700,26);s.textAlign='left';s.fillText('EKRAN 92',400,y+771);s.fillStyle=Math.floor(t*2)%2?'#ff3a20':'#7a1208';s.beginPath();s.arc(975,y+761,11,0,TAU);s.fill()};
const alt=(q,cap,mw,base,fs)=>{q.font=J(700,fs);q.fillStyle=ay.yazi;q.textAlign='center';const tw=q.measureText(cap).width,nl=Math.max(1,Math.ceil(tw/mw));let ls;for(let lim=tw/nl;;lim+=15){ls=[''];for(const w of cap.split(' ')){const n=(ls.at(-1)+' '+w).trim();if(q.measureText(n).width>lim+1&&ls.at(-1))ls.push(w);else ls[ls.length-1]=n}if(ls.length<=nl||!(lim<=mw))break}if(ls.length>1&&base<1100)base-=26;ls.forEach((l,i)=>q.fillText(l,540,base+i*fs*1.15))};
const ust=(q,l,y,fs)=>{q.fillStyle=ay.yazi;q.textAlign='center';do q.font=J(700,fs);while(q.measureText(l).width>1000&&(fs-=2)>20);q.fillText(l,540,y)};
window.__kare=(cap,t,kapak)=>{frame();
 const a=R1.getContext('2d'),b=R2.getContext('2d');
 a.fillStyle=b.fillStyle=ay.zemin;a.fillRect(0,0,1080,1920);b.fillRect(0,0,1080,1080);
 ust(a,ay.ust[0],345,82);ust(a,ay.ust[1],440,82);tv(a,560,t);alt(a,cap,900,1455,52);if(kapak)return[R1.toDataURL('image/jpeg',.92)];
 ust(b,ay.ust.join(' '),70,46);tv(b,135,t);alt(b,cap,980,1010,38);
 return[R1.toDataURL('image/jpeg',.9),R2.toDataURL('image/jpeg',.9)]};
/* kapak: parazitsiz, renkli tek kare */
window.__kapak=(i,cap)=>{__cut(i,0,1,9);t0=clock()-9;bw=burst=tear=0;nextBw=nextB=nextT=1e9;return __kare(cap,0,true)};
/* Instagram gönderisi: 1080x1350, parazitsiz tek kare. i=0 tanıtım ekranı */
window.__gonderi=(i,yari,cap)=>{const R=mk(1080,1350),q=R.getContext('2d');if(i){__cut(i,yari,1,9);t0=clock()-(yari?4:9)}on=!!i;bw=burst=tear=0;nextBw=nextB=nextT=1e9;frame();on=true;
 q.fillStyle=ay.zemin;q.fillRect(0,0,1080,1350);ust(q,ay.ust[0],96,68);ust(q,ay.ust[1],172,68);tv(q,250,0);alt(q,cap,940,1126,42);return R.toDataURL('image/jpeg',.93)};
