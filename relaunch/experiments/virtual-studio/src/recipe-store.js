export async function openRecipes() {
  const database = await new Promise((resolve, reject) => {
    const request = indexedDB.open("virtual-portrait-studio", 1);
    request.onupgradeneeded = () =>
      request.result.createObjectStore("recipes", { keyPath: "id" });
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
  function transact(operation) {
    return new Promise((resolve, reject) => {
      const transaction = database.transaction("recipes", "readwrite");
      operation(transaction.objectStore("recipes"));
      transaction.oncomplete = resolve;
      transaction.onabort = transaction.onerror = () =>
        reject(transaction.error || new Error("Storage write failed"));
    });
  }
  return {
    all: () =>
      new Promise((resolve, reject) => {
        const request = database
          .transaction("recipes")
          .objectStore("recipes")
          .getAll();
        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error);
      }),
    put: (recipe) => transact((store) => store.put(recipe)),
    remove: (id) => transact((store) => store.delete(id)),
    append: (recipes) =>
      transact((store) => recipes.forEach((recipe) => store.add(recipe))),
  };
}

export function validateConfiguration(configuration) {
  if (!configuration || configuration.schemaVersion !== 1)
    throw new Error("Unsupported configuration schema");
  const finiteArray = (array, length) =>
    Array.isArray(array) &&
    array.length === length &&
    array.every((n) => Number.isFinite(n) && Math.abs(n) <= 360);
  if (
    !finiteArray(configuration.light?.position, 3) ||
    !finiteArray(configuration.light?.orientation, 2)
  )
    throw new Error("Invalid light geometry");
  const position = configuration.light.position;
  if (
    configuration.light.eyeLevel !== undefined &&
    !Number.isFinite(configuration.light.eyeLevel)
  )
    throw new Error("Invalid eye level");
  if (Object.keys(configuration.light.modifier || {}).length !== 2)
    throw new Error("Invalid modifier shape");
  if (position.some((n) => Math.abs(n) > 10) || position[1] < 0)
    throw new Error("Light is outside supported studio bounds");
  for (const n of Object.values(configuration.light.modifier || {}))
    if (!Number.isFinite(n) || n < 0.1 || n > 2.4)
      throw new Error("Invalid modifier dimensions");
  if (
    !Number.isFinite(configuration.light.modifier?.width) ||
    !Number.isFinite(configuration.light.modifier?.height)
  )
    throw new Error("Missing modifier dimensions");
  const required = [
    "power",
    "auto-aim",
    "target",
    "target-x",
    "target-y",
    "feather-x",
    "feather-y",
    "head-turn",
    "head-chin",
    "head-tilt",
    "camera-x",
    "camera-y",
    "camera-distance",
    "camera-fov",
    "exposure",
    "ambient",
    "quality",
    "adaptive",
    "background-color",
    "background-distance",
  ];
  const inputs = configuration.inputs;
  if (
    !inputs ||
    Object.keys(inputs).some(
      (key) => !required.includes(key) && key !== "equipment",
    ) ||
    required.some((key) => !(key in inputs))
  )
    throw new Error("Incomplete configuration");
  for (const id of required) {
    const input = document.getElementById(id),
      value = inputs[id];
    if (input.type === "checkbox") {
      if (typeof value !== "boolean") throw new Error("Invalid " + id);
    } else if (input.type === "color") {
      if (typeof value !== "string" || !/^#[0-9a-f]{6}$/i.test(value))
        throw new Error("Invalid colour");
    } else if (input.tagName === "SELECT") {
      if (![...input.options].some((option) => option.value === value))
        throw new Error("Invalid " + id);
    } else if (
      typeof value !== "string" ||
      !Number.isFinite(Number(value)) ||
      Number(value) < Number(input.min) ||
      Number(value) > Number(input.max)
    )
      throw new Error("Invalid " + id);
  }
  if (
    ![...document.getElementById("preset").options].some(
      (o) => o.value === configuration.lightingStyle,
    )
  )
    throw new Error("Unknown lighting target");
  const distance = Math.hypot(
    position[0],
    position[1] - 1.385,
    position[2] - 0.12,
  );
  if (
    !Number.isFinite(configuration.light.distance) ||
    !Number.isFinite(configuration.light.eyeRelativeHeight)
  )
    throw new Error("Missing physical measurements");
  if (
    Math.abs(distance - configuration.light.distance) > 1e-4 ||
    Math.abs(
      position[1] -
        (configuration.light.eyeLevel ?? 1.385) -
        configuration.light.eyeRelativeHeight,
    ) > 1e-4
  )
    throw new Error("Inconsistent physical measurements");
  return configuration;
}

function imageValue(value) {
  if (
    typeof value !== "string" ||
    value.length > 10_000_000 ||
    !/^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/]+=*$/.test(value)
  )
    throw new Error("Invalid image data");
}
export function validateBackup(backup) {
  if (
    backup?.format !== "virtual-studio-recipes" ||
    backup.schemaVersion !== 1 ||
    !Array.isArray(backup.recipes)
  )
    throw new Error("Unsupported recipe backup");
  const ids = new Set();
  for (const recipe of backup.recipes) {
    if (typeof recipe.id !== "string" || !recipe.id || ids.has(recipe.id))
      throw new Error("Duplicate or missing recipe ID in backup");
    ids.add(recipe.id);
    if (
      typeof recipe.name !== "string" ||
      !recipe.name.trim() ||
      typeof recipe.description !== "string"
    )
      throw new Error("Recipe name and description required");
    if (
      !Number.isFinite(Date.parse(recipe.createdAt)) ||
      !Number.isFinite(Date.parse(recipe.modifiedAt))
    )
      throw new Error("Invalid recipe dates");
    if (
      typeof recipe.favourite !== "boolean" ||
      typeof recipe.shortlisted !== "boolean"
    )
      throw new Error("Invalid shortlist status");
    validateConfiguration(recipe.configuration);
    imageValue(recipe.thumbnail);
    for (const environment of ["home", "studio"]) {
      const practice = recipe.practice?.[environment];
      if (
        !practice ||
        typeof practice.practised !== "boolean" ||
        !["unassessed", "low", "moderate", "high"].includes(practice.confidence)
      )
        throw new Error("Invalid practice status");
      for (const field of [
        "date",
        "power",
        "measurements",
        "camera",
        "observations",
        "differences",
        "adjustments",
      ])
        if (typeof practice[field] !== "string")
          throw new Error("Invalid practice note");
    }
    if (!Array.isArray(recipe.photos)) throw new Error("Missing photos array");
    for (const photo of recipe.photos) {
      if (typeof photo.id !== "string") throw new Error("Invalid photo ID");
      imageValue(photo.data);
    }
  }
  return backup.recipes;
}
