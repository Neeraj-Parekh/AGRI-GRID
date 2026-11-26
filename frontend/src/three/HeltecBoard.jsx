/**
 * AGRI-GRID -- Heltec WiFi LoRa 32 V3 (BOM row 1-5, prompt section 4.1).
 *
 * Tier 1 board, with its Tier 3 silicon called out as blocks: the SX1262 can and
 * the ESP32-S3 block are labelled, nothing finer is drawn. Board local frame is
 * x = length (50.2), y = width (25.5), z = thickness (10.2), so the assembly
 * rotation in hardware.js turns it into a laid-flat PCB.
 */

import { useEffect, useMemo } from 'react';
import { PART, cm, OFFSETS, RENDER, OLED_READOUT } from './hardware.js';
import { matProps } from './hardwareMaterials.js';
import { partTransform } from './HardwarePart.jsx';
import { oledTexture, textTexture, disposeAll } from './hwTextures.js';

const D = PART('heltecBoard').dims;
const CAN = PART('sx1262Can').dims;
const OLED = PART('oled').dims;
const USB = PART('usbC').dims;
const PIN = PART('headerPins').dims;

const PIN_COLS = 18;                    // 18 x 2.54 = 45.72 mm along the long edge
const PIN_ROWS = 2;
const PIN_SPAN = (PIN_COLS - 1) * PIN.w;
// The header row offset (8.25 mm) lives in ASSEMBLY.headerPins in hardware.js,
// because the assembly owns placement and this file owns geometry.
const PCB_T = RENDER.pcbThicknessMm;     // Tier 1: the laminate only, not the 10.2 mm stack
const MCU = { w: OFFSETS.mcuBlockMm[0], h: OFFSETS.mcuBlockMm[1], d: OFFSETS.mcuBlockMm[2] };
const MCU_POS = OFFSETS.mcuMm;   // Tier 3 labelled block, no QFN48 die

// prompt section 9: every component file also exports its dimensions for the spec table.
// oxlint-disable-next-line react/only-export-components
export const dim = { w: D.w, h: D.h, d: D.d, unit: 'mm' };

export default function HeltecBoard({ explodeAmount = 0, emphasis = false }) {
  const t = partTransform('heltecBoard', { explodeAmount });
  const can = partTransform('sx1262Can', { explodeAmount });
  const oled = partTransform('oled', { explodeAmount });
  const usb = partTransform('usbC', { explodeAmount });
  const pins = partTransform('headerPins', { explodeAmount });

  const screen = useMemo(() => oledTexture(OLED_READOUT.lines), []);
  const nameplate = useMemo(
    () => textTexture({ lines: ['AGRI-GRID'], w: 512, h: 96, font: 'bold 64px ui-monospace, monospace', fg: '#C9A227' }),
    [],
  );
  useEffect(() => () => disposeAll(screen, nameplate), [screen, nameplate]);

  return (
    <group position={t.position} rotation={t.rotation}>
      {/* PCB laminate */}
      <mesh castShadow receiveShadow>
        <boxGeometry args={[cm(D.w), cm(D.h), cm(PCB_T)]} />
        <meshStandardMaterial {...matProps('pcb')} />
      </mesh>

      {/* SX1262 shield can -- Tier 3 block. Glows under emphasis. */}
      <group position={can.position}>
        <mesh castShadow>
          <boxGeometry args={[cm(CAN.w), cm(CAN.h), cm(CAN.d)]} />
          <meshStandardMaterial
            {...matProps('silver')}
            emissive={emphasis ? '#2D78B7' : '#000000'}
            emissiveIntensity={emphasis ? 0.9 : 0}
          />
        </mesh>
      </group>

      {/* 0.96 in OLED. Generic 27.8 mm module PCB with the glass inset inside it.
          The scanline plane sits on the glass, not on the PCB, so it is the
          glass size that drives the readout plane below. */}
      <group position={oled.position}>
        <mesh castShadow receiveShadow>
          <boxGeometry args={[cm(OLED.w), cm(OLED.h), cm(OLED.d)]} />
          <meshStandardMaterial {...matProps('pcbBlue')} />
        </mesh>
        {/* the glass itself, slightly raised off the PCB */}
        <mesh position={[0, 0, cm(OLED.d) * 0.5]}>
          <boxGeometry args={[cm(OLED.glassW), cm(OLED.glassH), 0.02]} />
          <meshStandardMaterial {...matProps('oledGlass')} />
        </mesh>
        <mesh position={[0, 0, cm(OLED.d) * 0.5 + 0.03]}>
          <planeGeometry args={[cm(OLED.glassW) * 0.96, cm(OLED.glassH) * 0.96]} />
          <meshBasicMaterial map={screen} toneMapped={false} />
        </mesh>
      </group>

      {/* ESP32-S3 -- Tier 3 labelled block, 8 x 8 x 1. No die, no bond wires. */}
      <mesh position={[cm(MCU_POS[0]), cm(MCU_POS[1]), cm(PCB_T) + cm(MCU.d) / 2]} castShadow>
        <boxGeometry args={[cm(MCU.w), cm(MCU.h), cm(MCU.d)]} />
        <meshStandardMaterial {...matProps('fr4Dark')} />
      </mesh>

      {/* USB-C on one short edge, SH1.25 battery header on the other. */}
      <group position={usb.position}>
        <mesh castShadow>
          <boxGeometry args={[cm(USB.d), cm(USB.w), cm(USB.h)]} />
          <meshStandardMaterial {...matProps('nickel')} />
        </mesh>
      </group>
      <mesh position={[cm(D.w / 2 - USB.d / 2), 0, cm(PCB_T) + OFFSETS.batteryHeaderMm[2] / 2]} castShadow>
        <boxGeometry args={[cm(OFFSETS.batteryHeaderMm[0]), cm(OFFSETS.batteryHeaderMm[1]), cm(OFFSETS.batteryHeaderMm[2])]} />
        <meshStandardMaterial {...matProps('white')} />
      </mesh>

      {/* 2 x 18 gold header pins at the 2.54 mm pitch -- where the harness lands */}
      <group position={pins.position}>
        {Array.from({ length: PIN_COLS }).map((_, c) =>
          Array.from({ length: PIN_ROWS }).map((_, r) => (
            <mesh
              key={`${c}-${r}`}
              position={[cm(-PIN_SPAN / 2 + c * PIN.w), cm(r * PIN.w), cm(PIN.h / 2)]}
            >
              <cylinderGeometry args={[0.035, 0.035, cm(PIN.h), 6]} />
              <meshStandardMaterial {...matProps('gold')} />
            </mesh>
          )),
        )}
      </group>

      {/* "AGRI-GRID" etched on the PCB face: procedural canvas, no font fetch */}
      <mesh position={[0, cm(-6), cm(PCB_T) + 0.01]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[cm(OFFSETS.nameplateMm[0]), cm(OFFSETS.nameplateMm[1])]} />
        <meshBasicMaterial map={nameplate} transparent toneMapped={false} />
      </mesh>
    </group>
  );
}
