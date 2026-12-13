const MAX_CHARS = 5000;
const PREVIEW_CHARS = 300;
const COUNTER_SHOW_AT = 4001;
const COUNTER_WARN_AT = 4900;
const STATUS_DURATION_MS = 2500;

const formView = document.getElementById("form-view");
const listView = document.getElementById("list-view");
const textarea = document.getElementById("idea");
const counter = document.getElementById("counter");
const statusEl = document.getElementById("status");
const submitBtn = document.getElementById("submit");
const showListBtn = document.getElementById("show-list");
const showFormBtn = document.getElementById("show-form");
const listTitle = document.getElementById("list-title");
const ideasContainer = document.getElementById("ideas");
const emptyState = document.getElementById("empty-state");
const formError = document.getElementById("form-error");

const FALLBACK_TRANSLATIONS = {
  textarea_label: "I just had this idea:",
  counter_format: "{count} / {max}",
  submit_button: "Save",
  show_list_button: "See my ideas",
  shortcut_keys: "Ctrl+Enter",
  tagline: "— a sudden flash of inspiration",
  saved_message: "Idea saved.",
  form_error: "Unable to save this idea.",
  list_title: "My ideas",
  new_idea_button: "New idea",
  empty_state: "No ideas yet.",
  delete_label: "delete",
  delete_confirm: "Delete this idea?",
  html_lang: "en",
};

// Decorative: the "delete" word next to it carries the meaning.
const TRASH_ICON =
  '<svg class="icon" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" focusable="false" ' +
  'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
  '<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v5M14 11v5"/></svg>';

let translations = {};
let saving = false;
let statusTimer = null;

function t(key) {
  return translations[key] || FALLBACK_TRANSLATIONS[key] || key;
}

function applyTranslations() {
  const htmlRoot = document.getElementById("html-root");
  if (htmlRoot && translations.html_lang) {
    htmlRoot.setAttribute("lang", translations.html_lang);
  }
  if (translations.window_title) {
    document.title = translations.window_title;
  }

  document.querySelectorAll("[data-i18n-text]").forEach((el) => {
    const key = el.getAttribute("data-i18n-text");
    if (translations[key]) {
      el.textContent = translations[key];
    }
  });

  renderShortcutKeys();
  updateCounter();
}

// Each key of "Ctrl+Enter" in its own <kbd>, inside the submit button.
function renderShortcutKeys() {
  const keys = document.getElementById("submit-keys");
  keys.replaceChildren();
  t("shortcut_keys").split("+").forEach((key, i) => {
    if (i > 0) {
      keys.append("+");
    }
    const kbd = document.createElement("kbd");
    kbd.textContent = key;
    keys.append(kbd);
  });
}

function canSubmit() {
  const text = textarea.value;
  return !saving && text.trim().length > 0 && text.length <= MAX_CHARS;
}

function updateCounter() {
  const length = textarea.value.length;
  counter.textContent = t("counter_format")
    .replace("{count}", length)
    .replace("{max}", MAX_CHARS);
  counter.classList.toggle("hidden", length < COUNTER_SHOW_AT);
  counter.classList.toggle("near-limit", length >= COUNTER_WARN_AT);
  submitBtn.disabled = !canSubmit();
}

function showStatus(message) {
  clearTimeout(statusTimer);
  statusEl.textContent = message;
  statusTimer = setTimeout(() => {
    statusEl.textContent = "";
  }, STATUS_DURATION_MS);
}

function clearStatus() {
  clearTimeout(statusTimer);
  statusEl.textContent = "";
}

function showForm() {
  listView.classList.add("hidden");
  formView.classList.remove("hidden");
  textarea.focus();
}

async function showList() {
  formView.classList.add("hidden");
  listView.classList.remove("hidden");
  await refreshList();
  listTitle.focus();
}

function truncate(text) {
  if (text.length <= PREVIEW_CHARS) {
    return text;
  }
  // Drop trailing spaces/dots so the ellipsis doesn't read "visible.…".
  return `${text.slice(0, PREVIEW_CHARS).replace(/[\s.]+$/, "")}…`;
}

function focusAfterDelete(index) {
  const boxes = ideasContainer.querySelectorAll("input[type=checkbox]");
  if (boxes.length === 0) {
    showFormBtn.focus();
    return;
  }
  boxes[Math.min(index, boxes.length - 1)].focus();
}

function renderIdeas(ideas) {
  ideasContainer.innerHTML = "";
  emptyState.classList.toggle("hidden", ideas.length > 0);

  ideas.forEach((idea, index) => {
    const item = document.createElement("li");
    item.className = "idea-card";

    const text = document.createElement("p");
    text.id = `idea-${index}`;
    text.textContent = truncate(idea);

    const label = document.createElement("label");
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.setAttribute("aria-describedby", text.id);
    checkbox.addEventListener("change", async () => {
      if (!checkbox.checked) {
        return;
      }
      if (!window.confirm(t("delete_confirm"))) {
        checkbox.checked = false;
        return;
      }
      const result = await window.pywebview.api.delete_idea(index);
      if (result.ok) {
        await refreshList();
        focusAfterDelete(index);
      } else {
        checkbox.checked = false;
      }
    });

    const span = document.createElement("span");
    span.textContent = t("delete_label");

    label.appendChild(checkbox);
    label.insertAdjacentHTML("beforeend", TRASH_ICON);
    label.appendChild(span);
    item.appendChild(text);
    item.appendChild(label);
    ideasContainer.appendChild(item);
  });
}

async function refreshList() {
  const ideas = await window.pywebview.api.list_ideas();
  renderIdeas(ideas);
}

async function submitIdea() {
  if (!canSubmit()) {
    return;
  }
  formError.textContent = "";
  saving = true;
  submitBtn.disabled = true;
  try {
    const result = await window.pywebview.api.save_idea(textarea.value);
    if (!result.ok) {
      formError.textContent = t("form_error");
      return;
    }
    textarea.value = "";
    showStatus(t("saved_message"));
  } catch (error) {
    console.error("Failed to save idea:", error);
    formError.textContent = t("form_error");
  } finally {
    saving = false;
    updateCounter();
    // Ready for the next idea straight away.
    textarea.focus();
  }
}

textarea.addEventListener("input", () => {
  clearStatus();
  formError.textContent = "";
  updateCounter();
});

textarea.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
    event.preventDefault();
    submitIdea();
  }
});

submitBtn.addEventListener("click", submitIdea);
showListBtn.addEventListener("click", showList);
showFormBtn.addEventListener("click", showForm);

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && !listView.classList.contains("hidden")) {
    event.preventDefault();
    showForm();
  }
});

window.addEventListener("pywebviewready", async () => {
  try {
    translations = await window.pywebview.api.get_translations();
  } catch (error) {
    console.error("Failed to load translations:", error);
    translations = { ...FALLBACK_TRANSLATIONS };
  }
  applyTranslations();
  showForm();
});

// Usable before the bridge is ready: focus the field immediately.
textarea.focus();
updateCounter();
