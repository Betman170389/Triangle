(() => {
  const root = document.documentElement;
  let savedTheme = null;

  try {
    savedTheme = window.localStorage.getItem("qa-theme");
  } catch {
    // Storage can be unavailable in restricted iframes and WebViews.
  }

  let prefersDark = false;
  if (savedTheme !== "dark" && savedTheme !== "light" && typeof window.matchMedia === "function") {
    try {
      prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    } catch {
      // Fall back to light when the media-query API is present but unusable.
    }
  }

  // Default Triangle to its signature Obsidian Dark terminal theme unless light is explicitly saved.
  const dark = savedTheme !== "light";
  root.classList.toggle("dark", dark);
  root.style.colorScheme = dark ? "dark" : "light";
})();
