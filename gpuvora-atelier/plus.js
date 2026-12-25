// Date du relevé, budget et historique quotidien
(()=>{const maj=window.GV_MAJ,pill=[...document.querySelectorAll('div,span')].find(e=>e.textContent.trim().toUpperCase()==='MARCHÉ EN OBSERVATION'&&!e.querySelector('div'));
if(pill&&maj){const vieux=Date.now()-new Date(maj+'T05:00:00+01:00')>36*36e5;pill.lastChild.textContent=(vieux?' ⚠ Mise à jour en retard : ':' Prix relevés le ')+new Date(maj).toLocaleDateString('fr-FR');if(vieux)pill.style.color='#ff718b'}
$('gBud').addEventListener('input',renderGuide);
const box=document.createElement('div');box.className='panel';box.style.marginTop='13px';$('history').append(box);
const jours=()=>{const p=HIST[$('hGpu').value],j=p&&$('hCond').value==='Neuf'&&window.GV_JOURS?.[p[0].toLowerCase().replace(/^(geforce|radeon) /,'')];box.hidden=!j;if(!j)return;box.innerHTML='<div class="panelhead"><h3>Mon historique quotidien</h3></div><p class="micro">Prix plancher typique du mois en cours, tel que relevé chaque jour.</p>'+Object.entries(j).sort().reverse().slice(0,60).map(([d,v])=>`<div class="move"><span>${new Date(d).toLocaleDateString('fr-FR')}</span><b>${money(v)}</b></div>`).join('')};
['hGpu','hCond'].forEach(i=>$(i).addEventListener('change',jours));$('hSearch').addEventListener('input',jours);jours()})();
