/* Apparence : clair, système, sombre. Le groupe du bandeau.
   ──────────────────────────────────────────────────────────────────────
   Ce fichier est différé, avec les autres. Ce qui ne peut pas attendre la
   fin du document, poser le schéma choisi avant la première peinture, est
   dans un bloc de 190 octets en tête (head.html) : lui seul évite le saut
   de schéma, et il n'a besoin ni du bandeau ni d'un écouteur.

   La couleur d'interface du navigateur se corrige donc ici, après coup.
   Le navigateur la relit, et aucun choix n'est possible avant ce moment.

   Le choix ne touche qu'un attribut sur <html>. Toute la palette passe
   par light-dark(), donc color-scheme suffit (voir tokens.css).

   localStorage jette dans certains modes privés : chaque accès est
   enveloppé, et l'échec retombe sur le réglage système plutôt que de
   casser la page. */
(() => {
  'use strict';
  const racine = document.documentElement;
  const CLE = 'apparence';
  const ETATS = ['clair', 'systeme', 'sombre'];

  const lire = () => {
    try {
      const v = localStorage.getItem(CLE);
      return ETATS.includes(v) ? v : 'systeme';
    } catch { return 'systeme'; }
  };

  const ecrire = (v) => {
    try {
      if (v === 'systeme') localStorage.removeItem(CLE);
      else localStorage.setItem(CLE, v);
    } catch { /* mode privé : le choix ne tient que la session */ }
  };

  /* La couleur d'interface du navigateur est déclarée en double, une par
     schéma système. Un choix explicite doit donc neutraliser celle qui ne
     correspond pas, sinon la barre d'adresse du mobile reste à l'envers
     de la page. */
  const CSS = { clair: 'light', sombre: 'dark' };
  const poserTeinte = (v) => {
    for (const m of document.querySelectorAll('meta[name="theme-color"]')) {
      const s = m.dataset.schema;
      m.media = v === 'systeme' ? `(prefers-color-scheme: ${CSS[s]})`
              : v === s ? 'all' : 'not all';
    }
  };

  const poser = (v) => {
    if (v === 'systeme') racine.removeAttribute('data-apparence');
    else racine.setAttribute('data-apparence', v);
    if (document.head) poserTeinte(v);
  };

  poser(lire());

  /* Le groupe radio : une seule case dans l'ordre de tabulation, les
     flèches déplacent et choisissent. C'est le comportement natif d'un
     groupe de boutons radio, que role="radio" promet sans le fournir. */
  const brancher = () => {
    const groupe = document.querySelector('.apparence');
    if (!groupe) return;
    const boutons = [...groupe.querySelectorAll('[data-apparence-choix]')];
    if (!boutons.length) return;

    const peindre = (v) => {
      for (const b of boutons) {
        const actif = b.dataset.apparenceChoix === v;
        b.setAttribute('aria-checked', actif ? 'true' : 'false');
        b.tabIndex = actif ? 0 : -1;
      }
    };

    const choisir = (v, focus) => {
      poser(v); ecrire(v); peindre(v);
      if (focus) groupe.querySelector('[aria-checked="true"]').focus();
    };

    peindre(lire());

    groupe.addEventListener('click', (e) => {
      const b = e.target.closest('[data-apparence-choix]');
      if (b) choisir(b.dataset.apparenceChoix, false);
    });

    groupe.addEventListener('keydown', (e) => {
      const pas = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
      if (!pas) return;
      e.preventDefault();
      const i = ETATS.indexOf(lire());
      choisir(ETATS[(i + pas + ETATS.length) % ETATS.length], true);
    });
  };

  if (document.readyState === 'loading')
    document.addEventListener('DOMContentLoaded', brancher);
  else brancher();
})();
