/* Amorces de page.
   Ce fichier existe pour une raison précise : il ne doit rester qu'une
   seule balise <script> écrite en ligne dans tout le site, celle du thème
   en tête de <head>, dont l'empreinte est déclarée dans la CSP. Tout le
   reste part dans le paquet empreinté.

   L'amorce de littlefoot était écrite en ligne dans baseof. */
(function () {
  "use strict";

  function amorcerNotes() {
    if (window.littlefoot) window.littlefoot.littlefoot();

    // La table des chapitres est ouverte dans le balisage : sans script
    // elle reste donc lisible. Sur écran étroit elle passe au-dessus du
    // texte, où 9 chapitres repousseraient la lecture hors de l'écran :
    // on la referme, le lecteur la rouvre d'un geste. Le seuil est le
    // même que celui de la feuille de style, à 60 rem.
    var table = document.querySelector(".table-chapitres > details, .colonne-sommaire > details");
    if (table && window.matchMedia("(max-width: 60rem)").matches) {
      table.open = false;
    }
  }

  // Filtre de l'aide-mémoire. Il masque les lignes qui ne contiennent
  // pas la saisie, et la rubrique entière quand elle ne garde rien. Une
  // rubrique dont la légende correspond reste entière : chercher
  // « musique » doit rendre la rubrique, pas la seule ligne qui porte
  // le mot. Le compte part dans une zone role="status", sinon le
  // résultat du filtre n'existe que pour qui voit la feuille.
  function amorcerFeuille() {
    var champ = document.querySelector("[data-filtre-champ]");
    var etiquette = document.querySelector("[data-filtre-feuille]");
    if (!champ || !etiquette) return;

    var tables = document.querySelectorAll("[data-colonnes] table");
    var compte = document.querySelector("[data-filtre-compte]");
    var aucune = document.querySelector("[data-aucune]");
    etiquette.hidden = false;

    // L'etat du filtre vit dans l'adresse. Sans cela une feuille filtree
    // sur « mdadm » ne se partage pas : le destinataire recoit la feuille
    // entiere, et le bouton Precedent ne defait pas la saisie. Le
    // parametre est pose par replaceState, qui n'empile pas une entree
    // d'historique a chaque frappe.
    function ecrireAdresse(q) {
      var u = new URL(location.href);
      if (q) u.searchParams.set("q", q);
      else u.searchParams.delete("q");
      history.replaceState(null, "", u);
    }

    function appliquer(q, memoriser) {
      var total = 0;

      tables.forEach(function (table) {
        var rubrique =
          q === "" ||
          table.caption.textContent.toLowerCase().indexOf(q) >= 0;
        var vues = 0;
        table.querySelectorAll("tbody tr").forEach(function (tr) {
          var garde =
            rubrique || tr.textContent.toLowerCase().indexOf(q) >= 0;
          tr.hidden = !garde;
          if (garde) vues++;
        });
        table.hidden = vues === 0;
        total += vues;
      });

      if (aucune) aucune.hidden = total > 0;
      if (compte) {
        compte.textContent =
          q === "" ? "" : total + (total > 1 ? " lignes affichées" : " ligne affichée");
      }
      if (memoriser) ecrireAdresse(q);
    }

    champ.addEventListener("input", function () {
      appliquer(champ.value.trim().toLowerCase(), true);
    });

    // Une adresse portant ?q= arrive filtree, et le champ montre la saisie
    // qui l'a produite : un filtre actif que rien n'affiche est un piege.
    var depart = new URL(location.href).searchParams.get("q");
    if (depart) {
      champ.value = depart;
      appliquer(depart.trim().toLowerCase(), false);
    }
  }

  function amorcer() {
    amorcerNotes();
    amorcerFeuille();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", amorcer);
  } else {
    amorcer();
  }
})();
