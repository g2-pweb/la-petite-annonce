// Menu sur téléphone
const menu = document.querySelector(".menu");
const nav = document.querySelector("nav");
menu.addEventListener("click", () => {
  menu.setAttribute("aria-expanded", nav.classList.toggle("ouvert"));
});

// Afficher ou masquer les mots de passe
document.querySelectorAll("input[type=password]").forEach((champ) => {
  const bouton = document.createElement("button");
  bouton.type = "button";
  bouton.className = "voir";
  bouton.textContent = "Afficher le mot de passe";
  bouton.addEventListener("click", () => {
    const cache = champ.type === "password";
    champ.type = cache ? "text" : "password";
    bouton.textContent = cache ? "Masquer le mot de passe" : "Afficher le mot de passe";
  });
  champ.after(bouton);
});

// Compteur de caractères
document.querySelectorAll("textarea[maxlength], input[type=text][maxlength]").forEach((champ) => {
  const compteur = document.createElement("span");
  compteur.className = "compteur";
  const maj = () => (compteur.textContent = `${champ.value.length} / ${champ.maxLength}`);
  champ.addEventListener("input", maj);
  champ.after(compteur);
  maj();
});

// Aperçu de l'annonce pendant la saisie
const apercu = document.querySelector("#apercu");
if (apercu) {
  const valeur = (nom) => document.querySelector(`[name=${nom}]`).value.trim();
  const choix = (nom) => {
    const liste = document.querySelector(`[name=${nom}]`);
    return liste.value ? liste.options[liste.selectedIndex].text : "";
  };
  const maj = () => {
    apercu.querySelector("h2").textContent = valeur("titre") || "Titre de votre annonce";
    apercu.querySelector(".infos").textContent = [choix("categorie"), choix("zone")].filter(Boolean).join(", ");
    apercu.querySelector(".texte").textContent = valeur("description");
    apercu.querySelector("strong").textContent = valeur("budget") ? `${valeur("budget")} FCFA` : "";
  };
  document.querySelector("main form").addEventListener("input", maj);
  maj();
}

// Un clic ferme un message
document.querySelectorAll(".message").forEach((m) => m.addEventListener("click", () => m.remove()));
