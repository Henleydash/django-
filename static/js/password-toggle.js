document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll('input[type="password"]').forEach(function (input, index) {
    const wrapper = document.createElement("span");
    wrapper.className = "password-field";
    input.parentNode.insertBefore(wrapper, input);
    wrapper.appendChild(input);

    if (!input.id) input.id = `password-field-${index + 1}`;

    const toggle = document.createElement("button");
    toggle.type = "button";
    toggle.className = "password-toggle";
    toggle.setAttribute("aria-label", "Afficher le mot de passe");
    toggle.setAttribute("aria-controls", input.id);
    toggle.title = "Afficher le mot de passe";
    toggle.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/></svg>';

    toggle.addEventListener("click", function () {
      const showPassword = input.type === "password";
      input.type = showPassword ? "text" : "password";
      const label = showPassword ? "Masquer le mot de passe" : "Afficher le mot de passe";
      toggle.setAttribute("aria-label", label);
      toggle.title = label;
    });

    wrapper.appendChild(toggle);
  });
});
