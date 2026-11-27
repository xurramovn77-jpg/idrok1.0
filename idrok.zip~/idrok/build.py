import re
s=open('/mnt/user-data/uploads/IDROK___Dasturlash_akademiyasi.html',encoding='utf8').read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:60],s.count(old))
    s=s.replace(old,new)
# A) haqiqiy serverga avval murojaat, bo'lmasa mahalliy zaxira
rep('''if ((typeof t=="string"?t:t?.url)==="actions"''','''if ((typeof t=="string"?t:t?.url)==="actions"''',0) if False else None
m=re.search(r'window\.fetch=\(async\(t,a\)=>\{if\(\(typeof t=="string"\?t:t\?\.url\)==="actions"&&a\?\.method==="POST"\)try\{',s)
assert m, 'fetch shim topilmadi'
s=s[:m.end()]+'''try{let _r=await gw(t,a);if(_r.ok&&(_r.headers.get("content-type")||"").includes("json"))return _r}catch(_e){}'''+s[m.end():]
# B) Google orqali tasdiqlangan kirish (email qo'lda yozilmaydi)
old='async function n9(){let n=Um.trim().toLowerCase();'
rep(old,'async function n9(){let n=(window.__gEmail||"").toLowerCase();if(!n){window.__n9=n9;window.__gStart(Kl);return}window.__gEmail="";')
inject='''<style id="idrok-patch">
@media(min-width:1024px){
#home .hero-compact{grid-template-columns:minmax(0,1fr) 560px!important;align-items:start!important}
#home .hero-compact>aside{grid-column:2!important;grid-row:1!important;align-self:start!important}
#home .hero-compact h1{font-size:clamp(36px,4.2vw,56px)!important}
#home .hero-stage{position:relative!important;height:590px!important;max-width:560px!important;margin:0 0 0 auto!important;padding:0!important}
#home .hero-stage .hero-stage-inner{position:relative!important;display:block!important;height:100%!important;margin:0!important;padding:0!important}
#home .hero-stage .sticker-grid,#home .hero-stage .hero-cards{position:absolute!important;inset:0!important;display:block!important;width:100%!important;max-width:none!important;height:100%!important;margin:0!important;padding:0!important;pointer-events:none!important}
#home .hero-stage .sticker-grid>[data-sticker],#home .hero-stage .hero-cards>[data-sticker]{position:absolute!important;margin:0!important;translate:0 0!important;pointer-events:auto!important;right:auto!important;bottom:auto!important}
#home .hero-stage .sticker-grid>[data-sticker=js]{left:14px!important;top:12px!important}
#home .hero-stage .sticker-grid>[data-sticker=python]{left:46px!important;top:72px!important}
#home .hero-stage .sticker-grid>[data-sticker=html]{left:6px!important;top:128px!important}
#home .hero-stage .sticker-grid>[data-sticker=css]{left:30px!important;top:430px!important}
#home .hero-stage .sticker-grid>[data-sticker=node]{left:492px!important;top:120px!important}
#home .hero-stage .sticker-grid>[data-sticker=git]{left:500px!important;top:330px!important}
#home .hero-stage .hero-cards>[data-sticker]{width:258px!important;max-width:258px!important;transform:none!important}
#home .hero-stage .hero-cards>[data-sticker=card-live]{left:220px!important;top:10px!important}
#home .hero-stage .hero-cards>[data-sticker=card-cert]{left:70px!important;top:215px!important}
#home .hero-stage .hero-cards>[data-sticker=card-growth]{left:230px!important;top:380px!important}
#home .hero-stage .sticker-grid>[data-sticker=js] .modern-toolbar,#home .hero-stage .sticker-grid>[data-sticker=python] .modern-toolbar,#home .hero-stage .sticker-grid>[data-sticker=html] .modern-toolbar,#home .hero-stage .sticker-grid>[data-sticker=css] .modern-toolbar{left:0!important;right:auto!important;margin-left:0!important}
#home .hero-stage .sticker-grid>[data-sticker=node] .modern-toolbar,#home .hero-stage .sticker-grid>[data-sticker=git] .modern-toolbar{left:auto!important;right:0!important;margin-left:0!important}
}
.hero-compact h1{font-size:clamp(40px,5.4vw,64px)!important;line-height:1.06!important}
.hero-compact p{font-size:clamp(18px,1.7vw,22px)!important}
.hero-compact .hero-stats{max-width:560px!important;gap:10px!important}
.hero-compact .hero-stats p:first-child{font-size:clamp(24px,2.4vw,30px)!important}
.hero-compact .hero-stats p:last-child{font-size:clamp(13px,1.2vw,16px)!important}
.hero-compact span.inline-flex{font-size:16px!important;padding:8px 14px!important}
.hero-compact button{font-size:18px!important;padding:16px 28px!important}
.salom-panel h2{font-size:clamp(28px,3vw,38px)!important}
#g-ov{position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.7);display:grid;place-items:center}
#g-ov div{background:#0f172a;color:#fff;padding:28px;border-radius:20px;text-align:center;font:600 16px sans-serif;min-width:300px}
#g-ov button{margin-top:14px;background:#334155;color:#fff;border:0;padding:8px 18px;border-radius:99px;cursor:pointer}
</style>
<script>
window.__gStart=async function(err){
  try{
    const cfg=await (await fetch('/config')).json();
    if(!cfg.googleClientId){err('Google kirish sozlanmagan: serverda GOOGLE_CLIENT_ID kerak.');return}
    if(!window.google){await new Promise((ok,no)=>{const x=document.createElement('script');x.src='https://accounts.google.com/gsi/client';x.onload=ok;x.onerror=no;document.head.appendChild(x)})}
    const ov=document.createElement('div');ov.id='g-ov';ov.innerHTML='<div>Google hisobingiz bilan kiring<br><br><span id="g-btn"></span><br><button>Bekor</button></div>';
    ov.querySelector('button').onclick=()=>ov.remove();document.body.appendChild(ov);
    google.accounts.id.initialize({client_id:cfg.googleClientId,callback:async r=>{
      ov.remove();
      const j=await (await fetch('/auth/google',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({credential:r.credential})})).json();
      if(j.error){err('Google tekshiruvi muvaffaqiyatsiz: '+j.error);return}
      window.__gEmail=j.data.email;window.__n9&&window.__n9()}});
    google.accounts.id.renderButton(ov.querySelector('#g-btn'),{theme:'filled_blue',size:'large',text:'signin_with',locale:'uz'});
  }catch(e){err('Google kirishda xatolik \\u2014 internetni tekshiring.')}
};
</script>
'''
rep('CSS saytga ko\\u2018rinish, shakl va tartib beradi,','CSS saytga chiroyli ko\\u2018rinish, zamonaviy shakl va qulay tartib beradi,')

# C) Premium: pullik narx o'rniga "Bepul"; D) Admin berish tugmasi (faqat ega)
rep('[Vr,_l]=(0,g.useState)(!1)','[Vr,_l]=(0,g.useState)(!1),_pm=(window.__prem=Vr)')
rep('children:t.price})','children:window.__prem?"Bepul \\u2022 Premium":t.price})',2)
rep('children:F.price})','children:window.__prem?"Bepul \\u2022 Premium":F.price})')
rep('children:n.premium?"Premiumni olish":"Premium berish"})','children:n.premium?"Premiumni olish":"Premium berish"}),lg&&(0,o.jsx)("button",{onClick:async()=>{await Rw(n);qt("Saqlandi \\u2713")},className:"px-3 py-2 rounded-full bg-violet-300 text-slate-900 text-[12px] font-bold",children:Tl[n.id]?"Adminlikni olish":"Admin berish"})')
i=s.index('</head>')
s=s[:i]+inject+s[i:]
open('public/index.html','w',encoding='utf8').write(s)
print('ok',len(s))
