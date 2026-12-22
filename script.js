// Keep each project readable as a native disclosure if dialogs are unavailable.
const dialog = document.querySelector("dialog");
if (typeof dialog.showModal === "function") {
  const content = document.getElementById("dialog-content");
  for (const summary of document.querySelectorAll("summary")) {
    summary.setAttribute("aria-haspopup", "dialog");
    summary.addEventListener("click", (event) => {
      event.preventDefault();
      const project = summary.closest("article");
      const text = document.createElement("div");
      text.className = "copy";
      const title = project.querySelector("h3").cloneNode(true);
      title.id = "dialog-title";
      text.append(title, project.querySelector(".notes").cloneNode(true));
      content.replaceChildren(project.querySelector("img").cloneNode(true), text);
      dialog.showModal();
      dialog.scrollTop = 0;
    });
  }
  dialog.addEventListener("click", (event) => {
    if (event.target === dialog) dialog.close();
  });
}
