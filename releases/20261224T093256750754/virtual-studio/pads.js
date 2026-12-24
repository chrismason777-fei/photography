export function paintPad(pad, project, state, side) {
  const canvas = pad.querySelector("canvas");
  if (!canvas) return;
  const width = pad.clientWidth || 280,
    height = pad.clientHeight || 160;
  canvas.width = width * 2;
  canvas.height = height * 2;
  const c = canvas.getContext("2d");
  c.scale(2, 2);
  c.fillStyle = "#24322c";
  c.fillRect(0, 0, width, height);
  function point(position) {
    const p = project(position);
    return [p[0] * width, p[1] * height];
  }
  function line(a, b, color) {
    c.strokeStyle = color;
    c.beginPath();
    c.moveTo(...point(a));
    c.lineTo(...point(b));
    c.stroke();
  }
  function mark(position, label, color) {
    const [x, y] = point(position);
    c.fillStyle = color;
    c.beginPath();
    c.arc(x, y, 4, 0, Math.PI * 2);
    c.fill();
    c.font = "11px system-ui";
    c.fillText(
      label,
      Math.max(3, Math.min(width - 65, x + 6)),
      Math.max(12, y - 7),
    );
  }
  c.lineWidth = 1;
  for (let n = -8; n <= 8; n += 0.5) {
    if (side) {
      line([0, n, -8], [0, n, 8], "#3e5046");
      line([0, -1, n], [0, 6, n], "#3e5046");
    } else {
      line([n, 0, -8], [n, 0, 8], "#3e5046");
      line([-8, 0, n], [8, 0, n], "#3e5046");
    }
  }
  if (side) {
    line([0, 0, -8], [0, 0, 8], "#adc7b5");
    line([0, state.face[1], -8], [0, state.face[1], 8], "#7a957f");
  }
  line(
    [-8, 0, state.backgroundZ],
    [8, side ? 4 : 0, state.backgroundZ],
    "#d6b071",
  );
  line(state.position, state.directionEnd, "#f1c15f");
  line(state.camera, state.face, "#779bb9");
  mark(state.face, side ? "Eyes" : "Subject", "#dfe8df");
  mark(state.camera, "Camera", "#8ab7db");
  c.fillStyle = "#d2dbd4";
  c.font = "10px system-ui";
  c.fillText(
    side
      ? "SIDE · 0.5 m grid · floor / eye line"
      : "TOP · 0.5 m grid · gold = background",
    5,
    height - 6,
  );
}
