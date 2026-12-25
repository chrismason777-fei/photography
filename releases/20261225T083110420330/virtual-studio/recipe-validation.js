const INPUT_RULES={"recipe-select": {"type": "select", "options": [""]}, "shortlist-only": {"type": "checkbox", "min": null, "max": null}, "preset": {"type": "select", "options": ["frontal", "rembrandt", "loop", "butterfly", "split", "short", "broad", "low-key"]}, "sweep": {"type": "range", "min": "-140", "max": "140"}, "raise": {"type": "range", "min": "-65", "max": "135"}, "reach": {"type": "range", "min": "0.3", "max": "3"}, "power": {"type": "range", "min": "0.05", "max": "2"}, "width": {"type": "range", "min": "0.1", "max": "1.5"}, "height": {"type": "range", "min": "0.1", "max": "1.5"}, "auto-aim": {"type": "checkbox", "min": null, "max": null}, "target": {"type": "select", "options": ["face", "body", "manual"]}, "feather-x": {"type": "range", "min": "-40", "max": "40"}, "feather-y": {"type": "range", "min": "-30", "max": "30"}, "target-x": {"type": "range", "min": "-0.4", "max": "0.4"}, "target-y": {"type": "range", "min": "1.15", "max": "1.6"}, "camera-x": {"type": "range", "min": "-0.5", "max": "0.5"}, "camera-y": {"type": "range", "min": "1.15", "max": "1.7"}, "camera-distance": {"type": "range", "min": "0.55", "max": "2"}, "camera-fov": {"type": "range", "min": "12", "max": "40"}, "head-turn": {"type": "range", "min": "-25", "max": "25"}, "head-chin": {"type": "range", "min": "-10", "max": "10"}, "head-tilt": {"type": "range", "min": "-8", "max": "8"}, "exposure": {"type": "range", "min": "0.3", "max": "2"}, "ambient": {"type": "range", "min": "0", "max": "0.12"}, "equipment": {"type": "select", "options": ["normal", "translucent", "outline"]}, "quality": {"type": "select", "options": ["1", "4", "9"]}, "adaptive": {"type": "checkbox", "min": null, "max": null}, "diag": {"type": "checkbox", "min": null, "max": null}, "gizmo": {"type": "checkbox", "min": null, "max": null}, "background-preset": {"type": "select", "options": ["#080808", "#303030", "#696969", "#b8b8b8", "#ffffff", "custom"]}, "background-color": {"type": "color", "min": null, "max": null}, "background-distance": {"type": "range", "min": "0.3", "max": "3"}};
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
    const input = INPUT_RULES[id], value = inputs[id];
    if (input.type === "checkbox") {
      if (typeof value !== "boolean") throw new Error("Invalid " + id);
    } else if (input.type === "color") {
      if (typeof value !== "string" || !/^#[0-9a-f]{6}$/i.test(value)) throw new Error("Invalid colour");
    } else if (input.type === "select") {
      if (!input.options.includes(value)) throw new Error("Invalid " + id);
    } else if (typeof value !== "string" || value.trim()==="" || !Number.isFinite(Number(value)) || Number(value) < Number(input.min) || Number(value) > Number(input.max)) throw new Error("Invalid " + id);
  }
  if (!INPUT_RULES.preset.options.includes(configuration.lightingStyle)) throw new Error("Unknown lighting target");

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

export async function decodeRecipeImages(recipes) {
 for (const recipe of recipes) for (const data of [recipe.thumbnail,...recipe.photos.map(p=>p.data)]) {
  const blob=await fetch(data).then(r=>r.blob());const bitmap=await createImageBitmap(blob);bitmap.close();
 }
}
