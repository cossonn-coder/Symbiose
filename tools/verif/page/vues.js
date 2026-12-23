// ── Thèmes : un écran par thème sur ordinateur, des diapositives sur téléphone ──
const corps = ps => ps.map((p, i) => {
  if (!p.puce) return `<p>${riche(p.texte)}</p>`;
  return `${ps[i - 1]?.puce ? '' : '<ul>'}<li>${riche(p.texte)}</li>${ps[i + 1]?.puce ? '' : '</ul>'}`;
}).join('');
const diapos = D.themes.flatMap((t, n) => [
  {n, html: `<h2>${esc(t.nom)}</h2>${corps(t.bref)}`, une: true},
  ...t.vues.map(v => ({n, html: `<p class="theme">${esc(t.nom)}</p><h2>${esc(v.titre)}</h2>${corps(v.corps)}`})),
]);
const piste = $('diapos');
piste.innerHTML = D.themes.map((_, n) => `<div class="paquet t${n % 4}">${diapos.filter(d => d.n === n).map(d =>
  `<article class="diapo t${n % 4} ${d.une ? 'une' : ''}">${d.html}</article>`).join('')}</div>`).join('')
  || '<p class="bande">Aucun thème écrit pour l\'instant.</p>';
$('sommaire').innerHTML = D.themes.map((t, n) => `<button type="button" data-n="${n}">${esc(t.nom)}</button>`).join('');
let rang = 0, theme = 0;
const marquer = n => {
  theme = n;
  [...piste.querySelectorAll('.paquet')].forEach((p, i) => p.classList.toggle('ici', i === n));
  for (const b of $('sommaire').children) {
    const ici = +b.dataset.n === n;
    if (ici && !large.matches && !b.hasAttribute('aria-current')) $('sommaire').scrollLeft = b.offsetLeft - 60;
    b.toggleAttribute('aria-current', ici);
  }
};
const situer = () => {
  if (!diapos.length || !piste.clientWidth) return;
  if (large.matches) return marquer(theme);
  rang = Math.round(piste.scrollLeft / piste.clientWidth);
  $('rang').textContent = `${rang + 1} sur ${diapos.length}`;
  $('avant').disabled = rang === 0;
  $('apres').disabled = rang === diapos.length - 1;
  marquer(diapos[rang].n);
};
const ouvrir = n => {
  if (!large.matches) return aller(diapos.findIndex(d => d.n === n));
  marquer(Math.max(0, Math.min(D.themes.length - 1, n)));
  scrollTo(0, 0);
};
const aller = r => piste.scrollTo({left: Math.max(0, Math.min(diapos.length - 1, r)) * piste.clientWidth});
piste.addEventListener('scroll', situer, {passive: true});
$('avant').addEventListener('click', () => aller(rang - 1));
$('apres').addEventListener('click', () => aller(rang + 1));
$('sommaire').addEventListener('click', e => {
  const b = e.target.closest('button');
  if (b) ouvrir(+b.dataset.n);
});
addEventListener('keydown', e => {
  if ($('v-themes').hidden || !/^Arrow(Left|Right)$/.test(e.key)) return;
  e.preventDefault();
  const pas = e.key === 'ArrowRight' ? 1 : -1;
  large.matches ? ouvrir(theme + pas) : aller(rang + pas);
});

// ── Décisions ───────────────────────────────────────────────────────────
const jour = d => { const [a, m, j] = d.split('-').map(Number); return new Date(a, m - 1, j).toLocaleDateString('fr-FR', {day: 'numeric', month: 'long', year: 'numeric'}); };
const dates = t => esc(t).replace(/\d{4}-\d\d-\d\d/g, jour);
const aPrendre = D.decisions.filter(d => d['État'] === 'à prendre'), prises = D.decisions.filter(d => d['État'] !== 'à prendre');
$('v-decisions').innerHTML = `<div class="bande attente"><h1>${aPrendre.length ? `${aPrendre.length} à prendre` : 'Rien à trancher'}</h1>
  <p class="petit">${aPrendre.length ? 'Réponds dans la conversation, avec le numéro.' : 'Toutes les questions posées ont leur réponse.'}</p>
  ${aPrendre.map(d => `<article class="question"><p class="petit">${esc(d.id)}, ${esc(d.theme)}</p><h2>${riche(d.phrase)}</h2>
    ${['Pourquoi', 'Options', 'Conseil'].filter(c => d[c]).map(c => `<p><b>${c}</b> : ${riche(d[c])}</p>`).join('')}</article>`).join('')}</div>
  <div class="bande"><h2>${prises.length} prise${prises.length > 1 ? 's' : ''}</h2>
  ${D.themes.map(t => [t.nom, prises.filter(d => d.theme === t.nom)]).filter(([, l]) => l.length).map(([nom, l]) => `<section class="groupe">
    <h2>${esc(nom)}</h2><div class="prises">${l.map(d => `<article class="prise"><h3>${riche(d.phrase)}</h3>${d.Pourquoi ? `<p>${phrase(d.Pourquoi)}</p>` : ''}
    <p class="petit">${esc(d.id)}, ${dates(d['État'])}</p></article>`).join('')}</div></section>`).join('')}</div>`;

// ── Suivi : cas d'usage → exigences → verdicts ──────────────────────────
const SIGNE = {'passe': 'M4 12l5 6L20 6', 'échoue': 'M6 6l12 12M18 6L6 18', 'à jouer par le joueur': 'M8 5l11 7-11 7z',
  'non observable': 'M4 12h16', 'à tester': 'M12 4a8 8 0 1 0 .1 0z'};
const MOT = {'passe': 'Tenue', 'échoue': 'Pas tenue', 'à jouer par le joueur': 'À toi de jouer', 'non observable': 'Pas mesurable pour l\'instant', 'à tester': 'À tester'};
const ton = e => ({'passe': 'passe', 'échoue': 'echoue'})[e] || '';
const mesurer = m => !m ? '' : `<p><b>${m.base ? 'Avant le code' : 'Dernière mesure'}</b>, le ${dates(m.date)} : ${riche(m.verdict)}${m.mesure ? `, ${riche(m.mesure)}` : ''}${m.graines ? ` <span class="petit">graines ${esc(m.graines)}</span>` : ''}</p>`;
const exiger = e => { const etat = e.champs['État']; return `<details><summary><svg viewBox="0 0 24 24" class="${ton(etat)}" aria-hidden="true"><path d="${SIGNE[etat] || SIGNE['à tester']}"/></svg>
  <span><span class="etat ${ton(etat)}">${esc(MOT[etat] || etat)}</span>${riche(e.phrase)}</span></summary>
  <div class="detail">${mesurer(e.mesure)}<p><b>Il faut</b> : ${riche(e.champs.Seuil)}</p><p><b>On regarde</b> : ${riche(e.champs.Observer)}</p>
  <p class="petit">${esc(e.id)}, ${esc(e.champs.Genre)}, ${riche(e.champs.Sprint)}</p></div></details>`; };
const ETAPES = ['Cadrer', 'Concevoir', 'Dérouler', 'Recette'];
const tenues = D.exigences.filter(e => e.champs['État'] === 'passe').length, regles = D.exigences.filter(e => !e.sert.length);
$('v-suivi').innerHTML = `<div class="bande avance"><h1>${D.exigences.length ? `${tenues} sur ${D.exigences.length} exigences tenues` : 'Exigences à écrire'}</h1>
  ${D.exigences.length ? `<div class="jauge" aria-hidden="true">${[...D.exigences].sort((a, b) => (ton(b.champs['État']) > ton(a.champs['État'])) - (ton(b.champs['État']) < ton(a.champs['État']))).map(e => `<i style="flex:1" class="${ton(e.champs['État'])}"></i>`).join('')}</div>` : ''}
  <ol class="chemin" style="list-style:none;padding:0">${ETAPES.map((n, i) => `<li ${i + 1 === D.etape ? 'aria-current="step"' : i + 1 < D.etape ? 'class="fait"' : ''}>${n}</li>`).join('')}</ol>
  ${D.sprints.length ? `<h3>Sprints, dans l'ordre</h3><ul class="sprints">${D.sprints.map(s => `<li><code>${esc(s.titre)}</code><b>${esc(s.etat)}</b></li>`).join('')}</ul>` : ''}
  <h3>Où on en est</h3><div class="suite">${corps(D.reprise) || '<p>Rien de noté.</p>'}</div>
  ${D.accords ? `<p class="petit" style="margin-top:12px">Accords : ${dates(D.accords)}</p>` : ''}</div>
  <div class="bande">${D.cas.map(c => `<article class="cas"><h2>${riche(c.phrase)}</h2><dl>
    ${['Situation', 'Le joueur fait', 'Le joueur voit'].map(k => `<div><dt>${k}</dt><dd>${phrase(c.champs[k])}</dd></div>`).join('')}</dl>
    <div class="exigences">${D.exigences.filter(e => e.sert.includes(c.id)).map(exiger).join('')}</div></article>`).join('') || '<p class="vide">Les cas d\'usage ne sont pas encore écrits.</p>'}
  ${regles.length ? `<article class="cas"><h2 style="margin-bottom:12px">Règles du projet</h2><div class="exigences">${regles.map(exiger).join('')}</div></article>` : ''}
  ${D.note ? `<p class="petit" style="margin-top:18px">${riche(D.note)}</p>` : ''}</div>`;

// ── Passer d'une vue à l'autre ──────────────────────────────────────────
const VUES = ['carte', 'themes', 'decisions', 'suivi'];
const montrer = () => {
  const vue = VUES.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'carte';
  for (const v of VUES) $('v-' + v).hidden = v !== vue;
  for (const a of $('onglets').children) a.hash === '#' + vue ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current');
  scrollTo(0, 0);
  if (vue === 'themes') situer();
  if (vue === 'carte') dessiner();
};
addEventListener('hashchange', montrer);
addEventListener('resize', () => { if (!$('v-themes').hidden) situer(); });
large.addEventListener('change', () => { if (!$('v-themes').hidden) ouvrir(theme); });
montrer();
