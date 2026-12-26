import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync, existsSync, statSync } from "node:fs";
import { join } from "node:path";
const [source, assets] = process.argv.slice(2);
const methods = {
  "01": "F · GNM Body",
  "02": "E · InstantHMR",
  "03": "B1 · MPFB",
  "04": "D · TripoSR",
  "05": "C · 画像に合わせた既存モデル",
  "06": "B2 · MHR",
  "07": "A · MakeHumanの部分調整",
  "08": "F2 · GNM Bodyの体と顔を見本に合わせて修正",
};
const images = {};
for (const [id, description] of Object.entries(methods)) {
  const code = description.split(" ")[0];
  const views = {
    body: [0, 90, 180],
    turn: Array.from({ length: 24 }, (_, i) => i * 15).filter(
      (a) => ![0, 90, 180].includes(a),
    ),
    face: [0, 45, 90],
    flat: [0, 45, 90],
  };
  if (code !== "D") views.blink = views.mouth = views.face;
  for (const [kind, angles] of Object.entries(views))
    for (const angle of angles) {
      const revised = ["A", "B1", "B2", "C"].includes(code);
      for (const original of revised ? [true, false] : [false]) {
        const name = join(
          source,
          revised && !original ? "refit" : "",
          [code, kind, angle].join("-"),
        );
        const png = name + ".png",
          webp = name + ".webp";
        const image = readFileSync(png);
        const size = kind === "turn" ? 512 : 1024;
        if (image.readUInt32BE(16) !== size || image.readUInt32BE(20) !== size)
          throw Error(name);
        if (!existsSync(webp) || statSync(webp).mtimeMs < statSync(png).mtimeMs)
          execFileSync("cwebp", [
            "-quiet",
            "-q",
            kind === "turn" ? "89" : "96",
            png,
            "-o",
            webp,
          ]);
        images[(original ? "before-" : "") + [id, kind, angle].join("-")] =
          "data:image/webp;base64," + readFileSync(webp, "base64");
      }
    }
}
for (const ref of ["standing", "portrait", "daylight"])
  images[ref] =
    "data:image/jpeg;base64," +
    readFileSync(join(assets, "398/references", ref + ".jpg"), "base64");
for (const ref of [
  "front",
  "blink",
  "oblique",
  "profile",
  "side",
  "body",
  "rest",
])
  images[ref] =
    "data:image/jpeg;base64," +
    readFileSync(join(assets, "398/references/fit", ref + ".jpg"), "base64");
if (Object.keys(images).length !== 436) throw Error("Incomplete set");
const html = readFileSync(new URL("view.html", import.meta.url), "utf8")
  .replace("METHODS", () => JSON.stringify(methods))
  .replace("DATA", () => JSON.stringify(images));
writeFileSync(join(assets, "398/seven/index.html"), html);
