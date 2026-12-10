document.addEventListener("DOMContentLoaded", () => {
  if (typeof mermaid === "undefined") return;

  const isDark = document.documentElement.classList.contains("dark");
  mermaid.initialize({
    startOnLoad: true,
    theme: isDark ? "dark" : "default",
    securityLevel: "loose",
  });
});
