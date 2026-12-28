import { readFile, writeFile } from "node:fs/promises";
import { pathToFileURL } from "node:url";

const { render } = await import(pathToFileURL(process.argv[2]).href);
const theme = `<style>
.pele {
  --pele-bg: #ffffff;
  --pele-fg: #1c1c1c;
  --pele-muted: #656565;
  --pele-line: #808080;
  --pele-surface: #fcfcfc;
  --pele-surface-alt: #f1f1f1;
  --pele-border: #c9c9c9;
}
.pele .blue rect { fill: #c3e0ff; }
.pele .orange rect { fill: #f0d3bf; }
.pele .yellow rect { fill: #f0dcbf; }
.pele .teal rect { fill: #bfe3df; }
.pele .breaks rect { fill: #ffecee !important; stroke: #e72e3b !important; stroke-width: 2.5px; }
.pele .breaks text { fill: #cd2834 !important; }
.pele .mayBreak rect { fill: #fff3e6 !important; stroke: #e8730c !important; stroke-width: 2.5px; }
.pele .mayBreak text { fill: #b85a06 !important; }
.pele .bugPath rect { stroke: #1680f3; stroke-width: 2.5px; }
@media (prefers-color-scheme: dark) {
  .pele {
    --pele-bg: #1f1f1f;
    --pele-fg: #f5f5f5;
    --pele-muted: #acacac;
    --pele-line: #939393;
    --pele-surface: #121212;
    --pele-surface-alt: #2c2c2c;
    --pele-border: #494949;
  }
  .pele .blue rect { fill: #1b3857; }
  .pele .orange rect { fill: #563117; }
  .pele .yellow rect { fill: #573d17; }
  .pele .teal rect { fill: #3c2e57; }
  .pele .breaks rect { fill: #2e2021 !important; stroke: #fe5b55 !important; }
  .pele .breaks text { fill: #fe5b55 !important; }
  .pele .mayBreak rect { fill: #2d2619 !important; stroke: #fb9c2c !important; }
  .pele .mayBreak text { fill: #fb9c2c !important; }
  .pele .bugPath rect { stroke: #90baff; }
}
</style>`;
for (const chart of ["invoice", "comparison", "exits"]) {
  const source = await readFile(`${chart}/chart.mmd`, "utf8");
  const result = render(source, { limit: 1_000_000, outputLimit: 8_000_000, maxEdges: 10_000 });
  const svg = result.svg.replace(/<svg[^>]*>/, tag => tag + theme);
  await writeFile(`${chart}/chart.svg`, svg);
  console.log(`${chart}: ${result.width} × ${result.height}`);
}
