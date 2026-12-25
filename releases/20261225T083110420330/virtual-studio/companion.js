import {
  openRecipes,
  validateBackup,
  validateConfiguration,
} from "./recipe-store.js";

const element = (id) => document.getElementById(id);
const escape = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
function practiceDefaults() {
  return {
    practised: false,
    date: "",
    equipment: "",
    power: "",
    measurements: "",
    camera: "",
    observations: "",
    differences: "",
    confidence: "unassessed",
    adjustments: "",
  };
}
function download(backup) {
  const url = URL.createObjectURL(
    new Blob([JSON.stringify(backup, null, 2)], { type: "application/json" }),
  );
  const link = document.createElement("a");
  link.href = url;
  link.download = "virtual-studio-recipes-" + Date.now() + ".json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
async function compressPhoto(file) {
  if (
    !["image/jpeg", "image/png", "image/webp"].includes(file.type) ||
    file.size > 25_000_000
  )
    throw new Error("Choose a JPEG, PNG or WebP under 25 MB");
  const bitmap = await createImageBitmap(file, {
    imageOrientation: "from-image",
  });
  const scale = Math.min(1, 1600 / Math.max(bitmap.width, bitmap.height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(bitmap.width * scale);
  canvas.height = Math.round(bitmap.height * scale);
  canvas.getContext("2d").drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  bitmap.close();
  return {
    id: crypto.randomUUID(),
    date: new Date().toISOString(),
    data: canvas.toDataURL("image/jpeg", 0.85),
  };
}

export async function installCompanion(api) {
  let store;
  try {
    store = await openRecipes();
  } catch {
    element("recipe-state").textContent =
      "Local storage is unavailable. Rendering remains usable.";
    return;
  }
  let recipes = await store.all(),
    activeId = "",
    pendingImport = null,
    busy = false, processing = false;
  const dialog = document.createElement("dialog");
  dialog.id = "recipe-dialog";
  document.body.append(dialog);
  dialog.addEventListener("cancel",e=>{if(processing||busy)e.preventDefault();});
  dialog.addEventListener("close",()=>window.parent.dispatchEvent(new Event("studio-form-close")));
  function show(title, html) {
    dialog.innerHTML = `<div class="dialog-title"><h2>${escape(title)}</h2><button id="dialog-close">Close</button></div>${html}<p id="dialog-error" role="alert"></p>`;
    element("dialog-close").onclick = () => {if(processing||busy)return error("Wait for the current operation to finish.");dialog.close();};
    if (!dialog.open) dialog.showModal();
  }
  function active() {
    return recipes.find((recipe) => recipe.id === activeId);
  }
  function backup(records = recipes) {
    return {
      format: "virtual-studio-recipes",
      schemaVersion: 1,
      exportedAt: new Date().toISOString(),
      recipes: records,
    };
  }
  async function write(operation) {
    if (busy) throw new Error("A recipe operation is already in progress");
    busy = true;
    try {
      await operation();
      recipes = await store.all();
      refresh();
    } finally {
      busy = false;
    }
  }
  function error(message) {
    const target = element("dialog-error");
    if (dialog.open && target) target.textContent = message;
    else element("recipe-state").textContent = message;
  }
  function safe(handler) {
    return async (event) => {
      event?.preventDefault();
      if(processing)return;
      processing=true;
      try {await handler(event);} catch (e) {error(e.message);} finally {processing=false;}
    };
  }
  function selectable() {
    return recipes.filter(
      (recipe) =>
        !element("shortlist-only").checked ||
        recipe.shortlisted ||
        recipe.favourite,
    );
  }
  function refresh() {
    const selected = activeId;
    element("recipe-select").innerHTML =
      '<option value="">Choose a saved recipe</option>' +
      selectable()
        .sort((a, b) => a.name.localeCompare(b.name))
        .map(
          (recipe) =>
            `<option value="${escape(recipe.id)}">${recipe.favourite ? "★ " : ""}${escape(recipe.name)}</option>`,
        )
        .join("");
    element("recipe-select").value = selected;
    updateReference();
    document.dispatchEvent(new Event("studio-recipe-change"));
  }
  function updateReference() {
    const recipe = active();
    element("recipe-reset").disabled = element("recipe-update").disabled =
      !recipe;
    if (!recipe) {
      element("shoot-reference").textContent =
        "Select a personal recipe to view physical notes and compare photographs.";
      return;
    }
    const modified =
      JSON.stringify(recipe.configuration) !== JSON.stringify(api.capture());
    element("recipe-state").textContent =
      recipe.name +
      (modified ? " · temporary adjustments" : " · saved configuration");
    if (!element("shoot-reference").closest("details").open) return;
    const c = api.capture(),
      home = recipe.practice.home,
      studio = recipe.practice.studio,
      pads = api.pads();
    element("shoot-reference").innerHTML =
      `<p>${escape(api.measurements())}</p><p>Modifier ${c.light.modifier.width.toFixed(2)} × ${c.light.modifier.height.toFixed(2)} m. Background ${escape(c.inputs["background-color"])}, ${Number(c.inputs["background-distance"]).toFixed(2)} m behind subject.</p><p>Aim ${c.inputs["auto-aim"] ? "follows " + escape(c.inputs.target) : "manual"}. Feather ${escape(c.inputs["feather-x"])}° horizontally, ${escape(c.inputs["feather-y"])}° vertically. Simulated relative output ${escape(c.inputs.power)}.</p><div class="recipe-arrangements"><img alt="Current top-down lighting arrangement" src="${pads.top}"><img alt="Current side lighting arrangement" src="${pads.side}"></div><p>Virtually explored${home.practised ? " · practised at home" : ""}${studio.practised ? " · practised in studio" : ""}</p><p>Home equipment ${escape(home.equipment || "not recorded")}. Actual flash setting ${escape(home.power || "not recorded")}. ${escape(home.measurements)} ${escape(home.camera)}</p><p>Studio equipment ${escape(studio.equipment || "not recorded")}. Actual strobe setting ${escape(studio.power || "not recorded")}. ${escape(studio.measurements)} ${escape(studio.camera)}</p><p>${escape(recipe.description)}</p><div class="photo-comparison"><figure><img alt="Saved rendered portrait" src="${recipe.thumbnail}"><figcaption>Saved virtual portrait</figcaption></figure>${recipe.photos.map((photo) => `<figure><img alt="Local practice photograph" src="${photo.data}"><figcaption>Practice photograph</figcaption></figure>`).join("")}</div>`;
  }
  element("shoot-reference").closest("details").addEventListener("toggle", updateReference);
  let referenceTimer;
  document.addEventListener("studio-change", () => {
    clearTimeout(referenceTimer);
    referenceTimer = setTimeout(updateReference, 100);
  });
  element("recipe-select").onchange = safe(async (event) => {
    if (!event.target.value) {
      activeId = "";
      refresh();
      return;
    }
    const recipe = recipes.find((r) => r.id === event.target.value);
    validateConfiguration(recipe.configuration);
    api.apply(recipe.configuration);
    activeId = recipe.id;
    refresh();
  });
  element("shortlist-only").onchange = refresh;
  function next(direction) {
    const list = selectable().sort((a, b) => a.name.localeCompare(b.name));
    if (!list.length) return;
    const index = list.findIndex((r) => r.id === activeId);
    const recipe = list[(index + direction + list.length) % list.length];
    api.apply(recipe.configuration);
    activeId = recipe.id;
    refresh();
  }
  element("recipe-prev").onclick = () => next(-1);
  element("recipe-next").onclick = () => next(1);
  element("recipe-reset").onclick = () => {
    if (active()) {
      api.apply(active().configuration);
      refresh();
    }
  };
  element("recipe-update").onclick = safe(async () => {
    const recipe = active();
    if (!recipe) return;
    const configuration = api.capture();
    validateConfiguration(configuration);
    const thumbnail = await api.thumbnail();
    await write(() =>
      store.put({
        ...recipe,
        configuration,
        thumbnail,
        modifiedAt: new Date().toISOString(),
      }),
    );
  });
  function saveDialog() {
    show(
      "Save current lighting recipe",
      '<form id="new-recipe"><label>Name<input name="name" required maxlength="160"></label><label>Description<textarea name="description"></textarea></label><button>Save recipe</button></form>',
    );
    element("new-recipe").onsubmit = safe(async (event) => {
      event.preventDefault();
      const data = new FormData(event.target),
        configuration = api.capture();
      validateConfiguration(configuration);
      const now = new Date().toISOString();
      const recipe = {
        id: crypto.randomUUID(),
        name: String(data.get("name")).trim(),
        description: String(data.get("description")),
        createdAt: now,
        modifiedAt: now,
        configuration,
        thumbnail: await api.thumbnail(),
        favourite: false,
        shortlisted: false,
        practice: { home: practiceDefaults(), studio: practiceDefaults() },
        photos: [],
        activity_ids: window.parent.portraitStudioContext?.activity ? [window.parent.portraitStudioContext.activity] : [],
      };
      if (!recipe.name) throw new Error("Enter a recipe name");
      await write(() => store.put(recipe));
      activeId = recipe.id;
      refresh();
      dialog.close();
    });
  }
  element("recipe-save").onclick = saveDialog;
  function library() {
    show(
      "Personal lighting recipes",
      `<div class="buttons"><button id="export-recipes">Export recipe transfer file</button><label>Import backup<input id="import-recipes" type="file" accept="application/json"></label></div><p class="hint">Recipes and photographs are included in Portrait Relaunch complete backups. Use Backup in the main navigation regularly. Recipe exports below are optional transfer files. Clearing site storage can erase them.</p>${recipes.map((recipe) => `<div class="library-row"><img alt="Rendered recipe preview" src="${recipe.thumbnail}"><div><strong>${escape(recipe.name)}</strong><p>${recipe.practice.home.practised ? "Home practice recorded. " : ""}${recipe.practice.studio.practised ? "Studio practice recorded. " : ""}</p><div class="buttons"><button data-recipe="${escape(recipe.id)}" data-operation="recall">Recall</button><button data-recipe="${escape(recipe.id)}" data-operation="edit">Edit notes / name / photos</button><button data-recipe="${escape(recipe.id)}" data-operation="duplicate">Duplicate</button><button data-recipe="${escape(recipe.id)}" data-operation="delete">Delete</button></div></div></div>`).join("")}`,
    );
    element("export-recipes").onclick = () => download(backup());
    element("import-recipes").onchange = safe(async (event) => {
      const file = event.target.files[0];
      if (!file) return;
      if (file.size > 75_000_000)
        throw new Error("Backup exceeds the 75 MB import limit");
      const entries = validateBackup(JSON.parse(await file.text()));
      // Decode before any mutation so invalid image payloads cannot poison the library.
      for (const recipe of entries)
        for (const data of [
          recipe.thumbnail,
          ...recipe.photos.map((p) => p.data),
        ]) {
          const bitmap = await createImageBitmap(
            await (await fetch(data)).blob(),
          );
          bitmap.close();
        }
      pendingImport = entries;
      const duplicates = entries.filter((recipe) =>
        recipes.some((old) => old.id === recipe.id),
      ).length;
      show(
        "Import preview",
        `<p>${entries.length} recipes with ${duplicates} existing IDs. Current recipes are retained.</p><label>Duplicate IDs<select id="duplicate-policy"><option value="skip">Skip existing IDs</option><option value="copy">Import existing IDs as new copies</option></select></label><p>Export a safety backup before importing.</p><button id="safety-export">Export recipe transfer file</button><label><input id="confirm-import" type="checkbox">I reviewed this import</label><button id="apply-import">Import recipes</button>`,
      );
      element("safety-export").onclick = () => download(backup());
      element("apply-import").onclick = safe(async () => {
        if (!element("confirm-import").checked)
          throw new Error("Confirm the reviewed import");
        const copies = element("duplicate-policy").value === "copy";
        const incoming = pendingImport.flatMap((recipe) => {
          if (!recipes.some((old) => old.id === recipe.id)) return [recipe];
          return copies
            ? [
                {
                  ...recipe,
                  id: crypto.randomUUID(),
                  name: recipe.name + " (imported copy)",
                },
              ]
            : [];
        });
        await write(() => store.append(incoming));
        pendingImport = null;
        library();
      });
    });
    for (const button of dialog.querySelectorAll("[data-operation]"))
      button.onclick = safe(async () => {
        const recipe = recipes.find((r) => r.id === button.dataset.recipe);
        switch (button.dataset.operation) {
          case "recall":
            api.apply(recipe.configuration);
            activeId = recipe.id;
            refresh();
            dialog.close();
            break;
          case "edit":
            editRecipe(recipe);
            break;
          case "duplicate": {
            const now = new Date().toISOString();
            await write(() =>
              store.put({
                ...structuredClone(recipe),
                id: crypto.randomUUID(),
                name: recipe.name + " (copy)",
                createdAt: now,
                modifiedAt: now,
              }),
            );
            library();
            break;
          }
          case "delete":
            show(
              "Delete recipe",
              `<p>Delete “${escape(recipe.name)}” and its local photographs?</p><button id="confirm-delete">Delete recipe</button>`,
            );
            element("confirm-delete").onclick = safe(async () => {
              await write(() => store.remove(recipe.id));
              if (activeId === recipe.id) activeId = "";
              refresh();
              library();
            });
            break;
        }
      });
  }
  element("recipe-library").onclick = library;
  function editRecipe(recipe) {
    const input = (name, label, value) =>
      `<label>${label}<textarea name="${name}">${escape(value)}</textarea></label>`;
    show(
      "Recipe details",
      `<form id="edit-recipe"><label>Name<input name="name" required maxlength="160" value="${escape(recipe.name)}"></label>${input("description", "Description", recipe.description)}<label><input type="checkbox" name="favourite" ${recipe.favourite ? "checked" : ""}>Favourite</label><label><input type="checkbox" name="shortlisted" ${recipe.shortlisted ? "checked" : ""}>Upcoming shoot shortlist</label><p>Virtually explored. Physical practice is recorded separately below.</p>${[
        "home",
        "studio",
      ]
        .map((environment) => {
          const practice = recipe.practice[environment];
          return `<fieldset><legend>${environment === "home" ? "Home flash practice" : "Professional studio practice"}</legend><label><input type="checkbox" name="${environment}-practised" ${practice.practised ? "checked" : ""}>Practised in this environment</label>${["date", "equipment", "power", "measurements", "camera", "observations", "differences", "adjustments"].map((field) => input(environment + "-" + field, { power: "Actual physical power setting", differences: "Differences from simulation", camera: "Actual camera settings" }[field] || field, practice[field])).join("")}<label>Personal confidence<select name="${environment}-confidence">${["unassessed", "low", "moderate", "high"].map((value) => `<option ${practice.confidence === value ? "selected" : ""}>${value}</option>`).join("")}</select></label></fieldset>`;
        })
        .join(
          "",
        )}<label>Linked activity IDs (one per line)<textarea name="activity_ids">${escape((recipe.activity_ids||[]).join("\n"))}</textarea></label><h3>Local practice photographs</h3>${recipe.photos.map((photo) => `<label><img class="local-photo" alt="Local practice photograph" src="${photo.data}"><input type="checkbox" name="remove-photo" value="${escape(photo.id)}">Remove this photograph</label>`).join("")}<label>Add photographs<input name="photos" type="file" accept="image/jpeg,image/png,image/webp" multiple></label><button>Save details</button></form>`,
    );
    element("edit-recipe").onsubmit = safe(async (event) => {
      event.preventDefault();
      const form = new FormData(event.target),
        name = String(form.get("name")).trim();
      if (!name) throw new Error("Enter a recipe name");
      const updated = structuredClone(recipe);
      updated.name = name;
      updated.description = String(form.get("description"));
      updated.activity_ids = String(form.get("activity_ids")||"").split("\n").map(x=>x.trim()).filter(Boolean);
      if(updated.activity_ids.some(id=>!window.parent.portraitStudioStore.activityIds().includes(id))) throw new Error("Unknown linked activity ID");
      updated.favourite = form.has("favourite");
      updated.shortlisted = form.has("shortlisted");
      for (const environment of ["home", "studio"]) {
        updated.practice[environment].practised = form.has(
          environment + "-practised",
        );
        for (const field of [
          "date",
          "equipment",
          "power",
          "measurements",
          "camera",
          "observations",
          "differences",
          "confidence",
          "adjustments",
        ])
          updated.practice[environment][field] = String(
            form.get(environment + "-" + field),
          );
      }
      updated.photos = updated.photos.filter(
        (photo) => !form.getAll("remove-photo").includes(photo.id),
      );
      for (const file of form.getAll("photos"))
        if (file.size) updated.photos.push(await compressPhoto(file));
      updated.modifiedAt = new Date().toISOString();
      await write(() => store.put(updated));
      library();
    });
  }

  // Reparent the existing controls so mode changes affect presentation only.
  const aside = document.querySelector("aside");
  const optional = document.createElement("details");
  optional.id = "optional-controls";
  optional.innerHTML = "<summary>More controls</summary>";
  aside.append(optional);
  const groups = [...aside.children].filter(
    (child) => child.tagName === "DETAILS" && child !== optional,
  );
  const direction = groups.find((group) =>
    group.querySelector("summary")?.textContent.includes("Light direction"),
  );
  const subject = groups.find(
    (group) => group.querySelector("summary")?.textContent === "Subject",
  );
  const equipment = element("equipment-group"),
    advanced = element("advanced");
  const cameraGroup = groups.find(
    (group) =>
      group.querySelector("summary")?.textContent === "Portrait camera",
  );
  cameraGroup.append(
    document.querySelector('[data-view="front"]'),
    element("reset-view"),
  );
  equipment.append(element("equipment").closest("label"));
  for (const id of ["quality", "adaptive", "diag"])
    advanced.append(element(id).closest("label"));
  advanced.append(element("benchmark"));
  const exposure = groups.find(
    (group) =>
      group.querySelector("summary")?.textContent === "Exposure and inspection",
  );
  exposure.querySelector("summary").textContent = "Exposure";
  function mode(name) {
    document.body.dataset.mode = name;
    element("recipe-actions").open = name !== "shoot";
    const recipeBar = document.querySelector(".recipe-bar");
    for (const group of groups) {
      group.open = false;
      if (name === "experiment" || group === direction || group === subject)
        aside.insertBefore(group, optional);
      else optional.append(group);
    }
    if (name === "learn") optional.prepend(recipeBar);
    else aside.prepend(recipeBar);
    optional.open = false;
    element("shortlist-only").checked =
      name === "shoot" &&
      recipes.some((recipe) => recipe.shortlisted || recipe.favourite);
    refresh();
    element("mode-purpose").textContent = {
      learn: "Practise photographic lighting.",
      experiment: "Develop a personal setup.",
      shoot: "Recall and adapt a setup.",
    }[name];
    for (const button of document.querySelectorAll("[data-mode]"))
      button.setAttribute("aria-pressed", String(button.dataset.mode === name));
    const guidance = element("guidance").closest("details");
    guidance.open = name === "learn";
  }
  for (const button of document.querySelectorAll("[data-mode]"))
    button.onclick = () => mode(button.dataset.mode);
  mode("learn");
  refresh();
  const controls = {mode, library, async refresh(){recipes=await store.all();refresh();}, setActive(id){activeId=id;refresh();}, activeId:()=>activeId, hasUnsaved:()=>processing||busy||dialog.open, close(){if(dialog.open)dialog.close();}};
  window.studioRecipes = {
    count: () => recipes.length,
    export: () => backup(),
  };
  return controls;
}
