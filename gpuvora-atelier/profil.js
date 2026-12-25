// Profil local : un pseudo gardé dans ce navigateur, sans mot de passe
(()=>{let nom='',suite=null;try{nom=localStorage.getItem('gv-pseudo')||''}catch(e){}
const badge=[...document.querySelectorAll('.main div,.main span,.main button')].find(e=>e.textContent.trim()==='GV'&&!e.children.length);
const d=document.createElement('dialog');d.style.cssText='width:min(380px,90vw);background:#0b1421;color:#edf5ff;border:1px solid #50e6f4;border-radius:18px;padding:28px;text-align:center';document.body.append(d);
function afficher(){if(badge){badge.textContent=nom?[...nom].slice(0,2).join('').toUpperCase():'GV';badge.title=nom?'Profil : '+nom:'Créer un profil';badge.style.cursor='pointer'}}
function ouvrir(){d.innerHTML='<img src="logo.svg" alt="" width="64" height="64"><h2 style="margin:12px 0 4px">Connexion à GPUVORA</h2><p style="font-size:13px;color:#9fb0c6">Entrez votre pseudo pour accéder à la carte. Il reste dans ce navigateur, sans mot de passe.</p><input class="search" maxlength="24" placeholder="Votre pseudo" style="width:100%;box-sizing:border-box;margin:8px 0"><button class="primary" id="pOk" style="width:100%">Me connecter</button><button class="secondary" id="pNon" style="width:100%;margin-top:8px"></button>';
const i=d.querySelector('input');i.value=nom;d.querySelector('#pNon').textContent=nom?'Se déconnecter':'Annuler';
const garder=v=>{if(!v)suite=null;nom=v;try{v?localStorage.setItem('gv-pseudo',v):localStorage.removeItem('gv-pseudo');localStorage.setItem('gv-vu','1')}catch(e){}afficher();d.close();const f=suite;suite=null;if(v&&f)f()};
d.querySelector('#pOk').onclick=()=>{const v=i.value.trim();v?garder(v):i.focus()};i.onkeydown=e=>{if(e.key==='Enter')d.querySelector('#pOk').click()};d.querySelector('#pNon').onclick=()=>garder('');d.showModal()}
if(badge)badge.onclick=()=>{suite=null;ouvrir()};afficher();
document.getElementById('gpuGrid').addEventListener('click',e=>{const a=e.target.closest('article');if(!a)return;
const cible=e.target.closest('a,button'),fiche=()=>{const i=ALL.findIndex(c=>c[0].toLowerCase()===(a.dataset.name||"").toLowerCase());if(i>=0)openCard(i)};
if(nom){if(!cible)fiche();return}
e.preventDefault();e.stopPropagation();suite=cible?()=>cible.click():fiche;ouvrir()},true)})();
