// Quick feedback in the browser. The server repeats every check.
const form = document.getElementById("upload-form");

if (form) {
  const file = form.querySelector("input[type=file]");
  const button = form.querySelector("button");

  file.addEventListener("change", () => {
    const tooBig = file.files[0] && file.files[0].size > 2 * 1024 * 1024;
    file.setCustomValidity(tooBig ? "The file is larger than 2 MB." : "");
    file.reportValidity();
  });

  form.addEventListener("submit", () => {
    button.disabled = true;
    button.textContent = "Analyzing...";
  });
}

const printButton = document.getElementById("print");
if (printButton) printButton.addEventListener("click", () => window.print());
