const userForm = document.querySelector("#user-form");
const userList = document.querySelector("#user-list");
const userCount = document.querySelector("#user-count");
const statusMessage = document.querySelector("#status-message");
const emptyState = document.querySelector("#empty-state");
const searchInput = document.querySelector("#search-users");
const submitButton = document.querySelector("#submit-button");
const cancelButton = document.querySelector("#cancel-edit");
const refreshButton = document.querySelector("#refresh-button");
const API_BASE_URL =
  window.location.port === "5500"
    ? `${window.location.protocol}//${window.location.hostname}:8000`
    : window.location.origin;

let users = [];
let editingUserId = null;

async function request(url, options = {}) {
  const response = await fetch(new URL(url, API_BASE_URL), {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  if (!response.ok) {
    const result = await response.json().catch(() => ({}));
    const detail = Array.isArray(result.detail)
      ? result.detail.map((error) => error.msg).join(" ")
      : result.detail;
    throw new Error(detail || `Request failed (${response.status}).`);
  }

  if (response.status === 204) {
    return null;
  }
  return response.json();
}

function showStatus(message, type = "success") {
  statusMessage.textContent = message;
  statusMessage.className = `status-message is-visible ${type}`;
}

function clearStatus() {
  statusMessage.textContent = "";
  statusMessage.className = "status-message";
}

function makeActionButton(label, action, userId, className) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = label;
  button.dataset[action] = String(userId);
  button.className = className;
  return button;
}

function renderUsers() {
  const searchTerm = searchInput.value.trim().toLowerCase();
  const visibleUsers = users.filter((user) =>
    `${user.firstname} ${user.lastname} ${user.emailid}`
      .toLowerCase()
      .includes(searchTerm),
  );

  userList.replaceChildren();
  userCount.textContent = String(users.length);
  emptyState.hidden = visibleUsers.length > 0;
  if (users.length > 0 && visibleUsers.length === 0) {
    emptyState.textContent = "No users match your search.";
  } else {
    emptyState.textContent = "No users yet. Add the first one using the form.";
  }

  for (const user of visibleUsers) {
    const row = document.createElement("tr");
    const nameCell = document.createElement("td");
    const name = document.createElement("span");
    name.className = "user-name";
    name.textContent = `${user.firstname} ${user.lastname}`;
    nameCell.append(name);

    const emailCell = document.createElement("td");
    emailCell.className = "email-cell";
    emailCell.textContent = user.emailid;

    const actionsCell = document.createElement("td");
    actionsCell.className = "row-actions";
    actionsCell.append(
      makeActionButton("Edit", "editId", user.id, "button button-small button-edit"),
      makeActionButton("Delete", "deleteId", user.id, "button button-small button-delete"),
    );

    row.append(nameCell, emailCell, actionsCell);
    userList.append(row);
  }
}

async function loadUsers(clearMessage = true) {
  try {
    users = await request("/api/users");
    renderUsers();
    if (clearMessage) {
      clearStatus();
    }
  } catch (error) {
    if (users.length === 0) {
      emptyState.hidden = true;
    }
    showStatus(error.message, "error");
  }
}

function resetForm() {
  userForm.reset();
  editingUserId = null;
  document.querySelector("#form-heading").textContent = "Add a user";
  submitButton.textContent = "Save user";
  document.querySelector("#password").required = true;
  document.querySelector("#password-hint").textContent = "(required)";
  cancelButton.hidden = true;
}

userForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearStatus();
  submitButton.disabled = true;

  const formData = new FormData(userForm);
  const user = {
    firstname: formData.get("firstname").trim(),
    lastname: formData.get("lastname").trim(),
    emailid: formData.get("emailid").trim(),
  };
  const password = formData.get("password");
  if (password) {
    user.password = password;
  }

  const isEditing = editingUserId !== null;
  const url = isEditing ? `/api/users/${editingUserId}` : "/api/users";

  try {
    await request(url, {
      method: isEditing ? "PUT" : "POST",
      body: JSON.stringify(user),
    });
    showStatus(isEditing ? "User updated." : "User created.");
    resetForm();
    await loadUsers(false);
  } catch (error) {
    showStatus(error.message, "error");
  } finally {
    submitButton.disabled = false;
  }
});

userList.addEventListener("click", async (event) => {
  const button = event.target.closest("button");
  if (!button) {
    return;
  }

  if (button.dataset.editId) {
    const user = users.find((item) => item.id === Number(button.dataset.editId));
    if (!user) {
      showStatus("That user is no longer in the list. Refresh and try again.", "error");
      return;
    }

    editingUserId = user.id;
    userForm.elements.firstname.value = user.firstname;
    userForm.elements.lastname.value = user.lastname;
    userForm.elements.emailid.value = user.emailid;
    userForm.elements.password.value = "";
    userForm.elements.password.required = false;
    document.querySelector("#password-hint").textContent = "(leave blank to keep current)";
    document.querySelector("#form-heading").textContent = "Edit user";
    submitButton.textContent = "Update user";
    cancelButton.hidden = false;
    document.querySelector("#user-form-section").scrollIntoView({ behavior: "smooth" });
    clearStatus();
    return;
  }

  if (button.dataset.deleteId) {
    const userId = Number(button.dataset.deleteId);
    if (!window.confirm("Delete this user? This action cannot be undone.")) {
      return;
    }
    try {
      await request(`/api/users/${userId}`, { method: "DELETE" });
      if (editingUserId === userId) {
        resetForm();
      }
      showStatus("User deleted.");
      await loadUsers(false);
    } catch (error) {
      showStatus(error.message, "error");
    }
  }
});

cancelButton.addEventListener("click", () => {
  resetForm();
  clearStatus();
});

searchInput.addEventListener("input", renderUsers);
refreshButton.addEventListener("click", loadUsers);

loadUsers();
