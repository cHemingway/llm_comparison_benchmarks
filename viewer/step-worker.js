// Reads a STEP file away from the page, so that the page stays usable meanwhile. In: the file's bytes. Out: {meshes} or {error}.
//
// Open CASCADE does the work, from https://github.com/kovacsv/occt-import-js 0.0.23 (LGPL 2.1), unchanged.
"use strict";

importScripts("vendor/occt-import-js.js");

onmessage = async ({ data }) => {
  try {
    const occt = await occtimportjs({ locateFile: (name) => `vendor/${name}` });
    const found = occt.ReadStepFile(new Uint8Array(data), { linearUnit: "millimeter", linearDeflectionType: "bounding_box_ratio", linearDeflection: 0.0005, angularDeflection: 0.4 });
    if (!found.success || !found.meshes.length) throw new Error("no solid found");
    postMessage({ meshes: found.meshes.map((m) => ({
      name: m.name, color: m.color, faces: m.brep_faces, positions: new Float32Array(m.attributes.position.array),
      normals: m.attributes.normal && new Float32Array(m.attributes.normal.array), index: new Uint32Array(m.index.array),
    })) });
  } catch (error) {
    postMessage({ error: String(error.message || error) });
  }
};
