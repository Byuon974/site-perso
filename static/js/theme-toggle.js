(function () {
  const STORAGE_KEY = "theme";
  const docEl = document.documentElement;

  const setTheme = (theme) => {
    docEl.setAttribute("data-theme", theme);
    // Même garde que le script FOUC : en navigation privée l'écriture lève,
    // et sans try le bouton cesserait de basculer après le premier clic.
    try { localStorage.setItem(STORAGE_KEY, theme); } catch (e) {}
  };

  // Le thème initial est déjà appliqué par le script inline dans <head>.
  // Ce fichier ne gère que le bouton toggle.

  document.addEventListener("DOMContentLoaded", () => {
    const toggleBtn = document.querySelector("[data-theme-toggle]");
    if (!toggleBtn) return;

    const updateButton = () => {
      const current = docEl.getAttribute("data-theme") || "light";
      const icon = toggleBtn.querySelector("span") || toggleBtn;
      // Un mot en chasse fixe, et non un émoji : le bandeau x2c est
      // entièrement en chasse fixe, et le rendu d'un émoji dépend d'une
      // police système sur laquelle le site n'a pas la main.
      icon.textContent = current === "dark" ? "encre" : "nuit";
      toggleBtn.setAttribute(
        "aria-label",
        current === "dark"
          ? "Basculer sur le thème encre"
          : "Basculer sur le thème nuit"
      );
      toggleBtn.setAttribute(
        "aria-pressed",
        current === "dark" ? "true" : "false"
      );
    };

    updateButton();

    toggleBtn.addEventListener("click", () => {
      const current = docEl.getAttribute("data-theme") || "light";
      const next = current === "dark" ? "light" : "dark";
      setTheme(next);
      updateButton();
    });
  });
})();
