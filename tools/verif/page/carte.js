// ── Outils communs ──────────────────────────────────────────────────────
const D = JSON.parse(document.getElementById('donnees').textContent);
const $ = id => document.getElementById(id);
const esc = t => String(t ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
// Texte des fichiers : échappé d'abord, puis gras, code, liens https et limites entre crochets.
const riche = t => esc(t)
  .replace(/\[([^\]]+)\]\((https:\/\/[^\s)]+)\)/g, '<a href="$2">$1</a>')
  .replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/`([^`]+)`/g, '<code>$1</code>')
  .replace(/\[[^\]<>]+\]/g, '<span class="lim">$&</span>');
const phrase = t => riche(t && t[0].toUpperCase() + t.slice(1));   // un champ commence en minuscule, une ligne en majuscule
const calme = matchMedia('(prefers-reduced-motion: reduce)').matches;
const large = matchMedia('(min-width: 1000px)');   // écran d'ordinateur : la mise en page de référence
const CLASSE = {'existe': 'existe', 'à moitié': 'moitie', 'manque': 'manque'};

// ── Dessins des acteurs, dans une boîte de 64 centrée sur 0 ─────────────
const DESSIN = {
  plante: `<path d="M-3 30Q0 8-1-6L4-6Q4 10 6 30z" fill="#7a4a2a"/><path d="M-26-4C-34-18-18-32-8-26C0-38 20-32 20-20C32-14 26 4 12 2C4 10-20 8-26-4z" fill="#4f8a35"/><path d="M-20-10C-22-20-12-26-6-21C0-29 10-27 13-20C2-22-10-18-20-10z" fill="#83b857"/><g fill="#d8472f"><circle cx="-12" cy="-4" r="3.6"/><circle cx="8" cy="-8" r="3.6"/><circle cx="16" cy="-3" r="3.6"/></g>`,
  racines: `<g fill="none" stroke="#e7b98c" stroke-linecap="round"><path stroke-width="7" d="M0-30Q2-14-1 0"/><path stroke-width="4.5" d="M-1-4Q-10 8-8 28M-1-4Q10 6 14 26M0-16Q-16-10-24 8M1-18Q18-14 26 2"/><path stroke-width="2.2" d="M-16-7Q-26-8-30-2M-24 8L-28 20M-8 12L-18 24M12 14L24 20M20-9Q28-12 31-8M6 6L4 28"/></g>`,
  champignon: `<path d="M-6-2Q-3 14-7 27Q0 31 8 27Q4 12 6-2z" fill="#e8d3f2"/><path d="M-28 0C-26-22-10-30 0-30S26-22 28 0Q14 7 0 6T-28 0z" fill="#a565d6"/><path d="M-21-6C-18-19-8-25 0-25C-8-20-13-14-14-5z" fill="#d3a5f2"/><path d="M-7 27Q-18 27-26 32M0 29V33M8 27Q18 28 27 33" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round"/>`,
  terre: `<path d="M-30 14Q-28-4-12-6Q-4-24 12-18Q28-14 27 2Q34 18 18 24Q-6 32-24 25Q-31 22-30 14z" fill="#b5683c"/><path d="M-12-6Q-4-24 12-18Q4-12 3-2Q-8 2-12-6z" fill="#dc9560"/><g fill="#ffe08a"><circle cx="-14" cy="12" r="3.5"/><circle cx="4" cy="16" r="3"/><circle cx="17" cy="4" r="3.5"/></g><circle cx="-3" cy="5" r="3" fill="#fff"/>`,
  eau: `<path d="M0-30C10-14 22-3 22 10A22 21 0 0 1-22 10C-22-3-10-14 0-30z" fill="#4fa9cf"/><path d="M-13 10A13 13 0 0 0-1 23" stroke="#d9f3fb" stroke-width="4.5" fill="none" stroke-linecap="round"/>`,
  bois: `<path d="M-26-4L18-15Q29-12 28 0Q28 10 21 13L-22 23z" fill="#8a5a36"/><path d="M-12-2L14-8M-10 12L16 5" stroke="#5f3a20" stroke-width="2.5" stroke-linecap="round"/><ellipse cx="-24" cy="9.500" rx="8" ry="14" fill="#e3b98a"/><ellipse cx="-24" cy="9.500" rx="4" ry="7" fill="none" stroke="#9c6a40" stroke-width="2"/><path d="M4-12Q5-24 16-22Q24-18 18-15z" fill="#d98b3a"/>`,
  animal: `<path d="M20 14Q34 14 32 2" fill="none" stroke="#d9a98f" stroke-width="3" stroke-linecap="round"/><path d="M-31 12Q-24-6-8-9Q18-16 24 8Q24 21 12 21H-20Q-30 20-31 12z" fill="#a97b58"/><circle cx="-11" cy="-8" r="6.5" fill="#d9a98f"/><circle cx="-20" cy="5" r="2.500" fill="#1c110b"/><circle cx="-31" cy="12" r="2.500" fill="#f0b8ac"/><path d="M-14 21v4M10 21v4" stroke="#d9a98f" stroke-width="4" stroke-linecap="round"/>`,
  objet: `<path d="M-26 20L-22-8Q-10-24 8-20Q26-14 27 8L22 22z" fill="#a39a92"/><path d="M-22-8Q-10-24 8-20L0-4z" fill="#d0c8c0"/>`,
};

// ── La carte : une coupe du terrain, redessinée à la largeur réelle ─────
const ETAGES = ['air', 'surface', 'sol', 'fond'];
const TEINTE = {air: '--ciel', surface: '--ciel', sol: '--argile', fond: '--nuit'};
const {acteurs, flux} = D.carte;
let choisi = (acteurs.find(a => a.nom === 'Racines') || acteurs[0])?.nom;

const enDeux = nom => {               // une étiquette longue passe sur deux lignes
  if (nom.length < 14 || !nom.includes(' ')) return [nom];
  const coupes = [...nom.matchAll(/ /g)].map(m => m.index);
  const c = coupes.reduce((a, b) => Math.abs(b - nom.length / 2) < Math.abs(a - nom.length / 2) ? b : a);
  return [nom.slice(0, c), nom.slice(c + 1)];
};

function placer(W, dispo) {
  const rangs = [], lieu = {};
  for (const e of ETAGES) {
    const ici = acteurs.filter(a => a['Étage'] === e);
    const parRang = Math.max(1, Math.min(Math.floor(W / 112), large.matches ? 7 : 5));
    for (let i = 0; i < ici.length; i += parRang) rangs.push([e, ici.slice(i, i + parRang)]);
  }
  // Grand écran : la coupe remplit la hauteur libre, et les dessins grossissent avec elle.
  const H = Math.max(126, Math.min(290, dispo / rangs.length)), k = Math.min(H / 126, W < 640 ? 1 : 1.8);
  rangs.forEach(([, ici], r) => ici.forEach((a, i) => {
    lieu[a.nom] = {x: W * (i + .5) / ici.length, y: r * H + 46 * k + (ici.length > 1 && i % 2 ? 12 : 0), e: a['Étage']};
  }));
  return {H, k, rangs, lieu};
}

function dessiner() {
  const svg = $('dessin'), W = svg.clientWidth;
  if (!W || !acteurs.length) return;
  const scene = document.querySelector('.scene'), dispo = large.matches ? scene.clientHeight - scene.firstElementChild.offsetHeight - 10 : 0;
  const {H, k: gros, rangs, lieu} = placer(W, dispo), haut = rangs.length * H + 8;
  svg.setAttribute('viewBox', `0 0 ${W} ${haut}`);
  svg.style.height = haut + 'px';
  const vague = (y, a) => `M0 ${y}Q${W * .25} ${y - a} ${W * .5} ${y}T${W} ${y}V${haut}H0z`;
  let fond = '';
  rangs.forEach(([e], r) => {
    if (r && rangs[r - 1][0] === e) return;
    if (e === 'surface') fond += `<path d="${vague(r * H + 66 * gros, 7)}" fill="var(--herbe)"/><path d="${vague(r * H + 75 * gros, 7)}" fill="var(--humus)"/>`;
    else if (e !== 'air') fond += `<path d="${vague(r * H + 2, 9)}" fill="var(${TEINTE[e]})"/>`;
  });
  // Cailloux et filaments : places fixes, pour que deux versions de la page se ressemblent.
  for (let i = 0; i < 26; i++) {
    const x = (i * 137.5) % W, y = 112 + (i * 71) % Math.max(1, haut - 120);
    if (rangs[Math.min(rangs.length - 1, Math.floor(y / H))][0] !== 'air')
      fond += `<ellipse cx="${x}" cy="${y}" rx="${3 + i % 4}" ry="${2 + i % 3}" fill="#fff" opacity=".1"/>`;
  }
  const lies = new Set([choisi]);
  const fils = flux.map((f, i) => {
    const a = lieu[f.de], b = lieu[f.vers], dx = b.x - a.x, dy = b.y - a.y, l = Math.hypot(dx, dy) || 1;
    const bosse = 16 + l * .1, vif = f.de === choisi || f.vers === choisi, k = 33 * gros / l;
    if (vif) lies.add(f.de).add(f.vers);
    const cx = (a.x + b.x) / 2 - dy / l * bosse, cy = (a.y + b.y) / 2 + dx / l * bosse;
    const d = `M${a.x + dx * k} ${a.y + dy * k}Q${cx} ${cy} ${b.x - dx * k} ${b.y - dy * k}`;
    const sens = f.de === choisi ? 'donne' : 'recoit';
    // Une goutte suit le fil : elle montre le sens de l'échange.
    const goutte = !vif ? '' : calme
      ? `<circle cx="${b.x - dx * k}" cy="${b.y - dy * k}" r="5" fill="#fff"/>`
      : `<circle r="5" fill="#fff"><animateMotion dur="2.4s" repeatCount="indefinite" path="${d}"/></circle>`;
    return [vif, `<path class="fil ${CLASSE[f.etat]} ${vif ? 'vif ' + sens : ''}" d="${d}"/>${goutte}`];
  }).sort((a, b) => a[0] - b[0]).map(x => x[1]).join('');
  const noeuds = acteurs.map(a => {
    const p = lieu[a.nom], mots = enDeux(a.nom);
    return `<g class="acteur ${lies.has(a.nom) ? '' : 'loin'}" role="button" tabindex="0" data-nom="${esc(a.nom)}"
      aria-label="${esc(a.nom)}" aria-pressed="${a.nom === choisi}" transform="translate(${p.x} ${p.y})">
      <g transform="scale(${gros})"><rect x="-50" y="-40" width="100" height="112" fill="transparent"/><circle class="halo" r="38"/>
      ${DESSIN[a.Dessin]}</g>${mots.map((m, i) => `<text class="${p.e}" y="${38 * gros + 15 + i * 16}">${esc(m)}</text>`).join('')}</g>`;
  }).join('');
  svg.innerHTML = fond + fils + noeuds;
}

function ficher() {
  const a = acteurs.find(x => x.nom === choisi);
  if (!a) { $('fiche').innerHTML = '<p class="vide">La carte n\'est pas encore dessinée.</p>'; return; }
  const liste = (titre, fx, autre) => `<div><h3>${titre}</h3>${fx.length ? `<ul class="flux">${fx.map(f =>
    `<li><button type="button" data-nom="${esc(f[autre])}"><svg viewBox="0 0 30 12" aria-hidden="true"><path class="${CLASSE[f.etat]}" d="M2 6H28"/></svg>
    <span><b>${esc(f[autre])}</b><br>${riche(f.quoi)}${f.etat === 'existe' ? '' : `<br><span class="petit">${f.etat === 'manque' ? 'manque dans le jeu' : 'à moitié fait'}</span>`}</span></button></li>`).join('')}</ul>`
    : '<p class="petit">Rien sur cette carte.</p>'}</div>`;
  $('fiche').innerHTML = `<div><h2>${esc(a.nom)}</h2><p>${phrase(a.Nature)}</p></div>
    ${liste('Donne à', flux.filter(f => f.de === choisi), 'vers')}
    ${liste('Reçoit de', flux.filter(f => f.vers === choisi), 'de')}
    <div class="constat"><div><h3>Existe dans le jeu</h3><p>${phrase(a.Existe)}</p></div>
    <div><h3>Manque</h3><p>${phrase(a.Manque)}</p></div></div>
    ${D.note ? `<p class="petit">${riche(D.note)}</p>` : ''}`;
}

function choisir(nom, clavier) {
  choisi = nom; dessiner(); ficher();
  if (clavier) document.querySelector(`.acteur[aria-pressed=true]`)?.focus();
}
$('dessin').addEventListener('click', e => { const g = e.target.closest('.acteur'); if (g) choisir(g.dataset.nom); });
$('dessin').addEventListener('keydown', e => {
  const g = e.target.closest('.acteur');
  if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); choisir(g.dataset.nom, true); }
});
$('fiche').addEventListener('click', e => {
  const b = e.target.closest('button[data-nom]');
  if (b) { choisir(b.dataset.nom); scrollTo({top: 0, behavior: calme ? 'auto' : 'smooth'}); }
});
ficher();
const veille = new ResizeObserver(dessiner);
veille.observe(document.querySelector('.scene'));
addEventListener('resize', dessiner);      // la hauteur de la fenêtre compte aussi
