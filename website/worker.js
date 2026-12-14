import { loadPyodide } from "./pyodide.mjs";
const ready = (async () => {
  const [py, files, source] = await Promise.all([
    loadPyodide({ indexURL: new URL(".", location.href).href }),
    fetch("engine.json").then((r) => r.json()),
    fetch("bridge.txt").then((r) => r.text()),
  ]);
  for (const dir of ["scripts", "references"]) py.FS.mkdirTree(dir);
  for (const [name, data] of Object.entries(files)) py.FS.writeFile(name, data);
  py.runPython(source);
  return py.globals.get("run");
})();
onmessage = async ({ data: [id, args] }) => {
  try {
    postMessage([id, JSON.parse((await ready)(JSON.stringify(args)))]);
  } catch (e) {
    postMessage([id, null, String(e)]);
  }
};
