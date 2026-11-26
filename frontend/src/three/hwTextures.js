/**
 * AGRI-GRID -- procedural label / screen textures for the 3D node.
 *
 * OWNER: hardware visualization engineer. These exist so the node can carry real
 * words ("AGRI-GRID" on the box plate, a demo readout on the OLED) WITHOUT
 * fetching a font. drei's <Text> loads troika-three-text's default font over the
 * network, and prompt section 7 asks for a scene that builds offline with zero
 * downloads. A canvas drawn at runtime costs no request and leaves the text as
 * real pixels on a texture.
 *
 * Every texture is created by the component that uses it and disposed by it, so
 * nothing here is cached at module scope.
 */

import * as THREE from 'three';

/**
 * A canvas texture of up to `lines.length` lines of text, drawn with the system
 * monospace stack. `w`/`h` are the texture pixel size; the caller decides the
 * plane size in scene units.
 */
export function textTexture({
  lines = [], w = 256, h = 128, bg = 'rgba(0,0,0,0)', fg = '#EAF3EC',
  font = 'bold 28px ui-monospace, monospace', lineHeight = 1.25, align = 'center',
}) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  if (!g) return null;
  if (bg && bg !== 'rgba(0,0,0,0)') { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
  g.fillStyle = fg;
  g.font = font;
  g.textAlign = align;
  g.textBaseline = 'middle';
  const size = parseInt(font, 10) || 28;
  const step = size * lineHeight;
  const y0 = h / 2 - ((lines.length - 1) * step) / 2;
  lines.forEach((t, i) => g.fillText(t, align === 'center' ? w / 2 : 8, y0 + i * step));
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.minFilter = THREE.LinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.needsUpdate = true;
  return tex;
}

/** The 0.96 in OLED: a 128 x 64-readout look with a faint scanline grid. */
export function oledTexture(lines = []) {
  const c = document.createElement('canvas');
  c.width = 256; c.height = 128;
  const g = c.getContext('2d');
  if (!g) return null;
  g.fillStyle = '#0D1B12'; g.fillRect(0, 0, 256, 128);
  // scanlines: the pixel-grid an SSD1306 actually shows
  g.fillStyle = 'rgba(127,227,168,0.06)';
  for (let y = 0; y < 128; y += 4) g.fillRect(0, y, 256, 2);
  g.fillStyle = '#8FE9B4';
  g.font = 'bold 22px ui-monospace, monospace';
  g.textAlign = 'left'; g.textBaseline = 'middle';
  lines.forEach((t, i) => g.fillText(t, 12, 30 + i * 30));
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.needsUpdate = true;
  return tex;
}

/** Dispose helper, so a component's cleanup is one call. */
export function disposeAll(...items) {
  for (const it of items) if (it && it.dispose) it.dispose();
}
