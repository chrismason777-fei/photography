import { installCompanion } from "./companion.js";
import { paintPad } from "./pads.js";
import { installIntegration } from "./integration.js";
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { TransformControls } from "three/addons/controls/TransformControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const byId = (id) => document.getElementById(id);
const face = new THREE.Vector3(0, 1.385, 0.12);
const scene = new THREE.Scene();
scene.background = new THREE.Color("#303435");
const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: "high-performance",
});
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.35));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.shadowMap.autoUpdate = false;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1;
byId("views").prepend(renderer.domElement);
const portrait = new THREE.PerspectiveCamera(19, 1, 0.05, 30);
portrait.position.set(0, 1.39, 1.06);
portrait.lookAt(0, 1.375, 0.1);
const studio = new THREE.PerspectiveCamera(42, 1, 0.05, 40);
studio.position.set(3.2, 2.4, 4);
const orbit = new OrbitControls(
  studio,
  document.querySelector("#studio .viewport"),
);
orbit.target.set(0, 1.15, 0.35);
orbit.update();
orbit.addEventListener("change", requestRender);
let inspection = "perspective",
  viewMode = "both";
const headRig = new THREE.Group();
scene.add(headRig);
const headRotation = new THREE.Euler();
let headMesh = null,
  restPositions = null;
const feather = { x: 0, y: 0 };
const targetPosition = new THREE.Vector3();
const targetMarker = new THREE.Mesh(
  new THREE.SphereGeometry(0.012, 12, 8),
  new THREE.MeshBasicMaterial({ color: "#e4ae65" }),
);
targetMarker.layers.set(1);
scene.add(targetMarker);
function surface(color, roughness = 0.82) {
  return new THREE.MeshStandardMaterial({ color, roughness });
}
function plane(color, width, height, y, z, rotate = 0) {
  const mesh = new THREE.Mesh(
    new THREE.PlaneGeometry(width, height),
    surface(color),
  );
  mesh.position.set(0, y, z);
  mesh.rotation.x = rotate;
  mesh.receiveShadow = true;
  scene.add(mesh);
  return mesh;
}
plane("#5c6060", 16, 16, 0, 0, -Math.PI / 2);
const backdrop = plane("#696966", 8, 5, 2, -1.1);
const ambientLight = new THREE.AmbientLight("#ffffff", 0.035);
scene.add(ambientLight);
const grid = new THREE.GridHelper(8, 16, "#74837d", "#515753");
grid.position.y = 0.003;
grid.layers.set(1);
scene.add(grid);
studio.layers.enable(1);
const cameraHelper = new THREE.CameraHelper(portrait);
cameraHelper.layers.set(1);
scene.add(cameraHelper);
const mount = new THREE.Group();
scene.add(mount);
const box = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 0.075), [
  ...Array.from(
    { length: 4 },
    () => new THREE.MeshBasicMaterial({ color: "#5d6563" }),
  ),
  new THREE.MeshBasicMaterial({ color: "#ece7d9" }),
  new THREE.MeshBasicMaterial({ color: "#222528" }),
]);
box.layers.set(1);
mount.add(box);
const transform = new TransformControls(
  studio,
  document.querySelector("#studio .viewport"),
);
transform.attach(mount);
transform.setSize(0.75);
const gizmo = transform.getHelper();
gizmo.traverse((o) => o.layers.set(1));
transform.getRaycaster().layers.enable(1);
scene.add(gizmo);
transform.enabled = false;
gizmo.visible = false;
transform.addEventListener("dragging-changed", (e) => {
  orbit.enabled = !e.value && inspection === "perspective";
});
transform.addEventListener("objectChange", () => {
  synchronize();
  updateLight();
});
const dimensions = { width: 0.65, height: 0.85, yaw: 0, pitch: 0 };
const samples = [];
let modelTriangles = 0;
function addSamples(count) {
  while (samples.length) {
    const light = samples.pop();
    scene.remove(light, light.target);
    light.dispose();
  }
  for (let i = 0; i < count; i++) {
    const light = new THREE.SpotLight("#ffffff", 1, 12, Math.PI / 3, 0.88, 2);
    light.castShadow = true;
    light.shadow.mapSize.set(512, 512);
    light.shadow.camera.near = 0.04;
    light.shadow.camera.far = 8;
    light.shadow.focus = 0.66;
    light.shadow.bias = -0.0002;
    light.shadow.normalBias = 0.001;
    scene.add(light, light.target);
    samples.push(light);
  }
  updateLight();
}
function updateLight() {
  if (byId("auto-aim").checked) {
    const target =
      byId("target").value === "body"
        ? new THREE.Vector3(0, 1.26, 0.1)
        : byId("target").value === "manual"
          ? new THREE.Vector3(
              Number(byId("target-x").value),
              Number(byId("target-y").value),
              0.12,
            )
          : face;
    targetPosition.copy(target);
    [dimensions.yaw, dimensions.pitch] = directionAngles(
      target.clone().sub(mount.position),
    );
    dimensions.yaw += feather.x;
    dimensions.pitch += feather.y;
  }
  const { width, height, yaw, pitch } = dimensions;
  const direction = new THREE.Vector3(
    Math.sin(rad(yaw)) * Math.cos(rad(pitch)),
    Math.sin(rad(pitch)),
    Math.cos(rad(yaw)) * Math.cos(rad(pitch)),
  );
  mount.quaternion.setFromRotationMatrix(
    new THREE.Matrix4().lookAt(
      direction,
      new THREE.Vector3(),
      new THREE.Vector3(0, 1, 0),
    ),
  );
  box.scale.set(width, height, 1);
  const side = Math.sqrt(samples.length);
  const output = Number(byId("power").value);
  byId("power-value").value = output.toFixed(2);
  targetMarker.position.copy(targetPosition);
  targetMarker.visible = byId("target").value === "manual";
  samples.forEach((light, i) => {
    const x = (((i % side) + 0.5) / side - 0.5) * width;
    const y = ((Math.floor(i / side) + 0.5) / side - 0.5) * height;
    light.position.copy(
      new THREE.Vector3(x, y, 0)
        .applyQuaternion(mount.quaternion)
        .add(mount.position),
    );
    light.target.position.copy(light.position).addScaledVector(direction, 2);
    light.intensity = (output * 7) / samples.length;
  });
  dirtyShadows = true;
  synchronize();
  requestRender();
}
function rad(n) {
  return THREE.MathUtils.degToRad(n);
}
function degrees(n) {
  return THREE.MathUtils.radToDeg(n);
}
function directionAngles(vector) {
  return [
    degrees(Math.atan2(vector.x, vector.z)),
    degrees(Math.atan2(vector.y, Math.hypot(vector.x, vector.z))),
  ];
}
function aim() {
  [dimensions.yaw, dimensions.pitch] = directionAngles(
    face.clone().sub(mount.position),
  );
  synchronize();
  updateLight();
}
function setPolar(angle, elevation, distance) {
  const a = rad(angle),
    e = rad(elevation);
  mount.position
    .copy(face)
    .add(
      new THREE.Vector3(
        Math.sin(a) * Math.cos(e),
        Math.sin(e),
        Math.cos(a) * Math.cos(e),
      ).multiplyScalar(distance),
    );
}
function polar() {
  const relative = mount.position.clone().sub(face);
  return [...directionAngles(relative), relative.length()];
}
function numberFields(container, defs, change) {
  for (const [id, title, min, max, step] of defs) {
    const label = document.createElement("label");
    label.textContent = title;
    const input = Object.assign(document.createElement("input"), {
      id,
      type: "number",
      min,
      max,
      step,
    });
    label.append(input);
    byId(container).append(label);
    input.addEventListener("change", () => {
      if (input.value !== "" && Number.isFinite(input.valueAsNumber))
        change(id, THREE.MathUtils.clamp(input.valueAsNumber, min, max));
      synchronize();
      updateLight();
    });
  }
}
numberFields(
  "position",
  [
    ["x", "X", -6, 6, 0.01],
    ["y", "Y", 0.1, 5, 0.01],
    ["z", "Z", -6, 6, 0.01],
  ],
  (axis, n) => (mount.position[axis] = n),
);
const polarKeys = ["azimuth", "elevation", "distance"];
numberFields(
  "polar",
  [
    ["azimuth", "Azimuth °", -180, 180, 1],
    ["elevation", "Elevation °", -85, 85, 1],
    ["distance", "Distance m", 0.15, 8, 0.01],
  ],
  (key, n) => {
    const values = polar();
    values[polarKeys.indexOf(key)] = n;
    setPolar(...values);
  },
);
numberFields(
  "modifier",
  [
    ["yaw", "Aim yaw °", -180, 180, 1],
    ["pitch", "Aim pitch °", -85, 85, 1],
  ],
  (key, n) => {
    dimensions[key] = n;
    byId("auto-aim").checked = false;
  },
);
function eyeLevel() {
  return new THREE.Vector3(0, 1.395, 0.1125)
    .sub(new THREE.Vector3(0, 1.3, 0.09))
    .applyEuler(headRotation)
    .add(new THREE.Vector3(0, 1.3, 0.09)).y;
}
function synchronize() {
  const [azimuth, elevation, distance] = polar();
  for (const [key, value] of Object.entries({
    x: mount.position.x,
    y: mount.position.y,
    z: mount.position.z,
    azimuth,
    elevation,
    distance,
    ...dimensions,
  })) {
    if (byId(key)) byId(key).value = Number(value.toFixed(3));
  }
  for (const [id, value] of [["sweep", azimuth], ["raise", (mount.position.y - eyeLevel()) * 100], ["reach", distance]]) {
    const input = byId(id);
    input.min = Math.min(Number(input.min), Math.floor(value));
    input.max = Math.max(Number(input.max), Math.ceil(value));
    input.value = value;
  }
  byId("measurements").textContent =
    `Light ${mount.position.y.toFixed(2)} m above floor · ${((mount.position.y - eyeLevel()) * 100).toFixed(0)} cm from eye level · ${distance.toFixed(2)} m from face · ${azimuth.toFixed(0)}° around subject · ${dimensions.width.toFixed(2)} × ${dimensions.height.toFixed(2)} m modifier`;
  document.querySelectorAll("input[type=range]").forEach((input) => {
    const output = byId(input.id + "-value");
    if (output) output.value = Number(input.value).toFixed(2);
  });
  const around =
    Math.abs(azimuth) < 0.5
      ? "Centred"
      : Math.abs(azimuth).toFixed(0) +
        "° camera-" +
        (azimuth < 0 ? "left" : "right");
  byId("sweep-value").value = around;
  const above = (mount.position.y - eyeLevel()) * 100;
  byId("raise-value").value =
    Math.abs(above).toFixed(0) +
    " cm " +
    (above >= 0 ? "above eyes" : "below eyes");
  byId("reach-value").value = distance.toFixed(2) + " m from face";
  positionHandles();
  document.dispatchEvent(new Event("studio-change"));
}
const presets = {
  frontal: {
    values: [8, 14, 1.1, 0.75, 0.9],
    head: 0,
    text: "Soft frontal target. Keep the source near the camera axis and inspect the shallow nose and chin shadows. If eye sockets become dark, lower the source.",
  },
  rembrandt: {
    values: [48, 23, 1.08, 0.32, 0.42],
    head: 0,
    text: "Rembrandt target, awaiting photographic validation. Watch the nose shadow approach the cheek shadow and look for a lit triangle below the far eye. Adjust angle and height in small steps.",
  },
  loop: {
    values: [28, 22, 1.1, 0.45, 0.6],
    head: 0,
    text: "Loop target, awaiting validation. Look for a short sideways nose shadow that stays separate from the cheek shadow. Excess angle can join them.",
  },
  butterfly: {
    values: [0, 24, 1.1, 0.5, 0.65],
    head: 0,
    text: "Butterfly target, awaiting validation. Inspect a roughly centred shadow below the nose. Excess height darkens the eyes. Safe home setups may need a near-frontal alternative.",
  },
  split: {
    values: [88, 9, 1.12, 0.34, 0.64],
    head: 0,
    text: "Split target. Watch the lit/shadow division near the nose bridge. A large source wraps light across the centre line.",
  },
  short: {
    values: [-45, 20, 1.1, 0.46, 0.6],
    head: -20,
    text: "Short-side target, awaiting validation. Turn the face toward the key so the narrower visible cheek is lit. The camera sees more of the shadowed cheek. This relationship can combine with loop or Rembrandt.",
  },
  broad: {
    values: [40, 20, 1.1, 0.46, 0.6],
    head: -20,
    text: "Broad-side target, awaiting validation. Keep the same head turn as Short and move the light to illuminate the broader camera-facing cheek. Identify the cheek relationship before judging the nose pattern.",
  },
  "low-key": {
    values: [50, 25, 1.1, 0.4, 0.6],
    head: 0,
    text: "Low-key tonal target. Use dark background treatment and low ambient with deliberate facial exposure. Low-key can combine with short, loop, split or Rembrandt geometry.",
  },
};
function preset(name) {
  byId("preset").value = name;
  const definition = presets[name];
  const [angle, elevation, distance, width, height] = definition.values;
  setPolar(angle, elevation, distance);
  Object.assign(dimensions, { width, height });
  byId("head-turn").value = definition.head;
  byId("head-chin").value = 0;
  byId("head-tilt").value = 0;
  updateHead();
  feather.x = feather.y = 0;
  byId("feather-x").value = 0;
  byId("feather-y").value = 0;
  byId("auto-aim").checked = true;
  byId("target").value = "face";
  byId("ambient").value = name === "low-key" ? 0 : 0.035;
  ambientLight.intensity = Number(byId("ambient").value);
  byId("power").value = name === "low-key" ? 0.75 : 0.9;
  backdrop.material.color.set(name === "low-key" ? "#161819" : "#696969");
  byId("background-color").value = name === "low-key" ? "#161819" : "#696969";
  byId("background-preset").value = name === "low-key" ? "custom" : "#696969";
  byId("guidance").textContent = definition.text;
  aim();
}
byId("preset").onchange = (event) => preset(event.target.value);
byId("reset-preset").onclick = () => preset(byId("preset").value);
byId("aim").onclick = () => {
  byId("auto-aim").checked = true;
  byId("target").value = "face";
  feather.x = feather.y = 0;
  byId("feather-x").value = byId("feather-y").value = 0;
  aim();
};
for (const id of ["auto-aim", "target", "target-x", "target-y"])
  byId(id).oninput = () => {
    updateLight();
    synchronize();
  };
byId("sweep").oninput = (event) => {
  const [, elevation, distance] = polar();
  setPolar(Number(event.target.value), elevation, distance);
  synchronize();
  updateLight();
};
byId("raise").oninput = (event) => {
  mount.position.y = eyeLevel() + Number(event.target.value) / 100;
  synchronize();
  updateLight();
};
byId("reach").oninput = (event) => {
  const [angle, elevation] = polar();
  setPolar(angle, elevation, Number(event.target.value));
  synchronize();
  updateLight();
};
for (const key of ["width", "height"])
  byId(key).oninput = (event) => {
    dimensions[key] = Number(event.target.value);
    synchronize();
    updateLight();
  };
for (const key of ["x", "y"])
  byId("feather-" + key).oninput = (event) => {
    feather[key] = Number(event.target.value);
    updateLight();
    synchronize();
  };
byId("power").oninput = () => {
  synchronize();
  updateLight();
};
byId("quality").onchange = (event) => addSamples(Number(event.target.value));
function setView(mode) {
  if (mode === "both" || mode === "portrait") {
    viewMode = mode;
  } else {
    inspection = mode;
    viewMode = "both";
  }
  byId("portrait").hidden = false;
  byId("studio").hidden = viewMode === "portrait";
  orbit.enabled = inspection === "perspective";
  const positions = {
    perspective: [1.7, 1.95, 2.5],
    top: [0, 3.6, 0.3],
    side: [2.8, 1.4, 0.12],
    front: [0, 1.4, 2.7],
  };
  studio.up.set(0, 1, 0);
  if (inspection === "top") studio.up.set(0, 0, -1);
  studio.position.set(...positions[inspection]);
  orbit.target.set(0, 1.3, 0.12);
  studio.lookAt(orbit.target);
  orbit.update();
  byId("studio-title").textContent = inspection + " inspection";
  requestRender();
}
for (const button of document.querySelectorAll("[data-view]"))
  button.onclick = () => setView(button.dataset.view);
byId("reset-view").onclick = () => setView("perspective");
byId("full-portrait").onclick = () => {
  document.body.classList.toggle("expanded");
  setView(document.body.classList.contains("expanded") ? "portrait" : "both");
  byId("full-portrait").textContent = document.body.classList.contains(
    "expanded",
  )
    ? "Return to combined"
    : "Expand portrait";
};
byId("gizmo").onchange = (event) => {
  transform.enabled = event.target.checked;
  gizmo.visible = event.target.checked;
  requestRender();
};
byId("equipment").onchange = () => {
  const mode = byId("equipment").value;
  for (const material of box.material) {
    material.wireframe = mode === "outline";
    material.transparent = mode === "translucent";
    material.opacity = mode === "translucent" ? 0.22 : 1;
    material.depthWrite = mode !== "translucent";
  }
  requestRender();
};
function padBounds() {
  return {
    extent: Math.max(
      2,
      Math.abs(mount.position.x) + 0.3,
      Math.abs(portrait.position.x) + 0.3,
    ),
    near: Math.max(2.5, mount.position.z + 0.3, portrait.position.z + 0.3),
    far: Math.min(-1.5, backdrop.position.z - 0.2),
    top: Math.max(2.7, mount.position.y + 0.3),
  };
}
function padProject(side, bounds = padBounds()) {
  return (point) =>
    side
      ? [
          (point[2] - bounds.far) / (bounds.near - bounds.far),
          (bounds.top - point[1]) / bounds.top,
        ]
      : [
          (point[0] + bounds.extent) / (2 * bounds.extent),
          (bounds.near - point[2]) / (bounds.near - bounds.far),
        ];
}
function positionHandles() {
  const direction = new THREE.Vector3(
    Math.sin(rad(dimensions.yaw)) * Math.cos(rad(dimensions.pitch)),
    Math.sin(rad(dimensions.pitch)),
    Math.cos(rad(dimensions.yaw)) * Math.cos(rad(dimensions.pitch)),
  );
  const state = {
    position: mount.position.toArray(),
    face: [face.x, eyeLevel(), face.z],
    camera: portrait.position.toArray(),
    backgroundZ: backdrop.position.z,
    directionEnd: mount.position
      .clone()
      .addScaledVector(direction, 0.5)
      .toArray(),
  };
  for (const [id, side] of [
    ["top-pad", false],
    ["side-pad", true],
  ]) {
    const pad = byId(id);
    if (!pad) return;
    const project = padProject(side),
      point = project(state.position);
    pad.querySelector("button").style.left = point[0] * 100 + "%";
    pad.querySelector("button").style.top = point[1] * 100 + "%";
    paintPad(pad, project, state, side);
  }
}
for (const id of ["top-pad", "side-pad"]) {
  const pad = byId(id);
  let dragging = false,
    dragBounds;
  const move = (event) => {
    const rect = pad.getBoundingClientRect();
    const x = THREE.MathUtils.clamp(
        (event.clientX - rect.left) / rect.width,
        0,
        1,
      ),
      y = THREE.MathUtils.clamp((event.clientY - rect.top) / rect.height, 0, 1);
    if (id === "top-pad") {
      mount.position.x = x * 2 * dragBounds.extent - dragBounds.extent;
      mount.position.z =
        dragBounds.near - y * (dragBounds.near - dragBounds.far);
    } else {
      mount.position.z =
        dragBounds.far + x * (dragBounds.near - dragBounds.far);
      mount.position.y = dragBounds.top * (1 - y);
    }
    synchronize();
    updateLight();
  };
  pad.onpointerdown = (event) => {
    dragging = true;
    dragBounds = padBounds();
    pad.setPointerCapture(event.pointerId);
    event.preventDefault();
    move(event);
  };
  pad.onpointermove = (event) => {
    if (dragging) move(event);
  };
  pad.onpointerup = pad.onpointercancel = () => (dragging = false);
}
function updateCamera() {
  portrait.position.set(
    Number(byId("camera-x").value),
    Number(byId("camera-y").value),
    Number(byId("camera-distance").value),
  );
  portrait.fov = Number(byId("camera-fov").value);
  portrait.lookAt(face);
  cameraHelper.update();
  requestRender();
  synchronize();
}
for (const key of ["camera-x", "camera-y", "camera-distance", "camera-fov"])
  byId(key).oninput = updateCamera;
byId("aim-camera").onclick = updateCamera;
byId("reset-camera").onclick = () => {
  for (const [key, value] of Object.entries({
    "camera-x": 0,
    "camera-y": 1.39,
    "camera-distance": 1.06,
    "camera-fov": 19,
  }))
    byId(key).value = value;
  updateCamera();
};
function updateHead() {
  headRotation.set(
    rad(Number(byId("head-chin").value)),
    rad(Number(byId("head-turn").value)),
    rad(Number(byId("head-tilt").value)),
    "YXZ",
  );
  const pivot = new THREE.Vector3(0, 1.3, 0.09),
    q = new THREE.Quaternion().setFromEuler(headRotation);
  if (headMesh && restPositions) {
    const attribute = headMesh.geometry.attributes.position,
      point = new THREE.Vector3();
    for (let i = 0; i < attribute.count; i++) {
      point.fromArray(restPositions, i * 3);
      const weight = THREE.MathUtils.smoothstep(point.y, 1.28, 1.36);
      const changed = point.clone().sub(pivot).applyQuaternion(q).add(pivot);
      point.lerp(changed, weight);
      attribute.setXYZ(i, point.x, point.y, point.z);
    }
    attribute.needsUpdate = true;
    headMesh.geometry.computeVertexNormals();
    headMesh.geometry.computeBoundingSphere();
  }
  headRig.position.copy(pivot);
  headRig.quaternion.copy(q);
  for (const child of headRig.children) {
    child.position.copy(child.userData.restPosition).sub(pivot);
  }
  dirtyShadows = true;
  requestRender();
}
for (const key of ["head-turn", "head-chin", "head-tilt"])
  byId(key).oninput = () => {
    updateHead();
    synchronize();
    updateLight();
  };
byId("exposure").oninput = (event) => {
  renderer.toneMappingExposure = Number(event.target.value);
  synchronize();
  requestRender();
};
byId("ambient").oninput = (event) => {
  ambientLight.intensity = Number(event.target.value);
  synchronize();
  requestRender();
};
let settlingTimer;
for (const input of document.querySelectorAll("input[type=range]"))
  input.addEventListener("input", () => {
    if (!byId("adaptive").checked) return;
    renderer.setPixelRatio(0.75);
    clearTimeout(settlingTimer);
    settlingTimer = setTimeout(() => {
      renderer.setPixelRatio(Math.min(devicePixelRatio, 1.35));
      requestRender();
    }, 300);
  });
byId("diag").onchange = () => {
  byId("diagnostics").hidden = !byId("diag").checked;
  requestRender();
};
let scheduled = false,
  dirtyShadows = true,
  bench = null,
  result = "",
  lastFrameMs = 0,
  lastDrawTime = 0,
  interactionFps = 0;
let suspended = false;
function requestRender() {
  if (suspended || document.hidden) return;
  if (!scheduled) {
    scheduled = true;
    requestAnimationFrame(draw);
  }
}
function draw(now) {
  if (suspended || document.hidden) {scheduled=false;return;}
  const frameStart = performance.now();
  interactionFps =
    lastDrawTime && now - lastDrawTime < 1000 ? 1000 / (now - lastDrawTime) : 0;
  lastDrawTime = now;
  scheduled = false;
  if (bench) {
    bench.first ??= now;
    const elapsed = now - bench.first;
    if (elapsed >= 3000) {
      result = `Movement: ${((bench.frames * 1000) / elapsed).toFixed(1)} fps · ${bench.frames} frames`;
      bench = null;
      byId("benchmark").disabled = false;
    } else {
      const angle = Math.sin(elapsed / 480) * 55 + 20;
      setPolar(angle, 20, 1.1);
      // Deliberate tracking for the benchmark so repeated runs use identical aiming.
      aim();
      bench.frames++;
    }
  }
  const views = byId("views").getBoundingClientRect();
  const width = Math.round(views.width),
    height = Math.round(views.height);
  const size = renderer.getSize(new THREE.Vector2());
  if (size.x !== width || size.y !== height)
    renderer.setSize(width, height, false);
  renderer.setScissorTest(false);
  renderer.setClearColor(0, 0);
  renderer.clear();
  renderer.setScissorTest(true);
  renderer.shadowMap.needsUpdate = dirtyShadows;
  for (const [id, camera] of [
    ["portrait", portrait],
    ["studio", studio],
  ]) {
    if (byId(id).hidden) continue;
    const rect =
      id === "portrait"
        ? portraitRectangle()
        : document.querySelector("#studio .viewport").getBoundingClientRect();
    const x = rect.left - views.left,
      y = views.bottom - rect.bottom;
    camera.aspect = rect.width / rect.height;
    camera.updateProjectionMatrix();
    if (id === "portrait") cameraHelper.update();
    renderer.setViewport(x, y, rect.width, rect.height);
    renderer.setScissor(x, y, rect.width, rect.height);
    renderer.render(scene, camera);
  }
  dirtyShadows = false;
  lastFrameMs = performance.now() - frameStart;
  if (byId("diag").checked) {
    const gl = renderer.getContext(),
      extension = gl.getExtension("WEBGL_debug_renderer_info");
    const gpu = extension
      ? gl.getParameter(extension.UNMASKED_RENDERER_WEBGL)
      : "Renderer details unavailable";
    byId("diagnostics").textContent =
      `WebGL 2 · DPR ${renderer.getPixelRatio()} · ${width} × ${height} CSS px\n${gpu}\n${modelTriangles.toLocaleString()} bust triangles · ${samples.length} × 512² shadow maps\n${viewMode} · ${samples.length} samples · exposure ${renderer.toneMappingExposure.toFixed(2)} · CPU submission ${lastFrameMs.toFixed(1)} ms · interaction cadence ${interactionFps.toFixed(1)} fps\n${result || "Run the movement test to measure frame throughput."}`;
  }
  if (bench) requestRender();
}
byId("benchmark").onclick = () => {
  result = "Measuring…";
  bench = { frames: 0 };
  byId("benchmark").disabled = true;
  byId("diag").checked = true;
  byId("diag").onchange();
};
new ResizeObserver(() => {
  positionHandles();
  requestRender();
}).observe(byId("views"));
try {
  const { scene: model } = await new GLTFLoader().loadAsync(
    new URL("./assets/bust.glb", import.meta.url).href,
  );
  model.traverse((o) => {
    if (!o.isMesh) return;
    const material = new THREE.MeshPhysicalMaterial({
      color: "#bc9681",
      roughness: 0.72,
      ior: 1.4,
      specularIntensity: 0.4,
    });
    const size = 128,
      data = new Uint8Array(size * size * 4);
    let random = 19;
    for (let i = 0; i < size * size; i++) {
      random = (Math.imul(random, 1664525) + 1013904223) | 0;
      const shade = 190 + ((random >>> 24) % 45);
      data.set([shade, shade, shade, 255], i * 4);
    }
    const grain = new THREE.DataTexture(data, size, size);
    grain.wrapS = grain.wrapT = THREE.RepeatWrapping;
    grain.repeat.set(28, 28);
    grain.needsUpdate = true;
    material.roughnessMap = grain;
    material.bumpMap = grain;
    material.bumpScale = 0.00006;
    const positions = o.geometry.attributes.position,
      colors = new Float32Array(positions.count * 3);
    const skinColor = new THREE.Color("#bc9681"),
      shirtColor = new THREE.Color("#38413d");
    for (let i = 0; i < positions.count; i++) {
      const color = shirtColor
        .clone()
        .lerp(
          skinColor,
          THREE.MathUtils.smoothstep(positions.getY(i), 1.25, 1.28),
        );
      color.toArray(colors, i * 3);
    }
    o.geometry.setAttribute("color", new THREE.BufferAttribute(colors, 3));
    material.color.set("#ffffff");
    material.vertexColors = true;
    o.material = material;
    headMesh = o;
    restPositions = o.geometry.attributes.position.array.slice();
    o.castShadow = true;
    o.receiveShadow = true;
    modelTriangles +=
      (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3;
  });
  scene.add(model);
  // Approximate ocular inserts placed near MakeHuman eye-joint markers.
  const irisTexture = new THREE.TextureLoader().load(
    new URL("./assets/brown-eye.png", import.meta.url).href,
    requestRender,
  );
  irisTexture.colorSpace = THREE.SRGBColorSpace;
  for (const x of [-0.0276, 0.0276]) {
    const eye = new THREE.Mesh(
      new THREE.SphereGeometry(0.0115, 24, 16),
      new THREE.MeshPhysicalMaterial({
        color: "#77736b",
        roughness: 0.2,
        ior: 1.38,
        specularIntensity: 0.45,
        clearcoat: 0.3,
        clearcoatRoughness: 0.12,
      }),
    );
    eye.position.set(x, 1.395, 0.1125);
    eye.receiveShadow = true;
    eye.userData.restPosition = eye.position.clone();
    headRig.add(eye);
    const irisGeometry = new THREE.SphereGeometry(0.0049, 32, 16).scale(
      1,
      1,
      0.16,
    );
    const uv = irisGeometry.attributes.uv;
    for (let i = 0; i < uv.count; i++)
      uv.setXY(
        i,
        0.708 + (irisGeometry.attributes.position.getX(i) / 0.0098) * 0.24,
        0.701 + (irisGeometry.attributes.position.getY(i) / 0.0098) * 0.24,
      );
    const iris = new THREE.Mesh(
      irisGeometry,
      new THREE.MeshPhysicalMaterial({
        map: irisTexture,
        color: "#68938a", // restrained brown tint reduces the source texture's excessive red chroma
        roughness: 0.55,
        specularIntensity: 0.08,
        clearcoat: 0.06,
        clearcoatRoughness: 0.35,
      }),
    );
    iris.position.set(x, 1.395, 0.1243);
    iris.receiveShadow = true;
    iris.userData.restPosition = iris.position.clone();
    headRig.add(iris);
  }
  byId("status").textContent =
    "Lighting targets remain illustrative. Simulated relative power requires physical recalibration.";
} catch (error) {
  byId("status").textContent =
    "The local model could not load: " + error.message;
}
preset("frontal");
addSamples(4);
setView("both");
byId("equipment").onchange();
updateCamera();

// Read-only diagnostics support controlled comparisons and device investigation.
window.studioExperiment = {
  snapshot: () => ({
    position: mount.position.toArray(),
    face: face.toArray(),
    polar: polar(),
    aim: [dimensions.yaw, dimensions.pitch],
    feather: { ...feather },
    automatic: byId("auto-aim").checked,
    camera: portrait.position.toArray(),
    fov: portrait.fov,
    head: [headRotation.x, headRotation.y, headRotation.z],
    exposure: renderer.toneMappingExposure,
    power: Number(byId("power").value),
    samples: samples.length,
    dimensions: { ...dimensions },
    triangles: modelTriangles,
    material: "physical skin with procedural roughness and micro bump",
    vertexY: headMesh
      ? [
          Math.min(
            ...headMesh.geometry.attributes.position.array.filter(
              (_, i) => i % 3 === 1,
            ),
          ),
          Math.max(
            ...headMesh.geometry.attributes.position.array.filter(
              (_, i) => i % 3 === 1,
            ),
          ),
        ]
      : [],
  }),
};

function portraitRectangle() {
  const rect = document
    .querySelector("#portrait .viewport")
    .getBoundingClientRect();
  let width = Math.min(rect.width, rect.height * 0.8),
    height = width / 0.8;
  return {
    left: rect.left + (rect.width - width) / 2,
    right: rect.left + (rect.width + width) / 2,
    top: rect.top + (rect.height - height) / 2,
    bottom: rect.top + (rect.height + height) / 2,
    width,
    height,
  };
}
const configurationInputs = [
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
function captureConfiguration() {
  return {
    schemaVersion: 1,
    lightingStyle: byId("preset").value,
    light: {
      position: mount.position.toArray(),
      orientation: [dimensions.yaw, dimensions.pitch],
      eyeLevel: eyeLevel(),
      eyeRelativeHeight: mount.position.y - eyeLevel(),
      distance: polar()[2],
      modifier: { width: dimensions.width, height: dimensions.height },
    },
    inputs: Object.fromEntries(
      configurationInputs.map((id) => [
        id,
        byId(id).type === "checkbox" ? byId(id).checked : byId(id).value,
      ]),
    ),
  };
}
function backgroundChanged() {
  backdrop.material.color.set(byId("background-color").value);
  backdrop.position.z = face.z - Number(byId("background-distance").value);
  byId("background-distance-value").value =
    Number(byId("background-distance").value).toFixed(2) + " m";
  dirtyShadows = true;
  synchronize();
  requestRender();
}
byId("background-preset").onchange = (event) => {
  if (event.target.value !== "custom") {
    byId("background-color").value = event.target.value;
    backgroundChanged();
  }
};
byId("background-color").oninput = () => {
  byId("background-preset").value = "custom";
  backgroundChanged();
};
byId("background-distance").oninput = backgroundChanged;
function applyConfiguration(configuration) {
  for (const [id, value] of Object.entries(configuration.inputs)) {
    if (id === "equipment") continue;
    const input = byId(id);
    if (input.type === "checkbox") input.checked = value;
    else input.value = value;
  }
  mount.position.fromArray(configuration.light.position);
  Object.assign(dimensions, configuration.light.modifier);
  [dimensions.yaw, dimensions.pitch] = configuration.light.orientation;
  feather.x = Number(byId("feather-x").value);
  feather.y = Number(byId("feather-y").value);
  byId("preset").value = configuration.lightingStyle;
  updateHead();
  updateCamera();
  renderer.toneMappingExposure = Number(byId("exposure").value);
  ambientLight.intensity = Number(byId("ambient").value);
  backgroundChanged();
  addSamples(Number(byId("quality").value));
  byId("equipment").onchange();
  updateLight();
  synchronize();
  byId("guidance").textContent =
    presets[configuration.lightingStyle]?.text || "Personal lighting recipe.";
}
async function portraitThumbnail() {
  if (bench)
    throw new Error(
      "Wait for the movement test to finish before saving a recipe",
    );
  draw(performance.now());
  const rect = portraitRectangle(),
    bounds = byId("views").getBoundingClientRect(),
    ratio = renderer.getPixelRatio();
  const canvas = document.createElement("canvas");
  canvas.width = 320;
  canvas.height = 400;
  canvas
    .getContext("2d")
    .drawImage(
      renderer.domElement,
      (rect.left - bounds.left) * ratio,
      (rect.top - bounds.top) * ratio,
      rect.width * ratio,
      rect.height * ratio,
      0,
      0,
      320,
      400,
    );
  return canvas.toDataURL("image/jpeg", 0.84);
}

function prop(geometry, position, scale, color) {
  const mesh = new THREE.Mesh(geometry, new THREE.MeshBasicMaterial({ color }));
  mesh.position.set(...position);
  mesh.scale.set(...scale);
  mesh.layers.set(1);
  scene.add(mesh);
  return mesh;
}
prop(
  new THREE.CylinderGeometry(0.13, 0.16, 0.48, 16),
  [0, 0.96, 0.04],
  [1, 1, 1],
  "#38463f",
);
prop(
  new THREE.CylinderGeometry(0.18, 0.18, 0.04, 24),
  [0, 0.7, 0.04],
  [1, 1, 1],
  "#796551",
);
for (const x of [-0.11, 0.11]) {
  prop(
    new THREE.CylinderGeometry(0.018, 0.018, 0.68, 8),
    [x, 0.34, 0.04],
    [1, 1, 1],
    "#796551",
  );
}
const stand = prop(
  new THREE.CylinderGeometry(0.012, 0.012, 1, 8),
  [0, 0.5, 0],
  [1, 1, 1],
  "#96a39a",
);
document.addEventListener("studio-change", () => {
  stand.position.set(mount.position.x, mount.position.y / 2, mount.position.z);
  stand.scale.y = mount.position.y;
});
backgroundChanged();
const companion = await installCompanion({
  capture: captureConfiguration,
  apply: applyConfiguration,
  thumbnail: portraitThumbnail,
  pads: () => ({
    top: byId("top-pad").querySelector("canvas").toDataURL(),
    side: byId("side-pad").querySelector("canvas").toDataURL(),
  }),
  measurements: () => byId("measurements").textContent,
});
window.studioExperiment.configuration = captureConfiguration;

installIntegration({capture:captureConfiguration, apply:applyConfiguration, preset, companion,
 suspend(){suspended=true;bench=null;byId("benchmark").disabled=false;},
 resume(){suspended=false;requestRender();}});
window.addEventListener('pagehide',event=>{if(event.persisted){suspended=true;return;}orbit.dispose();transform.dispose();scene.traverse(o=>{o.geometry?.dispose();const materials=Array.isArray(o.material)?o.material:[o.material];for(const m of materials)if(m){for(const value of Object.values(m))if(value?.isTexture)value.dispose();m.dispose();}});for(const l of samples)l.dispose();renderer.dispose();});
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&!suspended)requestRender();});

window.addEventListener('pageshow',event=>{if(event.persisted&&!window.frameElement?.parentElement.hidden){suspended=false;requestRender();}});
