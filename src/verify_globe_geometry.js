/**
 * Geometric check for the globe's horizon handling.
 *
 * The bug: countries straddling the horizon rendered as long spikes. Cause was
 * dropping far-side points and closing the polygon, so the path jumped straight
 * across the disk between two distant visible points.
 *
 * The test: project every country at many rotations and measure the longest
 * jump between consecutive points of a ring. A country spans at most ~2R on
 * screen, and adjacent vertices of a 110m-resolution outline are far closer
 * than that. Any jump approaching the globe diameter is a smear.
 */
const fs = require("fs");
const path = require("path");

const DATA = JSON.parse(fs.readFileSync(
  path.join(__dirname, "..", "data", "processed", "globe_data.json"), "utf8"));
const shapes = DATA.shapes;

const DEG = Math.PI / 180;
const R = 300, cx = 0, cy = 0;

function project(lon, lat, lam, phi, clamp) {
  const l = (lon - lam) * DEG, p = lat * DEG, p0 = phi * DEG;
  const c = Math.sin(p0) * Math.sin(p) + Math.cos(p0) * Math.cos(p) * Math.cos(l);
  let X = Math.cos(p) * Math.sin(l);
  let Y = -(Math.cos(p0) * Math.sin(p) - Math.sin(p0) * Math.cos(p) * Math.cos(l));
  if (c <= 0) {
    if (!clamp) return null;                 // old behaviour: drop it
    const d = Math.hypot(X, Y) || 1e-9; X /= d; Y /= d;
  }
  return [cx + R * X, cy + R * Y, c > 0];
}

function worstJump(clamp) {
  let worst = 0, where = "";
  let outside = 0;
  for (let lam = -180; lam < 180; lam += 15) {
    for (const phi of [-40, -15, 0, 15, 40]) {
      for (const iso in shapes) {
        for (const ring of shapes[iso]) {
          const pts = [];
          let anyVis = false;
          for (const c of ring) {
            const p = project(c[0], c[1], lam, phi, clamp);
            if (!p) continue;
            pts.push(p);
            if (p[2]) anyVis = true;
          }
          if (!anyVis || pts.length < 3) continue;
          for (const p of pts) if (Math.hypot(p[0] - cx, p[1] - cy) > R + 0.5) outside++;
          for (let i = 0; i < pts.length; i++) {
            const a = pts[i], b = pts[(i + 1) % pts.length];
            const d = Math.hypot(a[0] - b[0], a[1] - b[1]);
            if (d > worst) { worst = d; where = `${iso} at lam=${lam} phi=${phi}`; }
          }
        }
      }
    }
  }
  return { worst, where, outside };
}

console.log("Globe horizon geometry — longest jump between consecutive points");
console.log("(globe diameter = " + (2 * R) + "px; a jump near that size is a smear)\n");

const oldWay = worstJump(false);
const newWay = worstJump(true);

console.log(`  OLD (drop far-side points)   worst jump = ${oldWay.worst.toFixed(0)}px   ${oldWay.where}`);
console.log(`  NEW (clamp to the limb)      worst jump = ${newWay.worst.toFixed(0)}px   ${newWay.where}`);
console.log(`\n  points drawn outside the disk: old=${oldWay.outside}  new=${newWay.outside}`);

const LIMIT = R * 0.9;   // a jump over ~90% of the radius is not a real coastline
const improved = newWay.worst < oldWay.worst;
const acceptable = newWay.worst < LIMIT;

console.log(`\n  threshold for "smear": ${LIMIT.toFixed(0)}px`);
console.log(`  improved vs old : ${improved ? "YES" : "NO"}`);
console.log(`  under threshold : ${acceptable ? "YES" : "NO"}`);
console.log(acceptable ? "\nPASS — no smearing geometry remains" : "\nFAIL — long jumps still present");
process.exit(acceptable ? 0 : 1);
