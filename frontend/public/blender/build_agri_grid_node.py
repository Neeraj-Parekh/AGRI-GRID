#!/usr/bin/env python3
"""AGRI-GRID field node -- Blender headless build.

REBUILT against the customer engineering sheet "AGRI-GRID 3D Model -
Engineering Improvements", which fixes the component set, the Rev 1 / V2
enclosure and mast sizes, and eight named defects the model has to show as
fixed. Every number is read from mechanical-contract.json; nothing is typed
twice, and nothing is a guessed datasheet figure dressed up as verified.

WHAT THE PREVIOUS BUILD GOT WRONG, AND WHAT REPLACES IT
    1. Every part was a plain box or cylinder. A viewer reads a sharp-edged
       cuboid as a placeholder, not a moulding. Polymer parts are now real
       solids with moulded radii -- the enclosure has 7 mm corner fillets, the
       soil sensor a 6 mm case radius, the glands and clamps turned profiles.
    2. Sizes lived on obj.scale, so a bevel was non-uniform by axis. Meshes are
       built at real size by meshkit with identity scale, so a radius is a
       radius on every face.
    3. Nothing was fastened. Geometry reads as real when you can see HOW the
       parts are held: two hinges and two latches on the lid, four corner bosses
       with screws, three glands with hex nuts and domed seals, three band
       clamps with bolts, a bolted collar on the stilling tube, a bolted bracket
       on the soil sensor.
    4. The interior was unreachable: the lid was welded shut and the stilling
       tube was a solid rod. The lid lifts for the interior view and the tube
       has a real cutaway, so the two most important callouts -- "PCB Support
       Rails" and "Realistic mounting" -- are actually visible.
    5. A solid stilling tube is not acoustically valid. It is now a real pipe,
       open both ends with ingress slots and a calculated blanking clearance.

RUN
    blender --background --python build_agri_grid_node.py -- <out_dir>
            [--rev2] [--explode] [--export] [--preview]

    --preview  24 samples, scaled to fit 900 x 620 at the view's own aspect.
               About 20 s a frame against ~2.5 min at production samples, which
               is the rate a geometry or lighting change can actually be judged
               at.
    --explode  separate the assemblies by render.explodeStepMm and render the
               `exploded` view ONLY. It is a separate run because build()
               creates the objects: calling it twice in one process duplicates
               the node instead of separating it. render_views enforces the
               pairing both ways, so an assembled run cannot render `exploded`
               and an --explode run cannot render anything else.
    --export   .blend, .stl, .obj/.mtl, .glb and the bounding-box manifest the
               validator reads.
    --rev2     build the V2 enclosure and the 2,400 mm mast.

    AGRI_VIEWS=hero,interior   render only these.
    AGRI_EXPOSURE=<ev>         override the base film exposure (default 0.0).
    AGRI_SWEEP=<strength>      override the cyclorama's emission (default 0.40).

    The last two are the only values in the whole build that a reviewer may
    reasonably want to re-judge by eye rather than derive, which is why they are
    reachable without editing the file. Everything else is the contract's.
"""

import json
import os
import sys
from math import atan, atan2, cos, degrees, hypot, pi, radians, sin, tan

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import meshkit as mk                                   # noqa: E402
import farm_world                                      # noqa: E402  AGRI-GRID environment

try:
    from dimension_pass import run_dimension_pass, dimension_bounds
except ImportError:                                    # a checkout without it still builds
    run_dimension_pass = None
    dimension_bounds = None

with open(os.path.join(_HERE, 'mechanical-contract.json')) as _f:
    CONTRACT = json.load(_f)


# ---------------------------------------------------------------------------
# PALETTE. Real surface finishes, not flat colours. The bump pair is
# (noise detail, noise strength), scale is the noise scale in mm; this is what
# separates moulded ABS and galvanised steel from a perfect mathematical solid
# under a specular highlight -- the single biggest reason an
# accurately-dimensioned CAD render still looks like a toy.
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# PALETTE. (hex, roughness, metallic, (bump_scale_mm, bump_strength), gloss_deg)
#
# THE THREE LARGE GREYS ARE DELIBERATELY APART. The enclosure, the stilling tube
# and the pole are the three surfaces that fill most of every frame, and in the
# first pass they sat at #ADB2B6 / #A9AEAB / #9BA1A7: a spread of ten levels out
# of 255 across three different real materials. Under a single key that reads as
# ONE grey object with a few dark fittings on it, which is exactly how the
# production render came back. They are now separated by value AND by hue --
# the pole is the darkest and coolest (galvanised steel is a dull blue-grey and
# it is in the box's shadow for most of its length), the tube is the lightest
# and warmest (extruded uPVC is a warm off-white), and the box sits between
# them. Material is also carried by roughness now, not just by colour: the steel
# is 0.30 and specular, the plastics 0.40-0.46 and diffuse, so the separations
# survive being viewed on the shadow side.
# ---------------------------------------------------------------------------
PALETTE = {
    'absGrey':     ('#B0B4B7', 0.46, 0.00, (2.0, 0.07), 26.0),
    'absGreyDeep': ('#7E8489', 0.58, 0.00, (2.0, 0.06), 22.0),
    'gasket':      ('#26282C', 0.86, 0.00, (2.5, 0.14), 34.0),
    'galvSteel':   ('#7F878E', 0.30, 1.00, (3.0, 0.11), 62.0),
    'steelDark':   ('#5C636A', 0.36, 1.00, (3.0, 0.10), 54.0),
    'nickel':      ('#AEB4BA', 0.30, 1.00, (2.0, 0.04), 44.0),
    # The LoRa and ESP32 shield cans. They were nickel, and a fully metallic
    # surface is a MIRROR of whatever is around it: inside a cavity walled by dark
    # green FR4 and a black battery frame, an 0.30-roughness metal renders as the
    # shadow it is reflecting, so the two cans -- the two most identifiable
    # objects on the board -- came out as two dark grey squares. Tin-plated steel
    # is not a laboratory mirror either: it is a softer, slightly diffuse
    # reflector, and dropping metalness to 0.40 and raising roughness to 0.45
    # gives it the light grey body the sheet's module has.
    'shieldCan':   ('#D0D5D9', 0.45, 0.40, (2.0, 0.05), 70.0),
    'brass':       ('#A08038', 0.28, 1.00, (2.0, 0.04), 48.0),
    'gold':        ('#B08F24', 0.22, 1.00, (2.0, 0.03), 52.0),
    'nylonPa66':   ('#BEB9AC', 0.62, 0.00, (2.5, 0.09), 30.0),
    'pvcPipe':     ('#C4C7C1', 0.38, 0.00, (2.5, 0.07), 28.0),
    'pvcWhite':    ('#D2D4D0', 0.40, 0.00, (2.5, 0.07), 28.0),
    'pcbGreen':    ('#1D6636', 0.40, 0.00, (2.0, 0.04), 90.0),
    'pcbBlue':     ('#1B4F72', 0.42, 0.00, (2.0, 0.04), 90.0),
    'fr4':         ('#14181C', 0.44, 0.00, (2.0, 0.04), 90.0),
    'cellWrap':    ('#1E4A86', 0.34, 0.00, (3.0, 0.11), 40.0),
    'cellCap':     ('#B4B8BC', 0.28, 1.00, (2.0, 0.04), 42.0),
    'absBlack':    ('#1B1D20', 0.54, 0.00, (2.5, 0.08), 26.0),
    'rubberBlack': ('#161719', 0.82, 0.00, (3.0, 0.15), 36.0),
    'oledGlass':   ('#090E0C', 0.08, 0.30, None, 0.0),
    'oledLit':     ('#2E6BFF', 0.30, 0.00, None, 0.0),
    'winSmoke':    ('#22262B', 0.14, 0.00, None, 0.0),
    # Roughness 0.46 rather than 0.20. The cells sit behind glass and are viewed
    # at a grazing angle in most of the shots, and at 0.20 the Fresnel reflection
    # of the studio was strong enough to render a near-black cell as pale grey
    # with a mirror sheen. That is what the surface physically does -- a panel
    # seen edge-on does look like a mirror -- but it inverts the read of the
    # object, so the panel stops being recognisable as a panel. The rougher
    # surface keeps the cell dark and keeps the busbars as the bright element.
    'solarCell':   ('#0C1830', 0.46, 0.06, None, 0.0),
    'epdm':        ('#25272B', 0.88, 0.00, (3.0, 0.17), 44.0),
    # Floodwater over paddy soil: the colour is the soil's, seen through 100 mm
    # of water, not the sky's. At 0.22 the disc was a green mirror of the Nishita
    # sky and read as a swimming pool; the roughness is now high enough that the
    # reflection spreads and the base colour does the work, and the metalness is
    # 0 rather than 0.05, which was tinting that reflection without a reason.
    'water':       ('#35402F', 0.30, 0.00, (2.0, 0.10), 26.0),
    'mud':         ('#4A3A2C', 0.90, 0.00, (4.0, 0.32), 16.0),
    'paddy':       ('#5C9B3D', 0.70, 0.00, (4.0, 0.24), 18.0),
    # ---- the drawn or laser-marked finishes -------------------------------
    # Stainless is the PLATE-MOUNTED fastener: brighter and harder than the
    # galvanised band steel, and it has to read as stainless next to it, so it is
    # both lighter and smoother rather than merely a lighter grey. The anodised
    # frame is the anodising bath's own colour, which is a grey metallic, not the
    # aluminium's bright silver.
    'stainless':   ('#C2C7CB', 0.24, 1.00, (2.5, 0.03), 3.0),
    'solarFrame':  ('#6E747A', 0.32, 1.00, (3.0, 0.09), 40.0),
    'laserMark':   ('#C9CED2', 0.30, 0.30, (2.0, 0.03), 6.0),
    # ---- legends ----------------------------------------------------------
    # A legend is a surface treatment with its own colour, which is why it is a
    # material and not a texture: an etch into grey ABS reads dark because it is
    # a shadowed recess with a different albedo, a pad print reads light because
    # it is white ink, and a laser mark on anodising reads bright because it
    # foams the oxide. Three colours, three roughnesses.
    'etchDark':    ('#3E4349', 0.62, 0.00, (2.0, 0.03), 5.0),
    'paintFill':   ('#E9EBE6', 0.55, 0.00, (2.0, 0.03), 5.0),
    'silkWhite':   ('#EDF0EA', 0.52, 0.00, (1.5, 0.02), 4.0),
    # ---- the field --------------------------------------------------------
    # Two greens and a grain, because a paddy that is one flat colour reads as a
    # carpet: tillering rice carries older leaves, younger tillers and, by the
    # time the panel is shot, the first panicles. The tree line is darker and
    # rougher than any leaf in the crop.
    'paddyLeaf':   ('#6FA84A', 0.66, 0.00, (4.0, 0.22), 16.0),
    'riceGrain':   ('#A9AE5A', 0.62, 0.00, (3.0, 0.18), 14.0),
    # Hazier and greyer than anything in the crop, because that is what 4 m of
    # humid air does to a green: the far bank is a value change, not a shape.
    'farGreen':    ('#5B7A56', 0.85, 0.00, (6.0, 0.30), 10.0),
    # The cyclorama. LIGHT, and that is a decision about the reference rather
    # than a taste: the customer sheet's own renders -- "Enclosure Interior
    # (Detailed)", "Exploded View", "Sensor Mounting Details" -- are all shot on a
    # light neutral sweep with the subject reading at its true material value,
    # and each panel is laid out to be READ, with the enclosure's light grey held
    # clear of the background by a soft contact shadow. The dark-studio rig this
    # replaced produced a moody frame in which the enclosure, whose specified
    # colour is #B0B4B7, rendered near black, so a reader could not tell the
    # moulding from the mast.
    #
    # Value order matters as much here as it did in the dark rig, just in the
    # other direction: the sweep is the LIGHTEST large surface, the enclosure sits
    # a step below it, and the mast -- galvSteel, the darkest of the three greys
    # -- is what the eye reads as structure. If the sweep dropped below
    # absGrey the box would silhouette against its own backdrop.
    # The sweep's value is EMISSION PLUS A LITTLE SHADING. The emission is what
    # keeps it even from every camera: the right-hand view shoots its -x wall,
    # which faces away from the key, and a purely lit sweep came back reading the
    # world gradient rather than a backdrop. The albedo stays moderate so the key
    # still leaves a floor gradient and, more to the point, so the subject's
    # contact shadow has something to fall on -- a pure emitter casts none.
    'backdrop':    ('#A8AEB4', 0.70, 0.00, (2.0, 0.02), 400.0),
}
LIT_MATS = ('oledLit',)

# Contract key -> Blender 4.2 Principled input name. The contract writes these
# in its own vocabulary and this table is the only place the two names meet, so
# a key that is in the contract but not here ABORTS the build rather than
# silently rendering as a default.
FINISH_INPUTS = {
    'specular': 'Specular IOR Level',
    'coat': 'Coat Weight',
    'coatRoughness': 'Coat Roughness',
    'sheen': 'Sheen Weight',
    'sheenRoughness': 'Sheen Roughness',
    'anisotropic': 'Anisotropic',
}

# Mouth land, shared by the box that carries it and the lid whose gasket sits on
# it. Both numbers are construction detail rather than product dimensions, which
# is why they live here and not in the contract: OVERLAP is how far the land runs
# INTO the wall so the union has no coincident faces, and RECESS is the 0.05 mm
# the land sits below the rim plane so the compressed gasket, not the land's
# face, is what the lid's face lands on.
LEDGE_OVERLAP = 1.2
LEDGE_RECESS = 0.05

# The field's sun, in ONE place: the sky texture and the sun LAMP both read
# these, so the bright quarter of the sky and the shadows on the water cannot
# point different ways. Elevation and azimuth are the sky texture's own
# parameters; DIR is the same direction written as a vector for the lamp, which
# is placed on that side of the subject.
FIELD_SUN_ELEV_DEG = 26.0
FIELD_SUN_ROT_DEG = 215.0
FIELD_SUN_ENERGY = 5.6
FIELD_SUN_DIR = (-0.48, -0.76, 0.44)

# The studio rig, and what replaces it in the field. A field shot lit by a
# studio rig reads as a product shot standing in a diorama: four even sources
# with a rim light are exactly what a sunny paddy is not. The sky and the sun do
# the lighting outside; the key and the rim come down to a trace, because what
# they are for there is to keep the shadow side from going to mud.
LIGHT_RIG = {
    # The key and the rim are TIGHT (3.5 and 2.5 deg of angular size). Surface
    # structure is read by the specular that crosses it, and a wide soft source
    # spreads its highlight over the whole feature set at once -- which is how a
    # correctly-built material still renders as an untextured one. The fill and
    # the bounce stay large: they are there to keep the shadow side off the
    # floor, not to add another edge.
    'studio': (('key', 1.45, (-0.82, -0.70, 0.86), 3.5, (1.0, 0.965, 0.905)),
               ('rim', 0.60, (0.94, 0.78, 0.46), 2.5, (0.72, 0.82, 1.0)),
               ('fill', 0.14, (0.90, -0.40, 0.06), 24.0, (0.94, 0.955, 1.0)),
               ('bounce', 0.08, (-0.24, -0.36, -1.0), 34.0, (0.93, 0.91, 0.86))),
    'field': (('key', 0.55, (-0.82, -0.70, 0.86), 8.0, (1.0, 0.965, 0.905)),
              ('rim', 0.30, (0.94, 0.78, 0.46), 6.0, (0.72, 0.82, 1.0)),
              ('fill', 0.10, (0.90, -0.40, 0.06), 30.0, (0.94, 0.955, 1.0)),
              ('bounce', 0.06, (-0.24, -0.36, -1.0), 40.0, (0.93, 0.91, 0.86))),
}
SOFT_AREA_ENERGY = {'studio': 9000000.0, 'field': 3000000.0}

# Filled during the build, read by build_markings: a legend sits on real
# geometry, and these are the points that geometry is at.
MARK_ANCHORS = {}


# ---------------------------------------------------------------------------
# BUILDINGS BLOCKS
# ---------------------------------------------------------------------------


def apply_finish(mat, spec, name):
    """Apply one material's second-order Principled inputs from the contract.

    A key the build does not know, or a Blender without that input, is an
    abort: the alternative is a number that looks authoritative in the contract
    and never reaches a pixel.
    """
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    for key, val in spec.items():
        if key not in FINISH_INPUTS:
            raise SystemExit(
                'ABORT: finishes.%s.%s is not a finish this build knows (%s)'
                % (name, key, ', '.join(sorted(FINISH_INPUTS))))
        sock = bsdf.inputs.get(FINISH_INPUTS[key])
        if sock is None:
            raise SystemExit('ABORT: finishes.%s.%s -> %r is missing on this '
                             'Blender' % (name, key, FINISH_INPUTS[key]))
        sock.default_value = val
    return mat


def surface_stochastic(mat, p):
    """Two scales of roughness and the spread between them.

    WHY THIS EXISTS. Every material in the model already carried ONE noise bump,
    and the renders still read as coloured clay: a single feature size is a
    texture, not a surface. A real moulding is rough in at least three ways at
    once -- the tool's stipple at a few tenths of a millimetre, the flow waviness
    of the fill at several millimetres, and a roughness that wanders between the
    two because the skin is not uniform. This adds the second and third.

    The numbers come from the contract's `surfaces` block, one entry per family,
    because they are material data: a reviewer who thinks the boxes are too
    stippled should be able to change one number, not edit this file.

    Both stages land on the BSDF's Normal through a Bump chain, so the material
    keeps whatever bump it already had underneath. The two stage outputs are also
    averaged and mapped into the material's own roughness +/- `roughRange`, which
    is the part that stops a surface reading as plastic: a uniform roughness is
    the single most reliable CG tell there is.
    """
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    if bsdf is None:
        raise SystemExit('ABORT: surface pass on %r with no Principled BSDF'
                         % mat.name)

    tex = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    # stretchZ < 1 draws the pattern out along the object's own axis, which is
    # what a drawn tube looks like and what a moulded box does not.
    mp.inputs['Scale'].default_value = (1.0, 1.0, p['stretchZ'])
    nt.links.new(tex.outputs['Object'], mp.inputs['Vector'])

    fine = nt.nodes.new('ShaderNodeTexNoise')
    fine.inputs['Scale'].default_value = 1.0 / p['fineMm']
    fine.inputs['Detail'].default_value = 6.0
    fine.inputs['Roughness'].default_value = 0.55
    fine_out = fine.outputs['Fac']

    if p['grain'] == 2:
        # Voronoi: a cast wafer or an etched panel, where the visible structure
        # is a grain boundary rather than a stipple.
        coarse = nt.nodes.new('ShaderNodeTexVoronoi')
        coarse.inputs['Scale'].default_value = 1.0 / p['coarseMm']
        coarse.inputs['Randomness'].default_value = 1.0
        coarse_out = coarse.outputs['Distance']
    else:
        coarse = nt.nodes.new('ShaderNodeTexNoise')
        coarse.inputs['Scale'].default_value = 1.0 / p['coarseMm']
        coarse.inputs['Detail'].default_value = 3.0
        coarse_out = coarse.outputs['Fac']
    nt.links.new(mp.outputs['Vector'], fine.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], coarse.inputs['Vector'])

    def bump(height, depth, strength):
        b = nt.nodes.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = strength
        b.inputs['Distance'].default_value = depth
        nt.links.new(height, b.inputs['Height'])
        return b

    b_fine = bump(fine_out, p['fineDepthMm'], 0.6)
    b_coarse = bump(coarse_out, p['coarseDepthMm'], 0.5)
    prev = bsdf.inputs['Normal'].links
    if prev:
        nt.links.new(prev[0].from_socket, b_fine.inputs['Normal'])
    nt.links.new(b_fine.outputs['Normal'], b_coarse.inputs['Normal'])
    nt.links.new(b_coarse.outputs['Normal'], bsdf.inputs['Normal'])

    add = nt.nodes.new('ShaderNodeMath')
    add.operation = 'ADD'
    nt.links.new(fine_out, add.inputs[0])
    nt.links.new(coarse_out, add.inputs[1])
    half = nt.nodes.new('ShaderNodeMath')
    half.operation = 'MULTIPLY'
    half.inputs[1].default_value = 0.5
    nt.links.new(add.outputs['Value'], half.inputs[0])

    r0 = bsdf.inputs['Roughness'].default_value
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.25
    mr.inputs['From Max'].default_value = 0.75
    mr.inputs['To Min'].default_value = max(0.02, r0 - p['roughRange'] / 2.0)
    mr.inputs['To Max'].default_value = min(1.0, r0 + p['roughRange'] / 2.0)
    nt.links.new(half.outputs['Value'], mr.inputs['Value'])
    if not bsdf.inputs['Roughness'].links:
        nt.links.new(mr.outputs['Result'], bsdf.inputs['Roughness'])
    return mat


def surface_grime(mat, p):
    """Field dust, on the faces that can see the sky.

    NOT A TEXTURE MAP. Outdoor equipment is dusty on top and clean underneath,
    so the mask is built from two world-space facts -- the surface's normal has
    an up component, and the part sits high on the mast -- and then patched by
    noise so the deposit is uneven, the way a splash line and a still week are
    uneven. The mix goes into Base Color through a two-stop ramp whose first stop
    IS the material's own colour, and the same noise raises a fine bump, because
    dust is a powder and its whole visual signature is that it kills the surface
    it lands on.

    It is deliberately one shared model for every material: one dust colour, one
    height band, one cover. Per-material dust would be twelve more numbers
    arguing about the same field.
    """
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    geo = nt.nodes.new('ShaderNodeNewGeometry')

    up = nt.nodes.new('ShaderNodeVectorMath')
    up.operation = 'DOT_PRODUCT'
    up.inputs[1].default_value = (0.0, 0.0, 1.0)
    nt.links.new(geo.outputs['Normal'], up.inputs[0])
    upmax = nt.nodes.new('ShaderNodeMath')
    upmax.operation = 'MAXIMUM'
    upmax.inputs[1].default_value = 0.0
    nt.links.new(up.outputs['Value'], upmax.inputs[0])
    # A square root on the up component, and it is not decoration: a flat lid
    # has normal-z 1 and a panel tilted 22 deg has 0.37, and a straight product
    # left the panel -- the one surface on the whole node that is actually aimed
    # at the sky -- at a third of the deposit of a top face. Dust settles by
    # gravity and by rain washing it off slopes; the panel is neither sheltered
    # nor vertical, and sqrt is the cheapest honest way to say so.
    upc = nt.nodes.new('ShaderNodeMath')
    upc.operation = 'POWER'
    upc.inputs[1].default_value = 0.5
    nt.links.new(upmax.outputs['Value'], upc.inputs[0])

    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sep.inputs['Vector'])
    hgt = nt.nodes.new('ShaderNodeMapRange')
    hgt.inputs['From Min'].default_value = p['lowMm']
    hgt.inputs['From Max'].default_value = p['highMm']
    hgt.inputs['To Min'].default_value = 0.35
    hgt.inputs['To Max'].default_value = 1.0
    nt.links.new(sep.outputs['Z'], hgt.inputs['Value'])

    patch = nt.nodes.new('ShaderNodeTexNoise')
    patch.inputs['Scale'].default_value = 1.0 / p['grainMm']
    patch.inputs['Detail'].default_value = 5.0
    patch.inputs['Roughness'].default_value = 0.6
    nt.links.new(geo.outputs['Position'], patch.inputs['Vector'])
    pm = nt.nodes.new('ShaderNodeMapRange')
    pm.inputs['From Min'].default_value = 0.3
    pm.inputs['From Max'].default_value = 0.7
    nt.links.new(patch.outputs['Fac'], pm.inputs['Value'])

    def mul(sock_a, sock_b):
        m = nt.nodes.new('ShaderNodeMath')
        m.operation = 'MULTIPLY'
        nt.links.new(sock_a, m.inputs[0])
        nt.links.new(sock_b, m.inputs[1])
        return m.outputs['Value']

    mask = mul(upc.outputs['Value'], hgt.outputs['Result'])
    mask = mul(mask, pm.outputs['Result'])
    cap = nt.nodes.new('ShaderNodeMath')
    cap.operation = 'MULTIPLY'
    cap.inputs[1].default_value = p['cover']
    nt.links.new(mask, cap.inputs[0])

    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = tuple(bsdf.inputs['Base Color'].default_value)
    ramp.color_ramp.elements[1].color = mk.hex_rgba(p['colourHex'])
    nt.links.new(cap.outputs['Value'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])

    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = 0.35
    b.inputs['Distance'].default_value = p['depthMm']
    nt.links.new(patch.outputs['Fac'], b.inputs['Height'])
    prev = bsdf.inputs['Normal'].links
    if prev:
        nt.links.new(prev[0].from_socket, b.inputs['Normal'])
    nt.links.new(b.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def surface_variation(mat, p):
    """One material, many objects, and every object a slightly different green.

    This is the cheapest realism in the whole build and it is the one the field
    crop needed most. A stand of rice built from two greens is a stand of rice
    built from two greens: the eye finds the repeat immediately, and no amount of
    bump fixes it, because the failure is that 400 blades are the SAME blade. The
    fix is the Object Info node's Random output -- per-object, free, stable --
    driving a two-stop ramp between the material's own colour pulled down and the
    same colour pushed up. `spread` is how far, as a fraction, and it lives in the
    contract next to the surfaces because it is the same kind of number.

    The abort on an already-linked Base Color is deliberate: if grime or a
    legend had claimed that socket, this pass would silently overwrite it, and a
    silent overwrite is exactly the class of bug that took the longest to find in
    this project.
    """
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    if bsdf.inputs['Base Color'].links:
        raise SystemExit('ABORT: objectVariation reached %r, whose Base Color '
                         'is already driven' % mat.name)
    info = nt.nodes.new('ShaderNodeObjectInfo')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    base = bsdf.inputs['Base Color'].default_value
    down = 1.0 - p['spread']
    up = 1.0 + p['spread']
    ramp.color_ramp.elements[0].color = (min(1.0, base[0] * down),
                                         min(1.0, base[1] * down),
                                         min(1.0, base[2] * down), 1.0)
    ramp.color_ramp.elements[1].color = (min(1.0, base[0] * up),
                                         min(1.0, base[1] * up),
                                         min(1.0, base[2] * up), 1.0)
    nt.links.new(info.outputs['Random'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    return mat


def build_materials():
    fin = CONTRACT['finishes']
    unknown = [k for k in fin
               if not k.startswith('$') and k != 'source' and k not in PALETTE]
    if unknown:
        raise SystemExit('ABORT: finishes names materials the PALETTE does not '
                         'have: %s' % ', '.join(sorted(unknown)))
    m = {}
    for key, (h, r, met, bump, scale) in PALETTE.items():
        # The clear coat that used to be written inline here for three plastics
        # is now the contract's `coat`, because the two would otherwise be two
        # numbers that agree by accident until one of them moves.
        m[key] = mk.material('AGRI_' + key, h, r, met,
                             bump=bump, bump_scale=scale)
        if key in fin:
            apply_finish(m[key], fin[key], key)
    # Surfaces come after finishes: the roughness spread is measured from the
    # material's own roughness, so the finishes have to be in place first. A
    # material family that names a material the PALETTE does not have is an
    # abort, for the same reason a finish is: a number that never reaches a
    # pixel is worse than no number.
    for fam, spec in CONTRACT['surfaces'].items():
        if fam.startswith('$'):
            continue
        for key in spec['mats']:
            if key not in m:
                raise SystemExit('ABORT: surfaces.%s names %s, which the '
                                 'PALETTE does not have' % (fam, key))
            surface_stochastic(m[key], spec)
    grime = CONTRACT['surfaceGrime']
    for key in grime['mats']:
        if key not in m:
            raise SystemExit('ABORT: surfaceGrime names %s, which the PALETTE '
                             'does not have' % key)
        surface_grime(m[key], grime)
    # Per-object tonal variation, last, because it needs the material's own base
    # colour to survive everything above it.
    var = CONTRACT['objectVariation']
    for key in var['mats']:
        if key not in m:
            raise SystemExit('ABORT: objectVariation names %s, which the '
                             'PALETTE does not have' % key)
        surface_variation(m[key], var)
    lit = m['oledLit'].node_tree.nodes.get('Principled BSDF')
    if lit is not None and 'Emission Color' in lit.inputs:
        lit.inputs['Emission Color'].default_value = (0.14, 0.32, 1.0, 1.0)
        lit.inputs['Emission Strength'].default_value = 1.6
    # The sweep carries a small emission of its own, and it is the one surface
    # that needs it.
    #
    # A cyclorama is a wall as well as a floor, and a camera on the right shoots
    # at the sweep's -x wall, which faces AWAY from the key and away from the rim.
    # The right-hand view came back reading the WORLD gradient -- dark overhead,
    # light underfoot, no floor line, no contact shadow -- because the wall that
    # should have been behind the node was receiving nothing but a 0.34
    # environment. A real studio lights its sweep to keep it even; three lamps
    # would be three sets of numbers to keep in step across views that each look
    # at a different wall, so the sweep lights itself instead, once, at the same
    # value from every camera.
    #
    # It is also a softbox, and at 0.80 against a #CFD4D8 colour it is the
    # largest single contributor to the room -- which is why the fill lamps below
    # are as weak as they are, and why the world is at 0.16 rather than the 0.34
    # it ran at when the sweep was only a reflector.
    bd = m['backdrop'].node_tree.nodes.get('Principled BSDF')
    if bd is not None and 'Emission Color' in bd.inputs:
        bd.inputs['Emission Color'].default_value = mk.hex_rgba('#CFD4D8')
        # AGRI_SWEEP is to the sweep what AGRI_EXPOSURE is to the film: a number
        # that is judged by eye against the customer's own panels rather than
        # derived from anything, and one a reviewer should be able to re-judge
        # without opening the build. It is also the only value in the rig that the
        # ROOM and the BACKDROP both depend on -- the sweep is the largest surface
        # in the scene and an emissive one, so its strength is most of the ambient
        # light as well as most of the background.
        bd.inputs['Emission Strength'].default_value = float(
            os.environ.get('AGRI_SWEEP', '0.40'))
    return m


def clean_scene():
    """Delete every object. Deliberately does NOT purge datablocks and does NOT
    call read_factory_settings here.

    Purging meshes/materials/cameras the scene, view layer or world still
    reference leaves the depsgraph in a state where Cycles renders the world
    background and nothing else. And read_factory_settings REPLACES
    bpy.context.scene, so calling it inside a build loop means the camera is
    added to a scene Cycles is not rendering. The reset happens exactly once, in
    main(), before anything exists.
    """
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)


def rig(name, pos=(0, 0, 0), rot=(0, 0, 0), parent=None):
    """An empty used purely as a coordinate frame.

    Every part is placed by composing matrices rather than by parenting, which
    keeps child world matrices independent: the explode pass then moves a whole
    group by adding one delta to each member's translation, with no risk of a
    double transform.
    """
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    mk.place(e, pos, rot, parent)
    return mk.rigid_of(e.matrix_world)


# ISO 4032 hex nuts, across the flats, against the nominal bolt diameter.
#
# A table, not a formula. The standard does not scale linearly -- M6 is 10 mm,
# M8 is 13, M10 is 17 -- and a property that is tabulated in the real world
# should be tabulated here. meshkit.hexagon() takes the CIRCUMSCRIBED diameter,
# which is 1/cos(30) = 15 % larger, and passing an across-flats figure straight
# into it draws a nut the right shape and the wrong size, which is the sort of
# error that renders perfectly.
NUT_AF = {6.0: 10.0, 8.0: 13.0, 10.0: 17.0}


def nut_across_flats(bolt_dia):
    try:
        return NUT_AF[bolt_dia]
    except KeyError:
        raise ValueError('no ISO 4032 across-flats known for an M%g bolt; add it '
                         'to NUT_AF rather than interpolating' % bolt_dia)


def hex_across_flats(af):
    """A hex prism profile from its ACROSS-FLATS figure."""
    return mk.hexagon(af / cos(radians(30)))


def mirror_span(n, i):
    """Position `i` of `n`, spread over [-1, +1].

    Three loops below used to read `for _, sx in enumerate((-1, 1))`: a hand-typed
    PAIR pretending to be a count, next to a contract that said how many there
    were. The count is now read. The spread is written for N so a revision that
    asks for three hinges gets three hinges, and at N = 2 it reduces to the
    (+-1) the pairs were.
    """
    if n <= 1:
        return 0.0
    return -1.0 + 2.0 * i / (n - 1.0)


def P(obj, parent, offset, rot=(0, 0, 0)):
    """Place `obj` at `offset` inside `parent`'s frame. Returns its rigid.

    THE OFFSET IS IN THE PARENT'S FRAME, which is what the docstring has said
    since the rebuild and what every part's numbers assume. It used to be applied
    as `parent @ R(rot) @ T(offset)` -- the rotation first -- which quietly put
    the translation INSIDE the child's own rotated frame: for the 358 parts with
    no rotation the two are identical and nothing shows, and for the two that
    have one the part lands wherever its own tilt happens to throw it.

    The one that mattered is the array. `P(panel, crig, (0, pivot_y, pivot_z),
    -68 deg)` never placed the panel at the pivot: it multiplied the pivot offset
    by the panel's own rotation, so the panel flew 82 mm past the mast and 17 mm
    high while the mount stayed behind it -- the pivot bolt hanging in clear air
    in front of the bracket, the lugs under the middle of the array, and the
    array itself over the pole's back rather than over the box. Renders of a
    200 mm panel do not show where its own mount is, which is why it survived
    several passes of tuning the numbers on both sides of it.
    """
    return mk.place(obj, offset, rot, parent=parent)


# ---------------------------------------------------------------------------
# PART BUILDERS
# ---------------------------------------------------------------------------


def build_mast(M, col, R):
    """The galvanised pole, plus its pressed cap.

    The rig sits at GROUND level, not at the pole's midpoint, so every child
    takes an absolute height in millimetres. Anchoring the rig to the pole's
    centre instead put all three band clamps and the solar collar 300 mm too
    high -- silently, because each individual part was still correctly built.
    """
    m = R['mast']
    total = m['length'] + m['buried']
    rig_ = rig('MAST_rig')

    pole = mk.cyl('MAST_pole', m['od'], total, M['galvSteel'], col, axis='y',
                  verts=40, bevel=1.4, segments=2)
    P(pole, rig_, (0, m['length'] - total / 2.0, 0))

    cap = mk.cyl('MAST_cap', m['od'] - 2 * m['wall'] + 3.0, 7.0, M['steelDark'],
                 col, axis='y')
    P(cap, rig_, (0, m['length'] - 3.5, 0))

    # The joint where the mast leaves the mud, and a footing collar, so the pole
    # does not read as a rod floating in the water.
    foot = mk.cyl('MAST_foot', m['od'] + 12.0, 60.0, M['absGreyDeep'], col,
                  axis='y', dia2=m['od'] + 4.0)
    P(foot, rig_, (0, -40.0, 0))
    return rig_


def band_clamp(M, col, R, mast_rig, y, label, lug=True, band_w=None):
    """A two-piece band clamp: galvanised band, two drawn lug plates, two bolts.

    Reused three times -- under the box and at each sensor bracket -- because
    that is how the reference installation actually hangs everything off one
    pole.
    """
    m, pc = R['mast'], R['topology']['poleClamp']
    od = m['od']
    # The soil bracket's clamp band is its own width; the box's two are the pole
    # clamp's. Defaulting to the pole clamp keeps the two-clamp case unchanged.
    bw = pc['bandWidth'] if band_w is None else band_w
    band = mk.tube('%s_band' % label, od + 3.4, pc['bandThick'], bw,
                   M['galvSteel'], col, axis='y', verts=40, rim_bevel=0.6)
    brig = P(band, mast_rig, (0, y, 0))
    if not lug:
        return brig
    # The band's two ends turn out into lug plates that face each other across a
    # gap, and the bolts run ACROSS that gap.
    #
    # This is a correction, not a refinement. The build drew the lugs facing each
    # other in x and then ran its single bolt along the MAST's axis -- so the bolt
    # pulled the two lugs past each other lengthwise and could never have closed a
    # gap that opens in x. A render cannot show you that, which is why the part
    # read correctly from every camera the model has while being unassemblable.
    #
    # boltCount bolts now, spaced across the band's width, which is what a
    # two-bolt clamp is.
    LUG_W, LUG_GAP = 11.0, 8.0
    lug_x = LUG_GAP / 2.0 + LUG_W / 2.0
    for i, sx in enumerate((-1.0, 1.0)):
        P(mk.box('%s_lug_%d' % (label, i), (LUG_W, bw, 24.0), M['galvSteel'], col,
                 bevel=1.4), brig, (sx * lug_x, 0, od / 2.0 + 7.0))
    for i in range(pc['boltCount']):
        by = mirror_span(pc['boltCount'], i) * bw * 0.30
        P(mk.cyl('%s_bolt_%d' % (label, i), pc['boltDia'], 4 * lug_x + 24.0,
                 M['steelDark'], col, axis='x'),
          brig, (0, by, od / 2.0 + 9.0))
        for k, sx in enumerate((-1.0, 1.0)):
            P(mk.poly_prism('%s_nut_%d_%d' % (label, i, k),
                            hex_across_flats(nut_across_flats(pc['boltDia'])), 5.4,
                            M['steelDark'], col, axis='x'),
              brig, (sx * (2 * lug_x + 2.7), by, od / 2.0 + 9.0))
    return brig


def land_geometry(e):
    """The mouth land, as the numbers both the box and the lid need.

    A 5 mm gasket cannot seal against a 2.5 mm wall -- it would hang over the
    box's outer edge -- so the mouth carries an internal ledge and the gasket
    lands on that. in_x/in_y are the ledge's inboard edges, cx/cy its centres,
    and lip_x/lip_y is where the lid's lip has to stop to clear it by exactly
    lidLipClearance.
    """
    t, w, h = e['wall'], e['w'], e['h']
    clr, gw = e['lidLipClearance'], e['gasketWidth']
    in_x = w / 2.0 - t - gw - clr
    in_y = h / 2.0 - t - gw - clr
    out_x = w / 2.0 - t + LEDGE_OVERLAP
    out_y = h / 2.0 - t + LEDGE_OVERLAP
    return {'in_x': in_x, 'in_y': in_y, 'out_x': out_x, 'out_y': out_y,
            'cx': (in_x + out_x) / 2.0, 'cy': (in_y + out_y) / 2.0,
            'lip_x': in_x - clr, 'lip_y': in_y - clr}


def build_enclosure(M, col, R):
    """The Rev 1 IP65 base: hollow moulded box, moulded radii, corner bosses,
    a gasket land, three cable glands, PCB support rails and pole-bracket ribs.

    Local frame: x = width 160, y = height 110, z = depth 75. The cavity opens
    toward +z, which is the lid face; the pole sits behind -z.
    """
    e = R['enclosure']
    gl = R['topology']['cableGland']
    w, h, d, t = e['w'], e['h'], e['d'], e['wall']
    rig_ = rig('ENC_rig', ENC_POS)

    body = mk.box('ENC_body', (w, h, d), M['absGrey'], col,
                  bevel=e['cornerFillet'], segments=5, corner_axis='z')
    mk.place(body, (0, 0, 0), (0, 0, 0), parent=rig_)

    # Tighten the mouth radius. A moulded box is not a constant-radius extrusion:
    # the corner uprights are generous and the rim is nearly sharp, and that
    # difference is most of what the eye reads as "moulding".
    # The rim is cut back by exactly the LID SHELL'S THICKNESS, and the lid's
    # shell is what fills the cut. That is the whole point of the pair: the box
    # and the lid are two numbers that have to add up to `d`, and for most of
    # this model's life they did not.
    #
    # The cutter used to be `2 * gasketDepth + 2` centred on the gasket land,
    # which removes a 5 mm slab across the whole cross-section -- the cutter is
    # wider than the box, so it cannot leave a rebate, only a shorter box. The
    # box came out 70 mm deep against a contract that said 75, and the lid was
    # then placed BEYOND the rim at d/2 + shell_t/2, so the closed enclosure
    # measured 80. Nothing looked wrong: a lid standing 5 mm proud of its box
    # reads as a lid that has not been pressed shut, which is a thing real
    # enclosures do. It was only visible in the export manifest, where the box
    # measured 70, 75, 80 -- pick one -- against a contract that said 75.
    shell_t = e['lidHeight'] - e['lidLipDepth']
    # 2 mm of overshoot past the rim plane, for the same reason the cavity cutter
    # overshoots: a cutter whose plane lands exactly on the solid's plane is where
    # the EXACT solver grows z-fighting and stray interior walls. Without it the
    # cutter removes its whole height from inside the box -- the first version of
    # this line cut 2 * shell_t and left the box 65 mm deep against a contract
    # that said 70, which the export manifest caught and a render would not have.
    rimcut = mk.cutter('cut_rim', (w + 10, h + 10, shell_t + 2.0), col,
                       rig_, (0, 0, d / 2.0 - shell_t / 2.0 + 1.0))
    mk.boolean(body, [rimcut], expect_removal=False)

    # ---- cavity (open toward +z, overshooting 5 mm past the mouth) -------
    # A cutter whose plane lands exactly on the solid's plane is where the EXACT
    # solver grows z-fighting and stray interior walls. The overshoot costs
    # nothing and removes the whole class of problem.
    inner = mk.cutter('cut_cav', (w - 2 * t, h - 2 * t, d - t + 5.0), col, rig_,
                      (0, 0, t / 2.0 + 2.5))
    mk.boolean(body, [inner])

    # ---- gasket land -----------------------------------------------------
    # The land used to be a CUTTER, (w - 2t - 3) x (h - 2t - 3) x 5 at
    # z = d/2 - gasketDepth -- entirely above the rim plane, where it removed
    # AIR. It could not have done anything else: the cutter is wider than the
    # wall it was supposed to rebate, so at best it takes 2 mm off the whole rim
    # face and shortens the box. The gasket it was for had no land at all.
    #
    # A land has to be ADDED on this geometry. The wall is 2.5 mm and the gasket
    # 5 mm, so the mouth gains an internal ledge running from the lip line out
    # into the wall, its top one LEDGE_RECESS below the rim plane. The gasket
    # sits on the land and the lid's flat inner face compresses it -- which is
    # the seal the sheet asks for, and the step the interior view now shows
    # around the mouth.
    ld = land_geometry(e)
    zc = d / 2.0 - shell_t - LEDGE_RECESS - e['gasketDepth'] / 2.0
    bars = [mk.cutter('cut_ledge_x%d' % s,
                      (ld['out_x'] - ld['in_x'], 2 * ld['out_y'], e['gasketDepth']),
                      col, rig_, (s * ld['cx'], 0, zc)) for s in (1, -1)]
    bars += [mk.cutter('cut_ledge_y%d' % s,
                       (2 * ld['out_x'], ld['out_y'] - ld['in_y'], e['gasketDepth']),
                       col, rig_, (0, s * ld['cy'], zc)) for s in (1, -1)]
    mk.boolean(body, bars, op='UNION')

    # ---- corner bosses ---------------------------------------------------
    bd = e['bossDia']
    bx = w / 2.0 - t - bd / 2.0
    by = h / 2.0 - t - bd / 2.0
    # A rectangular lid face has four corners, so bossCount is a consistency
    # assertion rather than a free parameter -- but it is READ, because a contract
    # that states "4 bosses" while the builder writes four corners inline is two
    # numbers that agree by accident and will not stay in step.
    CORNERS = ((1, 1), (-1, 1), (1, -1), (-1, -1))
    if e['bossCount'] != len(CORNERS):
        raise ValueError('enclosure.bossCount is %r but the lid face has %d corners'
                         % (e['bossCount'], len(CORNERS)))
    for i, (sx, sy) in enumerate(CORNERS):
        b = mk.cyl('ENC_boss_%d' % i, bd, d - t - 3.0, M['absGrey'], col, axis='z',
                   bevel=0.8)
        P(b, rig_, (sx * bx, sy * by, -t / 2.0 - 1.5))
        hole = mk.cutter_cyl('cut_boss_%d' % i, e['bossBoltDia'], 60.0, col, rig_,
                             (sx * bx, sy * by, 0), axis='z')
        mk.boolean(b, [hole])
        # boss gussets: four thin ribs, the tell that the boss is moulded in
        for k in range(4):
            a = radians(45 + 90 * k)
            P(mk.box('ENC_gusset_%d_%d' % (i, k), (13.0, 1.6, 16.0), M['absGrey'], col),
              rig_, (sx * bx + cos(a) * (bd / 2.0 + 6.5),
                      sy * by + sin(a) * (bd / 2.0 + 6.5),
                      -t / 2.0 - 9.0), (0, 0, 45 + 90 * k))

    # ---- PCB support rails ----------------------------------------------
    # Spec callout satisfied: "PCB Support Rails (3D printed / moulded)". Each
    # rail carries a real 2.4 mm groove the board's edge sits in, so the board is
    # HELD rather than floating -- which is the defect the sheet lists as fixed.
    # The groove is cut at PCB_Z, the SAME constant the stack places the board
    # on. The previous version derived the rail z from the box's floor and the
    # stack z from a different expression, so the slot and the board ended up
    # 7 mm apart and the callout was satisfied only in the comment.
    pc = R['topology']['pcb']
    ry = pc['h'] / 2.0
    # +2: the rail's inner face has to sit 2 mm INBOARD of the board's edge, or
    # the groove is cut in the rail's outer skin and the board merely touches the
    # mouth of it -- a ledge the board rests against rather than a slot it sits
    # in, which is the difference the sheet's callout is about.
    rail_th = h / 2.0 - t - ry + 2.0
    rail_len = pc['w'] + 8.0
    for i in range(e['railCount']):
        sy = -mirror_span(e['railCount'], i)
        rail = mk.box('ENC_rail_%d' % i, (rail_len, rail_th, 14.0),
                      M['absGreyDeep'], col, bevel=1.2)
        P(rail, rig_, (PCBSTACK_X, sy * (h / 2.0 - t - rail_th / 2.0),
                       PCB_Z - 3.0))
        groove = mk.cutter('cut_rail_%d' % i, (rail_len + 4.0, 9.0, 2.6), col, rig_,
                           (PCBSTACK_X, sy * ry, PCB_Z))
        mk.boolean(rail, [groove])
        # two brass insert bosses the board screws down onto
        for k, sx in enumerate((-1, 1)):
            P(mk.cyl('ENC_rail_boss_%d_%d' % (i, k), 7.0, 5.0, M['absGreyDeep'], col,
                     axis='z'),
              rig_, (PCBSTACK_X + sx * (rail_len / 2.0 - 6.0),
                     sy * (h / 2.0 - t - rail_th / 2.0), PCB_Z - 4.0))
            P(mk.cyl('ENC_rail_insert_%d_%d' % (i, k), 4.2, 1.2, M['brass'], col,
                     axis='z'),
              rig_, (PCBSTACK_X + sx * (rail_len / 2.0 - 6.0),
                     sy * (h / 2.0 - t - rail_th / 2.0), PCB_Z - 1.2))

    # ---- cable glands ----------------------------------------------------
    # Spec callout: "Cable Glands (Proper routing)". Three PG9 nylon glands:
    # hex nut, threaded body, domed seal, strain relief, sealing washer.
    n, sp = e['glandCount'], e['glandSpacing']
    gx0 = -(n - 1) * sp / 2.0
    for i in range(n):
        gx, gy = gx0 + i * sp, -h / 2.0 - 7.0
        # gland.nutAcross / nutH / domeH, not three inline numbers. The dome was
        # drawn 10 mm tall against the contract's 8, and the nut 6.4 against 6.0:
        # small, but a contract that states a figure the builder ignores is not a
        # contract, it is a second opinion.
        P(mk.poly_prism('ENC_gland_nut_%d' % i, hex_across_flats(gl['nutAcross']),
                        gl['nutH'], M['nylonPa66'], col, axis='y'),
          rig_, (gx, gy + gl['nutH'] / 2.0, 0))
        P(mk.cyl('ENC_gland_body_%d' % i, e['glandDia'] + 4.0, gl['bodyH'], M['nylonPa66'],
                 col, axis='y', bevel=0.8), rig_, (gx, gy + 8.0, 0))
        P(mk.cyl('ENC_gland_dome_%d' % i, e['glandDia'] + 2.6, gl['domeH'], M['absBlack'],
                 col, axis='y', dia2=e['glandDia'] - 1.0, bevel=0.8),
          rig_, (gx, gy + 18.0, 0))
        P(mk.cyl('ENC_gland_seal_%d' % i, e['glandDia'] + 7.4, 1.8, M['epdm'], col,
                 axis='y'), rig_, (gx, gy + 4.8, 0))
        P(mk.cyl('ENC_gland_nut2_%d' % i, e['glandDia'] + 5.4, 3.0, M['nylonPa66'],
                 col, axis='y'), rig_, (gx, gy + 1.5, 0))
        ghole = mk.cutter_cyl('cut_gland_%d' % i, e['glandDia'], 30.0, col, rig_,
                              (gx, gy, 0), axis='y')
        mk.boolean(body, [ghole], expect_removal=False)

    # ---- ePTFE breather --------------------------------------------------
    # A sealed box with no vent pumps water past the gasket every thermal cycle.
    vi = e['ventInset']
    P(mk.cyl('ENC_vent', 9.0, e['ventBoss'] * 2 + 4.0, M['nylonPa66'], col, axis='z',
             dia2=7.0), rig_, (w / 2.0 - vi, h / 2.0 - t - 7.0, d / 2.0 - 1.0))

    # ---- pole-bracket ribs ------------------------------------------------
    for i, sy in enumerate((1, -1)):
        rib = mk.box('ENC_rib_%d' % i, (46.0, 16.0, 26.0), M['absGrey'], col,
                     bevel=2.5, segments=3)
        P(rib, rig_, (0, sy * 31.0, -d / 2.0 - 2.0))
        bh = mk.cutter_cyl('cut_rib_%d' % i, 8.8, 70.0, col, rig_,
                           (0, sy * 31.0, -d / 2.0 - 6.0), axis='z')
        mk.boolean(rib, [bh])

    # ---- nameplate -------------------------------------------------------
    pw, ph, pd = e['plateMm']
    P(mk.box('ENC_plate', (pw, ph, pd), M['absGreyDeep'], col, bevel=0.6),
      rig_, (-w / 2.0 + pw / 2.0 + 12.0, -h / 2.0 + ph / 2.0 + 12.0, -d / 2.0 - 0.5))
    # the face the asset legend is printed on, in the plate's own frame
    MARK_ANCHORS['plate_face_z'] = -pd / 2.0
    return body, rig_


def build_lid(M, col, R, enc_rig):
    """The lid: a real hinged door, not a slab.

    Two butt hinges on the -x edge, two over-centre latches on +x, a moulded lip
    into the cavity and an EPDM gasket ring sitting in the land cut into the rim.
    The sheet's "proper lid & seal" is exactly this: a lid that visibly seals.

    LOCAL FRAME. lrig's origin sits at the MID-DEPTH of the shell, which itself
    occupies the rim cut at the box's mouth, so the lid's outer face lands on
    z = +d/2 exactly and the closed enclosure is `d` deep. Every lid part is an
    offset from the surface it actually touches, and the lid closes onto the rim
    by construction.

    The previous version had no such anchor: the shell was placed at
    d/2 + lidHeight, which left a 4.8 mm air gap between the rim and the lid's
    back face -- visible in the sensors view as a lid hovering in front of the
    box with the OLED peeking out of the gap -- and put the hinge pins 4 mm
    inside the cavity, where they could not have hinged anything.
    """
    e = R['enclosure']
    w, h, d = e['w'], e['h'], e['d']
    lw, lh = w + 2 * e['lidOverhang'], h + 2 * e['lidOverhang']
    lip_h = e['lidLipDepth']
    shell_t = e['lidHeight'] - lip_h

    shell = mk.box('LID_shell', (lw, lh, shell_t), M['absGrey'], col,
                   bevel=e['cornerFillet'], segments=5, corner_axis='z')
    # The shell occupies the cut the box was cut for, so the closed enclosure is
    # exactly `d` deep and the lid's outer face is flush with the rim plane.
    lrig = P(shell, enc_rig, (0, 0, d / 2.0 - shell_t / 2.0))
    # lip as a WALL, not a slab: four bars forming a tray that enters the cavity
    # inboard of the gasket land, and leaves the middle of the lid free for the
    # window.
    #
    # It hangs from the lid's INNER face, which is at -shell_t/2 in this frame --
    # the face the box's rim plane meets when the lid closes. Every lid-face part
    # used to be placed from the rim plane as if it were the shell's centre, so
    # the lip, the gasket, the window, its bezel and the rating pad all sat
    # shell_t/2 = 2.5 mm further out than the surface they belong to: the bezel
    # and the pad floated proud of the lid, and the gasket was buried inside the
    # shell where it could not seal anything. The hinges and latches were already
    # written against the centre, which is what made the discrepancy visible.
    lt = e['wall'] + 1.0
    ld = land_geometry(e)
    lip_w = 2.0 * ld['lip_x']
    lip_hgt = 2.0 * ld['lip_y']
    for sy in (1, -1):
        P(mk.box('LID_lip_%d' % sy, (lip_w, lt, lip_h), M['absGrey'], col,
                 bevel=1.0), lrig,
          (0, sy * (lip_hgt - lt) / 2.0, -shell_t / 2.0 - lip_h / 2.0))
    for sx in (1, -1):
        P(mk.box('LID_lip_x%d' % sx, (lt, lip_hgt - 2 * lt, lip_h), M['absGrey'],
                 col, bevel=1.0),
          lrig, (sx * (lip_w - lt) / 2.0, 0, -shell_t / 2.0 - lip_h / 2.0))

    # gasket ring: four bars sitting exactly ON the mouth land, one gasketDepth
    # deep, so that closing the lid squeezes rubber between the land and the
    # lid's inner face rather than bringing two faces of plastic together.
    gw, gd = e['gasketWidth'], e['gasketDepth']
    zg = -shell_t / 2.0 - LEDGE_RECESS - gd / 2.0
    for sy in (1, -1):
        P(mk.box('LID_gasket_%d' % sy, (2.0 * ld['cx'] + gw, gw, gd),
                 M['gasket'], col), lrig, (0, sy * ld['cy'], zg))
    for sx in (1, -1):
        P(mk.box('LID_gasket_x%d' % sx, (gw, 2.0 * (ld['cy'] - gw / 2.0), gd),
                 M['gasket'], col), lrig, (sx * ld['cx'], 0, zg))

    # ---- display window --------------------------------------------------
    # The sheet asks for the OLED "Mounted", and it is -- on a bracket, 58 mm
    # behind the lid, which makes it invisible from outside and pointless. A
    # smoked polycarbonate window over it is what turns a mounted display into a
    # fitted one, and it is the only interruption the lid face gets.
    #
    # The aperture is cut through the SHELL only: the lip is a wall, not a slab,
    # so there is nothing behind the window to cut. The glass then fills the
    # aperture flush.
    pc = R['topology']['pcb']
    o = R['topology']['oled']
    wx = PCBSTACK_X
    wy = -pc['h'] / 2.0 + o['moduleH'] / 2.0 + 8.0
    ap = mk.cutter('cut_win', (o['glassW'] + 2.0, o['glassH'] + 2.0, shell_t + 12.0),
                   col, lrig, (wx, wy, shell_t / 2.0))
    mk.boolean(shell, [ap], expect_removal=False)
    # the glass fills the aperture it was cut for: centred ON the shell's mid
    # plane, 0.2 mm proud either side, so it reads as glazing rather than a slab
    # lying on the door
    P(mk.box('LID_win', (o['glassW'] + 1.2, o['glassH'] + 1.2, shell_t + 0.4),
             M['winSmoke'], col), lrig, (wx, wy, 0.0))
    bw2, bh2 = o['glassW'] + 15.0, o['glassH'] + 15.0
    for sy in (1, -1):
        P(mk.box('LID_wbez_y%d' % sy, (bw2, 7.5, 2.4), M['absGreyDeep'], col,
                 bevel=0.8), lrig, (wx, wy + sy * (bh2 - 7.5) / 2.0,
                                    shell_t / 2.0 + 1.2))
    for sx in (1, -1):
        P(mk.box('LID_wbez_x%d' % sx, (7.5, bh2 - 15.0, 2.4), M['absGreyDeep'], col,
                 bevel=0.8), lrig, (wx + sx * (bw2 - 7.5) / 2.0, wy,
                                    shell_t / 2.0 + 1.2))
    MARK_ANCHORS['lid_window'] = (wx, wy, bw2, bh2)
    MARK_ANCHORS['lid_face_z'] = shell_t / 2.0
    # rating label, injected-moulded legend as a shallow raised pad
    pw, ph, pd = e['plateMm']
    P(mk.box('LID_label', (pw, ph, pd), M['absGreyDeep'], col, bevel=0.6),
      lrig, (-lw / 2.0 + pw / 2.0 + 14.0, lh / 2.0 - ph / 2.0 - 14.0,
             shell_t / 2.0 + pd / 2.0))
    MARK_ANCHORS['lid_pad'] = (-lw / 2.0 + pw / 2.0 + 14.0,
                               lh / 2.0 - ph / 2.0 - 14.0,
                               shell_t / 2.0 + pd)

    # ---- hinges ----------------------------------------------------------
    # Pin centre exactly on the rim plane and outside the moulding at
    # x = -(w/2 + 4), so the lid swings clear of the box's own side wall.
    for i in range(e['hingeCount']):
        hy = -mirror_span(e['hingeCount'], i) * 30.0
        P(mk.box('LID_hinge_leaf_%d' % i, (20.0, 26.0, 3.4), M['steelDark'], col,
                 bevel=0.7), lrig, (-lw / 2.0 + 5.0, hy, shell_t / 2.0 + 1.7))
        # The pin and its knuckles sit ON THE RIM PLANE, which is
        # -shell_t/2 in this frame -- not at 0, which is the shell's own
        # mid-plane. The two leaves are 13.7 mm apart in depth and the rim plane
        # is the mid-plane between them, so a pin at the shell's centre put every
        # knuckle 2.5 mm in front of the axis it was supposed to be turning on.
        P(mk.cyl('LID_hinge_pin_%d' % i, 4.6, 30.0, M['nickel'], col, axis='y'),
          lrig, (-(w / 2.0 + 4.0), hy, -shell_t / 2.0))
        for k in (-1, 1):
            P(mk.cyl('LID_hinge_knk_%d_%d' % (i, k), 5.6, 4.4, M['steelDark'], col,
                     axis='y'), lrig, (-(w / 2.0 + 4.0), hy + k * 8.0, -shell_t / 2.0))
        P(mk.box('ENC_hinge_leaf_%d' % i, (16.0, 26.0, 3.4), M['steelDark'], col,
                 bevel=0.7), enc_rig, (-w / 2.0 - 4.0, hy, d / 2.0 - 12.0))

    # ---- latches ---------------------------------------------------------
    # Keeper on the body's side wall, draw hook on the lid's face: the load path
    # an over-centre latch actually has.
    for i in range(e['latchCount']):
        ly = -mirror_span(e['latchCount'], i) * 32.0
        P(mk.box('ENC_latch_keeper_%d' % i, (13.0, 22.0, 10.0), M['nickel'], col,
                 bevel=1.1), enc_rig, (w / 2.0 + 2.0, ly, d / 2.0 - 9.0))
        P(mk.box('LID_latch_body_%d' % i, (15.0, 20.0, 6.5), M['nickel'], col,
                 bevel=1.3), lrig, (lw / 2.0 - 9.0, ly, shell_t / 2.0 + 3.2))
        P(mk.cyl('LID_latch_bail_%d' % i, 2.1, 24.0, M['steelDark'], col, axis='y'),
          lrig, (lw / 2.0 - 2.0, ly, shell_t / 2.0 - 3.0))
        P(mk.cyl('LID_latch_pivot_%d' % i, 2.3, 26.0, M['steelDark'], col, axis='y'),
          lrig, (lw / 2.0 - 11.0, ly, shell_t / 2.0 + 5.6))
    return lrig


def build_pcb_stack(M, col, R, enc_rig):
    """Carrier PCB, Heltec module, 2 x 18 header, radio shield can, OLED.

    Spec callouts satisfied here:
      'PCB + Standoffs (Rails for mounting)' -- the board sits in the moulded
          rails on four brass standoffs.
      '2 x 18 Header (Correct fit, no interference)' -- two 43.18 mm strips at
          the true 2.54 mm pitch, set to clear the enclosure wall.
      'Radio Module (LoRa/ESP32) (Appropriate size)' -- SX1262 shield can at the
          datasheet footprint.
      'OLED Display (Mounted)' -- SSD1306 module on its own bracket.
    """
    t, e = R['topology'], R['enclosure']
    p, hd, rc, o = t['pcb'], t['header'], t['radioModule'], t['oled']

    board = mk.box('PCB_board', (p['w'], p['h'], p['t']), M['pcbGreen'], col)
    brig = P(board, enc_rig, (PCBSTACK_X, 0, PCB_Z))
    # copper pour + soldermask inset, so the board is not a flat green rectangle
    P(mk.box('PCB_pour', (p['w'] - 9.0, p['h'] - 9.0, 0.08), M['fr4'], col),
      brig, (0, 0, p['t'] / 2.0 + 0.02))
    for k in range(7):
        P(mk.box('PCB_trace_%d' % k, (p['w'] - 20.0 - k * 3.0, 0.5, 0.05),
                 M['brass'], col), brig, (0, -p['h'] / 2.0 + 12.0 + k * 6.0,
                                          p['t'] / 2.0 + 0.06))

    # ---- standoffs -------------------------------------------------------
    # standoffCount standoffs, one per board corner, each standoffH tall. The
    # height was written twice before -- 12.0 here and 6.0 in the contract -- and
    # the position carried half of it, so neither number was the standoff's
    # height on its own.
    STAND_CORNERS = ((1, 1), (-1, 1), (1, -1), (-1, -1))
    if p['standoffCount'] != len(STAND_CORNERS):
        raise ValueError('pcb.standoffCount is %r but the carrier has %d corners'
                         % (p['standoffCount'], len(STAND_CORNERS)))
    for i, (sx, sy) in enumerate(STAND_CORNERS):
        px, py = sx * (p['w'] / 2.0 - 7.0), sy * (p['h'] / 2.0 - 7.0)
        P(mk.cyl('PCB_standoff_%d' % i, p['standoffDia'], p['standoffH'], M['brass'],
                 col, axis='z', dia2=p['standoffDia'] * 0.8), brig,
          (px, py, -p['t'] / 2.0 - p['standoffH'] / 2.0))
        P(mk.poly_prism('PCB_scr_%d' % i, mk.hexagon(6.0), 2.2, M['steelDark'], col),
          brig, (px, py, p['t'] / 2.0 + 1.1))

    # ---- the Heltec module ----------------------------------------------
    bw, bh = p['boardW'], p['boardH']
    by = p['h'] / 2.0 - bh / 2.0 - 4.0
    mod = mk.box('PCB_heltec', (bw, bh, 1.8), M['fr4'], col, bevel=0.8,
                 corner_axis='z')
    mr = P(mod, brig, (0.0, by, p['t'] / 2.0 + 0.9))
    # Both shields sit ON the module substrate. A previous version parented the
    # SX1262 can to the module but gave it a y derived from the BOARD origin, so
    # it hung 11 mm off the module's edge in free space -- visible in the
    # interior render as a can floating beside the board.
    P(mk.box('PCB_esp32_can', (18.0, 18.0, 2.5), M['shieldCan'], col, bevel=0.6),
      mr, (bw / 2.0 - 12.0, 4.5, 2.15))            # ESP32-S3 shield
    P(mk.box('PCB_radio_can', (rc['canW'], rc['canH'], rc['canD']), M['shieldCan'],
             col, bevel=0.7, corner_axis='z'),
      mr, (-bw / 2.0 + rc['canW'] / 2.0 + 3.0, -3.5, rc['canD'] / 2.0 + 1.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            P(mk.cyl('PCB_can_leg_%d_%d' % (sx, sy), 2.2, 1.8, M['gold'], col,
                     axis='z'),
              mr, (-bw / 2.0 + rc['canW'] / 2.0 + 3.0 + sx * (rc['canW'] / 2.0 - 2.4),
                   -3.5 + sy * (rc['canH'] / 2.0 - 2.4), 1.0))
    P(mk.box('PCB_esp32_ant', (13.0, 4.0, 1.1), M['gold'], col),
      mr, (bw / 2.0 - 12.0, -bh / 2.0 + 3.5, 1.65))   # antenna keep-out
    P(mk.cyl('PCB_led', 2.6, 1.2, M['oledLit'], col, axis='z'),
      mr, (-bw / 2.0 + 5.5, bh / 2.0 - 4.5, 1.4))

    # ---- 2 x 18 header ---------------------------------------------------
    strip, pitch = hd['stripLength'], hd['pitch']
    hy = by - strip / 2.0 + 2.0
    for i, sx in enumerate((-1, 1)):
        hx = sx * (bw / 2.0 + 5.5)
        P(mk.box('PCB_hdr_body_%d' % i, (hd['bodyW'], strip, hd['bodyH']),
                 M['absBlack'], col, bevel=0.5), brig,
          (hx, hy, p['t'] / 2.0 + hd['bodyH'] / 2.0 + 0.4))
        for k in range(hd['pinsPerRow']):
            py = hy - strip / 2.0 + (k + 0.5) * pitch
            for j, dxp in enumerate((-pitch / 2.42, pitch / 2.42)):
                P(mk.box('PCB_pin_%d_%d_%d' % (i, k, j),
                         (hd['pinSq'], hd['pinSq'], hd['pinH']), M['gold'], col),
                  brig, (hx + dxp, py,
                         p['t'] / 2.0 + hd['bodyH'] + hd['pinH'] / 2.0 + 0.4))

    # ---- OLED on its bracket --------------------------------------------
    oy = -p['h'] / 2.0 + o['moduleH'] / 2.0 + 8.0
    orr = P(mk.box('PCB_oled_bracket', (o['moduleW'] + 9.0, o['moduleH'] + 9.0, 2.2),
                   M['absBlack'], col, bevel=1.1, corner_axis='z'),
            brig, (0.0, oy, p['t'] / 2.0 + 1.1))
    P(mk.box('PCB_oled_mod', (o['moduleW'], o['moduleH'], o['moduleD']), M['fr4'],
             col, bevel=0.6), orr, (0, 0, 1.9))
    P(mk.box('PCB_oled_glass', (o['glassW'], o['glassH'], 1.1), M['oledGlass'], col),
      orr, (0, 0, 3.2))
    P(mk.box('PCB_oled_lit', (o['glassW'] - 2.2, o['glassH'] - 2.2, 0.35),
             M['oledLit'], col), orr, (0, 0, 3.85))
    for k in range(8):
        P(mk.box('PCB_lcd_conn_%d' % k, (1.1, 0.9, 0.5), M['gold'], col),
          orr, ((k - 3.5) * 2.2, -o['moduleH'] / 2.0 + 1.5, 2.6))

    # ---- passives --------------------------------------------------------
    # Real 0603 and 0805 bodies at real scale, in the margins the headers and the
    # OLED bracket actually leave free: outboard of the header pins at |x| >= 36,
    # and clear of the corner standoffs in y. A board with no passives reads as
    # bare laminate; these are the texture that says "assembly".
    for i in range(16):
        k, r = divmod(i, 4)
        sx = (-1 if k % 2 else 1) * (36.0 + (k // 2) * 5.0)
        sy = -24.0 + r * 6.5
        P(mk.box('PCB_r_%d' % i, (1.6, 0.8, 0.5),
                 M['absBlack'] if i % 3 else M['cellCap'], col),
          brig, (sx, sy, p['t'] / 2.0 + 0.27))
    for i, (sx, sy) in enumerate(((46.0, 4.0), (-46.0, 4.0), (46.0, -14.0))):
        P(mk.cyl('PCB_c_%d' % i, 3.4, 5.4, M['nylonPa66'], col, axis='z'),
          brig, (sx, sy, p['t'] / 2.0 + 2.7))
        P(mk.cyl('PCB_c_can_%d' % i, 3.4, 0.8, M['cellCap'], col, axis='z'),
          brig, (sx, sy, p['t'] / 2.0 + 5.8))
    return brig


def build_wiring(M, col, R, enc_rig):
    """The parts of an enclosure that are not the board.

    A cavity containing one PCB on a white floor reads as a render of a PCB, not
    of a junction box. What is actually inside a node like this, and what makes
    the interior view legible, is the infrastructure: screw terminals to land the
    sensor cores on, a buck converter for the 12 V rail, a fuse, and the internal
    tails running from each gland up to the terminals. None of it is drawn on the
    sheet -- it is what the sheet's "Cable Glands (Proper routing)" implies.

    PLACEMENT. The first attempt put the terminal blocks at the same depth as the
    board and inside its x range, so a 9 mm block and a 1.6 mm laminate occupied
    the same volume and the interior shot came back as gold screws growing out of
    a PCB. Everything here now lives in the 12 mm floor strips ABOVE and BELOW
    the board, which is also where it lives in a real enclosure: the board spans
    the cavity, the terminals sit in the margin under it.
    """
    e = R['enclosure']
    w, h, d = e['w'], e['h'], e['d']
    floor_z = -d / 2.0 + e['wall'] + 6.0
    pc = R['topology']['pcb']
    # 6 mm, not 7: the strip is flush against the cavity wall at +/-52.5 and a
    # 13 mm module centred 7 mm out from a 40 mm half-board pokes through it.
    margin_y = pc['h'] / 2.0 + 6.0        # centre of the strip beside the board

    # 4-way screw terminal blocks, on the cavity floor under the board's edge
    for blk, bx in ((0, 34.0), (1, -8.0)):
        base = mk.box('WIR_term_%d' % blk, (40.0, 12.0, 10.0),
                      M['absBlack'] if blk else M['nylonPa66'], col, bevel=1.0)
        trig = P(base, enc_rig, (bx, -margin_y, floor_z + 5.0))
        for k in range(4):
            P(mk.box('WIR_screw_%d_%d' % (blk, k), (6.4, 7.0, 1.4), M['brass'], col),
              trig, (-13.5 + k * 9.0, 0, 5.6))
            P(mk.cyl('WIR_cage_%d_%d' % (blk, k), 4.4, 3.0, M['brass'], col, axis='z'),
              trig, (-13.5 + k * 9.0, 0, 3.6))

    # buck converter: a potted brick, the black module in the reference interior
    conv = mk.box('WIR_dcdc', (38.0, 12.0, 13.0), M['absBlack'], col, bevel=1.5)
    crig = P(conv, enc_rig, (-40.0, margin_y, floor_z + 6.5))
    P(mk.cyl('WIR_dcdc_coil', 9.0, 8.0, M['absGreyDeep'], col, axis='z'),
      crig, (-9.0, 0, 7.0))
    P(mk.box('WIR_dcdc_pads', (11.0, 10.0, 2.0), M['brass'], col),
      crig, (13.0, 0, -5.5))

    # blade fuse holder and its fuse, in the same strip
    P(mk.box('WIR_fuse_holder', (26.0, 12.0, 11.0), M['absBlack'], col, bevel=1.2),
      enc_rig, (-62.0, margin_y, floor_z + 5.5))
    P(mk.box('WIR_fuse', (17.0, 6.0, 7.0), M['nylonPa66'], col, bevel=0.8),
      enc_rig, (-62.0, margin_y, floor_z + 15.0))

    # SMA bulkhead through the TOP wall, with a short pigtail to the radio.
    # Through the top, not the bottom: the bottom wall is fully occupied by the
    # three glands, and a fourth penetration in the water-facing face is the one
    # place a leak is guaranteed to find.
    P(mk.poly_prism('WIR_sma_nut', mk.hexagon(13.0), 4.0, M['nickel'], col, axis='y'),
      enc_rig, (58.0, h / 2.0 + 2.0, floor_z + 22.0))
    P(mk.cyl('WIR_sma', 9.5, 20.0, M['nickel'], col, axis='y'),
      enc_rig, (58.0, h / 2.0 + 4.0, floor_z + 22.0))
    P(mk.cyl('WIR_sma_pin', 2.6, 16.0, M['gold'], col, axis='y'),
      enc_rig, (58.0, h / 2.0 + 12.0, floor_z + 22.0))

    # internal tails: gland -> terminal block, plus the pigtail. Drawn as curves
    # with a body and a sag, because a straight rod between two holes is the
    # clearest tell that nothing was ever assembled.
    curve = bpy.data.curves.new('INNER_loom', 'CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = 2.0
    curve.bevel_resolution = 3
    n, sp = e['glandCount'], e['glandSpacing']
    gx0 = -(n - 1) * sp / 2.0
    for i in range(n):
        gx = gx0 + i * sp
        tx = (34.0 if i < 2 else -8.0) - 10.0 + (i % 4) * 7.0
        pts = [(gx, -h / 2.0 - 2.0, floor_z + 3.0),
               (gx + (tx - gx) * 0.45, -h / 2.0 + 10.0, floor_z + 5.0),
               (tx, -margin_y + 7.0, floor_z + 11.0)]
        sp_ = curve.splines.new('BEZIER')
        sp_.bezier_points.add(len(pts) - 1)
        for bp, p in zip(sp_.bezier_points, pts):
            bp.co = Vector(p)
            bp.handle_left_type = bp.handle_right_type = 'AUTO'
    # antenna pigtail, top wall down to the board
    pts = [(58.0, h / 2.0 + 2.0, floor_z + 22.0),
           (56.0, h / 2.0 - 14.0, floor_z + 20.0),
           (44.0, pc['h'] / 2.0 - 6.0, floor_z + 8.0)]
    sp_ = curve.splines.new('BEZIER')
    sp_.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp_.bezier_points, pts):
        bp.co = Vector(p)
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    obj = bpy.data.objects.new('INNER_loom', curve)
    col.objects.link(obj)
    obj.data.materials.append(M['rubberBlack'])
    obj.matrix_world = mk.rigid_of(enc_rig)
    return obj


def build_battery(M, col, R, enc_rig):
    """Two 18650 cells in a retaining frame.

    Spec sheet fix: "Battery Placement -- Overlapping cells, Incorrect spacing"
    becomes "Correct spacing, Proper orientation". The cells lie side by side
    with a real gap inside a frame that cradles them; the previous build had
    them intersecting.
    """
    c, e = R['topology']['cell18650'], R['enclosure']
    d, l, gap = c['d'], c['l'], c['gap']
    hw, he = c['holderWall'], c['holderEndCap']

    frame = mk.box('BAT_frame', (2 * d + gap + 2 * hw, l + 2 * he, d + 2 * hw),
                   M['absBlack'], col, bevel=2.5, segments=3)
    frig = P(frame, enc_rig, (BATT_X, 0,
                              -e['d'] / 2.0 + e['wall'] + 1.0 + (d + 2 * hw) / 2.0))

    for i in range(2):
        cx = -(d + gap) / 2.0 + i * (d + gap)
        bore = mk.cutter_cyl('cut_cell_%d' % i, d + 0.6, l + 34.0, col, frig,
                             (cx, 0, 0), axis='y')
        mk.boolean(frame, [bore], expect_removal=False)
    # A slot in the frame wall so the cells can actually be pushed out, and so
    # the cell underneath is visible as a CELL.
    #
    # The slot was 70 % of the cell's diameter over 40 % of its length, which
    # showed a 13 x 26 mm patch of a 40 mm-diameter-looking blue rectangle in a
    # black surround. A 18650 is 18.4 mm across and 65 long: the two things that
    # say "cell" are the length of the cylinder and the curved highlight running
    # down it. At 70 % x 40 % there was not enough of either, so the battery
    # compartment read as a dark cabinet with two blue windows in it. Opening it
    # to 86 % of the diameter over 78 % of the length gives the specular a run to
    # travel along and costs the holder nothing structural -- the cells are held
    # at their ends, and the ends are still solid.
    # ONE window across both cells rather than two slots, one per cell.
    #
    # At 86 % of a cell's diameter two slots leave 30 % of the frame's front face
    # standing between and beside them, and what that builds is a dark cabinet
    # with two blue windows in it -- the read the interior panel actually had.
    # The sheet's own interior photograph is two full cells side by side in a
    # cradle, so the frame keeps only what a cradle has: the end caps, and a 2 mm
    # lip down each side. The cells are still held at their ends, and the
    # retaining clips still cross their middles.
    win = mk.cutter('cut_batt_window', (2 * d + gap, l * 0.90, d + 12.0), col,
                    frig, (0, 0, d / 2.0 + 1.0))
    mk.boolean(frame, [win], expect_removal=False)

    for i in range(2):
        cx = -(d + gap) / 2.0 + i * (d + gap)
        P(mk.cyl('BAT_cell_%d' % i, d, l, M['cellWrap'], col, axis='y', verts=40,
                 bevel=1.4, segments=3), frig, (cx, 0, 0))
        for k, sy in ((0, 1), (1, -1)):
            P(mk.cyl('BAT_term_%d_%d' % (i, k), d - 1.6, 1.4, M['cellCap'], col,
                     axis='y'), frig, (cx, sy * (l / 2.0 + 0.6), 0))
    # Retaining clips across each cell window. A holder grips the cell along its
    # length, and that is the engineering reason, but the rendering reason is the
    # one that decided it: an opening onto a dark blue cylinder is a flat blue
    # rectangle, because the shading gradient that says "round" only runs across
    # 30 degrees of arc and the wrap is dark to begin with. A bar across the
    # opening gives the eye the occlusion cue the shading was not carrying.
    for i in range(2):
        cx = -(d + gap) / 2.0 + i * (d + gap)
        for k, cy in ((0, -l * 0.26), (1, l * 0.26)):
            P(mk.box('BAT_clip_%d_%d' % (i, k), (d + 0.6, 3.2, 3.0),
                     M['absGreyDeep'], col, bevel=0.8),
              frig, (cx, cy, d / 2.0 + hw - 0.9))

    return frame, frig


def build_solar(M, col, R, mast_rig):
    """Solar panel on a genuinely adjustable mount.

    Sheet: 'Solar Panel (Adjustable Mount)'. The mount is the point: two
    gusseted side plates on a pole collar, a pivot bolt through the panel's
    centre of pressure, and a slotted arc of holes so the tilt can be re-set on
    site for latitude and season. A welded-solid bracket would satisfy the
    drawing and not the callout.

    The pivot has to be a real joint, not a bolt through the middle of a solid:
    the plate carries a lug on each side and the bolt passes through both, which
    is what lets the arc holes next to it do anything.
    """
    sp, sm, m = R['topology']['solarPanel'], R['topology']['solarMount'], R['mast']
    tilt = sp['tiltDeg']
    collar_y = m['length'] - 56.0
    px = sp['pivotX']
    tilt_r = radians(tilt)

    # THE ARRAY PIVOTS ON THE BRACKET'S TOP-FRONT CORNER, and that corner is the
    # one place a solid plate box and a 4 mm slab laid across it at 22 degrees can
    # meet: everything behind that point is under the panel's plane, so the plate
    # clears the array instead of standing up through it -- which is what the two
    # marks on the panel's face were, in every frame, at exactly the plates' two x
    # positions.
    #
    # The plate's centre is (0, plateLift, plateH/2 - 4) and it is plateW tall, so
    # that corner is (plateLift + plateW/2, plateH - 4). The first version of this
    # folded the plate's half-HEIGHT into the depth as well -- the same expression
    # with one term too many -- and put the pivot 25 mm above the bracket, taking
    # the panel, its bolt, its lugs and all six arc holes with it.
    pivot_z = sm['plateH'] - 4.0

    # THE BRACKET'S HEIGHT IS SOLVED, NOT CHOSEN. A 200 mm array on a 58 mm
    # bracket is a lever, and the thing it swings into is the pole it is bolted
    # to: the panel rises at tiltDeg from the pivot, so the closest the two ever
    # come is the pole's top rim on the panel's LOW side, od/2 forward of the
    # pole's axis. Every figure on the right of this is the contract's or solved
    # from one -- ARRAY_CLEAR is the bracket's own, and it is the gap the array
    # needs so it can be bolted up without pre-loading the pole's cap.
    #
    # The pivot is on the panel's UNDERSIDE, because the underside is what rides
    # on the plate's corner; the mid-plane the panel's own box is centred on sits
    # d/2 further along the array's normal, and the placement below carries it
    # there. With the mid-plane on the corner instead, the plate's top edge stood
    # 2.2 mm up into the underside over the last 5 mm of the plate.
    ARRAY_CLEAR = 6.0
    pole_axis_lift = (pivot_z - m['od'] / 2.0) * tan(tilt_r)
    pivot_h = m['length'] + ARRAY_CLEAR - pole_axis_lift
    plate_lift = pivot_h - sm['plateW'] / 2.0 - collar_y
    pivot_y = sm['plateW'] / 2.0 + plate_lift

    collar = mk.tube('SOL_collar', m['od'] + 7.0, 3.2, sm['collarHeight'],
                     M['galvSteel'], col, axis='y', verts=40, rim_bevel=0.8)
    crig = P(collar, mast_rig, (0, collar_y, 0))
    # The collar's clamp: two ears and a bolt through them.
    #
    # The bolt used to be an 82 mm rod lying along the collar's own axis at 39 mm
    # from its centre -- that is, a rod through the pole, with nothing on either
    # side of it and nothing for it to squeeze. It survived every render because a
    # bolt-shaped object near a joint reads as a fastener until you look at what it
    # is fastening, and this one is the joint that carries a 200 mm panel's
    # leverage in a gust.
    for k in (-1, 1):
        P(mk.box('SOL_ear_%d' % k, (12.0, 26.0, 26.0), M['galvSteel'], col,
                 bevel=1.0), crig, (k * 9.0, 0.0, 31.0))
    P(mk.cyl('SOL_clampbolt', sm['clampBoltDia'], 34.0, M['steelDark'], col,
             axis='x'), crig, (0.0, 0.0, 31.0))
    P(mk.poly_prism('SOL_clamp_nut', hex_across_flats(nut_across_flats(8.0)), 5.6,
                    M['steelDark'], col, axis='x'), crig, (18.5, 0.0, 31.0))

    # THE SADDLE IS WHAT MAKES THESE SIDE PLATES ON A POLE COLLAR.
    #
    # pivotX puts them 52 mm off the pole's axis, which is a bracket 24 mm wider
    # than the collar they are meant to stand on: the plates, and the gusset that
    # was supposed to brace them, sat in the air on both sides of the mast with
    # nothing joining them to anything. The saddle spans that gap -- 1 mm INTO the
    # collar's wall at one end, because that joint is a weld and a weld is
    # material, and the plate's inner face at the other -- and its top tapers from
    # full height at the plate down to 8 mm at the collar, so the block reads as
    # the bracket's arm. The contract's note for this mount has said "two gusseted
    # side plates on a pole collar" since the rebuild started; this is the half of
    # it the geometry never had.
    SADDLE_H, SADDLE_END, SADDLE_Y = 24.0, 8.0, 44.0
    saddle_in = m['od'] / 2.0 + 1.0
    saddle_len = px - saddle_in
    saddle_n = Vector((-(SADDLE_H - SADDLE_END) / saddle_len, 1.0, 0.0))
    saddle_n.normalize()
    saddle_off = saddle_n.dot(Vector((saddle_len / 2.0, SADDLE_H / 2.0, 0.0)))
    # it sits ON the collar: overlapping its top by 16 mm and rising SADDLE_H
    saddle_up = sm['collarHeight'] / 2.0 - 16.0 + SADDLE_H / 2.0

    for si, sx in enumerate((-1, 1)):
        P(mk.wedge('SOL_saddle_%d' % si, (saddle_len, SADDLE_H, SADDLE_Y),
                   M['galvSteel'], col, cut=(tuple(saddle_n), saddle_off),
                   bevel=1.0), crig,
          (sx * (saddle_in + saddle_len / 2.0), saddle_up, 0.0))
        P(mk.box('SOL_plate_%d' % si, (sm['plateThick'], sm['plateW'], sm['plateH']),
                 M['galvSteel'], col, bevel=1.2), crig,
          (sx * (px + sm['plateThick'] / 2.0), plate_lift,
           sm['plateH'] / 2.0 - 4.0))
        # The tilt arc: the row of holes the locking bolt moves between, which is
        # the whole mechanism of an "adjustable" mount and the reason the panel
        # pivots instead of being welded to the pole.
        #
        # The holes are on a circle ABOUT THE PIVOT, which is what an arc of
        # adjustment is. The old ones were on a circle about a point 30 mm forward
        # of the bracket's centre with a radius of 30, which put all three of them
        # clear of the plate in open air -- three bolt heads and a washer stack
        # floating beside the mount in every frame.
        r_arc = sm['plateH'] / 2.0 - 3.0
        for k in range(sm['arcSlots']):
            a = radians(15.0 + k * 20.0)
            # the head sits OUTBOARD of the plate, because the saddle is against
            # its inner face and a bolt standing 1.5 mm proud of that face would
            # be a bolt with nowhere to put its head
            P(mk.cyl('SOL_arc_%d_%d' % (si, k), 5.2, sm['plateThick'] + 2.0,
                     M['steelDark'], col, axis='x'),
              crig, (sx * (px + sm['plateThick'] / 2.0 + 2.0),
                     pivot_y - r_arc * sin(a), pivot_z - r_arc * cos(a)))

    # THE TILT IS FROM HORIZONTAL, and the rotation is 90 - tilt for that reason.
    #
    # tiltDeg is 22 and its own provenance is I2 in the mast registry -- "20 deg
    # for the Indian latitude band" -- and a solar panel's tilt is the angle of
    # its FACE from the ground. The build applied it as a rotation of -22 deg to
    # a panel that started life standing on edge, which produced a panel 22 deg
    # off VERTICAL: a 68-degree wall over the box, facing the horizon. Every
    # render showed it and nothing said so, because 22 appears in the source next
    # to a rotation of 22 and the arithmetic looks like it agrees.
    #
    # (pivot_y / pivot_z are solved at the top of this function, because the mount
    # plates and the tilt arc are built from them before the panel exists.)
    panel = mk.box('SOL_panel', (sp['w'], sp['h'], sp['d']), M['absGreyDeep'], col,
                   bevel=3.2, segments=4)
    # The array's frame, solved once for everything that hangs off it: `pnorm` is
    # the panel's own front-face normal in the collar's frame, so the mid-plane
    # the box is centred on rides d/2 along it from the pivot on the underside,
    # and the lugs at local (kx, 0, -13) hang 13 mm the other way.
    rot_panel = (-(90.0 - tilt), 0, 0)
    R_panel = Matrix.Rotation(radians(rot_panel[0]), 4, 'X')
    pnorm = R_panel @ Vector((0.0, 0.0, 1.0))
    mid = Vector((0.0, pivot_y, pivot_z)) + pnorm * (sp['d'] / 2.0)
    prig = P(panel, crig, tuple(mid), rot_panel)
    f = sp['frame']
    P(mk.box('SOL_cells', (sp['w'] - 2 * f, sp['h'] - 2 * f, 0.5), M['solarCell'],
             col), prig, (0, 0, sp['d'] / 2.0 + 0.25))
    ncell = 10
    for k in range(1, ncell):
        P(mk.box('SOL_finger_%d' % k, (1.4, sp['h'] - 2 * f, 0.25), M['nickel'], col),
          prig, (-sp['w'] / 2.0 + f + k * (sp['w'] - 2 * f) / ncell, 0,
                 sp['d'] / 2.0 + 0.45))
    P(mk.box('SOL_busbar', (sp['w'] - 2 * f, 2.4, 0.25), M['nickel'], col),
      prig, (0, 0, sp['d'] / 2.0 + 0.45))
    # panel back rails AND the pivot lugs the bolt actually passes through
    for k in (-1, 1):
        P(mk.box('SOL_rail_%d' % (k + 1), (sp['w'], 6.0, 9.0), M['galvSteel'], col,
                 bevel=0.9), prig, (0, k * (sp['h'] / 2.0 - 6.0), -6.5))
        P(mk.box('SOL_lug_%d' % (k + 1), (6.0, 20.0, 18.0), M['galvSteel'], col,
                 bevel=1.0), prig, (k * (px - 4.0), 0.0, -13.0))
    # The pivot bolt passes through the panel's BACK LUGS, not through the panel.
    # Its old position was the array's own mid-plane, so an 8 mm bolt crossed a
    # 4 mm slab and stood 2 mm proud of the face on both sides -- the two marks on
    # the panel in every production frame were a fastener through the glass.
    lug = R_panel @ Vector((0.0, 0.0, -13.0))
    P(mk.cyl('SOL_pivot', sm['pivotBoltDia'], 2 * px + sm['plateThick'] * 2 + 8.0,
             M['steelDark'], col, axis='x'), crig,
      (0.0, mid.y + lug.y, mid.z + lug.z))
    P(mk.poly_prism('SOL_pivot_nut', mk.hexagon(11.0), 5.6, M['steelDark'], col,
                    axis='x'), crig,
      (px + sm['plateThick'] + 3.0, mid.y + lug.y, mid.z + lug.z))
    return prig


def build_soil_sensor(M, col, R, mast_rig):
    """Sealed soil sensor on a bolted bracket, tines at the correct depth.

    Sheet fix: "Sensor Mounting -- Disconnected mount, Tines below soil" becomes
    "Proper bracket, Tines at correct depth". So the bracket is not a stub: it
    is a real fabricated L -- a band clamp, a horizontal arm, and a drop plate
    that carries the body down to where the tines can actually reach the soil.
    A sensor clamped at the clamp's own height would leave the tines hanging in
    mid air, which is the defect the sheet lists as fixed.
    """
    s, m = R['topology']['soilSensor'], R['mast']
    # The bracket's own band width, not the pole clamp's. They are the same 26 mm
    # today, but the pole clamp's band wraps the pole while this one wraps the
    # tube's bracket, and those are different parts that were sharing a number.
    clamp = band_clamp(M, col, R, mast_rig, s['clampY'], 'SOIL_clamp',
                       band_w=s['bracketClampW'])

    out_x = -(s['bracketArm'] / 2.0 + 13.0)
    arm = mk.box('SOIL_arm', (s['bracketArm'], 22.0, 18.0), M['galvSteel'], col,
                 bevel=1.6)
    arig = P(arm, clamp, (out_x, 0, m['od'] / 2.0 + 6.0))

    # drop plate from the arm down to the body
    drop_h = s['clampY'] - s['bodyY'] - s['bodyH'] / 2.0 + 8.0
    P(mk.box('SOIL_drop', (10.0, drop_h, 18.0), M['galvSteel'], col, bevel=1.4),
      arig, (-s['bracketArm'] / 2.0, -drop_h / 2.0 - 8.0, 0.0))
    # gusset at the corner, which is what a fabricated bracket always has
    P(mk.wedge('SOIL_gusset', (s['bracketArm'] * 0.7, 34.0, 12.0), M['galvSteel'],
               col, cut=((0, 1, 0), 0.0), bevel=1.0),
      arig, (-s['bracketArm'] / 2.0 + s['bracketArm'] * 0.35, -26.0, 0.0))

    body = mk.box('SOIL_body', (s['bodyW'], s['bodyH'], s['bodyD']), M['pvcWhite'],
                  col, bevel=6.0, segments=5, corner_axis='z')
    brig = P(body, arig, (-(s['bracketArm'] / 2.0 + s['bodyW'] / 2.0),
                          s['bodyY'] - s['clampY'], m['od'] / 2.0 * 0.4 + 4.0))
    P(mk.box('SOIL_seam', (s['bodyW'] - 5.0, s['bodyH'] - 5.0, 1.4), M['absGreyDeep'],
             col, bevel=0.6), brig, (0, 0, s['bodyD'] / 2.0 - 4.0))
    P(mk.cyl('SOIL_gland', 11.0, 12.0, M['nylonPa66'], col, axis='y'),
      brig, (0, s['bodyH'] / 2.0 + 3.0, 0))
    for i in range(s['tineCount']):
        tx = (i - (s['tineCount'] - 1) / 2.0) * s['tinePitch']
        P(mk.cyl('SOIL_tine_%d' % i, s['tineDia'], s['tineL'], M['absBlack'], col,
                 axis='y', verts=18, dia2=s['tineDia'] * s['tineTaper']),
          brig, (tx, -s['bodyH'] / 2.0 - s['tineL'] / 2.0 + 5.0, -3.0))
        # a bright band near the tip so the burial depth is readable in a render
        P(mk.cyl('SOIL_tine_tip_%d' % i, s['tineDia'] * 0.72, 10.0, M['steelDark'],
                 col, axis='y', verts=18),
          brig, (tx, -s['bodyH'] / 2.0 - s['tineL'] + 12.0, -3.0))
    return body, brig


def build_stilling_tube(M, col, R, mast_rig):
    """A real hollow stilling tube with a bolted collar and the transducer hung
    inside it.

    Sheet fix: "Ultrasonic Sensor -- Enclosed in solid tube, Not acoustically
    valid" becomes "Hollow stilling tube, Realistic mounting". So: an
    open-ended pipe with ingress slots, a bolted mounting collar with ears, and
    the head hung on a blanking clearance calculated from the datasheet's own
    minimum range rather than picked to look nice.
    """
    st, j, m = R['stillingTube'], R['topology']['jsn'], R['mast']
    od, wall, ln = st['od'], st['wall'], st['length']
    tr = rig('TUB_rig', TUBE_POS)

    t = mk.tube('TUB_tube', od, wall, ln, M['pvcPipe'], col, axis='y', verts=44,
                rim_bevel=1.4)
    P(t, tr, (0, 0, 0))

    # ---- cutaway window --------------------------------------------------
    # Only the UPPER part opens, and only the front wall. Two earlier attempts
    # got this wrong in instructive ways: a cutter wide enough to span the pipe
    # removed the whole front hemisphere over a 150 mm band and the tube stopped
    # reading as a pipe at all, and one deep enough to reach the bore cut through
    # both walls. This one is a real inspection window -- 55 % of the bore wide,
    # centred on the front wall, 24 mm deep so it clears the 2.6 mm wall with
    # margin and nothing else.
    # The window's AZIMUTH is a contract number now. It used to face +z flat,
    # which was right when the tube stood beside the box and every camera of
    # interest sat south of it; with the tube out on a +x boom the bearing that
    # matters is the sensors view's own (46.7 deg), so the cutter turns with it.
    # Placed with a fresh matrix rather than mk.cutter because the cutter helper
    # has no rotation argument -- and rotating only its OFFSET would leave the
    # box tangent to a circle it no longer touches.
    win_w = od * st['windowWidth']
    az = radians(st['windowAzDeg'])
    win_y = ln / 2.0 - st['windowHeight'] / 2.0 - 34.0
    win = mk.box('cut_win', (win_w, st['windowHeight'], 24.0), None, col)
    win.matrix_world = (tr
                        @ Matrix.Translation((od / 2.0 * sin(az), win_y,
                                              od / 2.0 * cos(az)))
                        @ Matrix.Rotation(az, 4, 'Y'))
    mk.boolean(t, [win], expect_removal=False)

    # ---- ingress slots ---------------------------------------------------
    # D15 leaves the hole count OPEN, so these two slots are a render pattern,
    # recorded as such rather than as a sourced feature.
    #
    # A SLOT IS A WINDOW IN THE WALL, NOT A BAND OUT OF THE PIPE. The first
    # version cut `od * 0.55` (41 mm) wide at +/- `od / 2` -- a box whose inner
    # edge is at x = 17 and whose outer edge is 20 mm past the rim at 37.5. Two
    # of those remove every scrap of wall for |x| > 17 over the slot's height,
    # so the 430 mm tube rendered with a NECK 34 mm tall: a pipe that looks
    # snapped and glued back together, which is exactly what it looked like in
    # the exploded view. 18 mm wide at od/4 leaves 10 mm of shell outboard of
    # each slot and the silhouette round.
    for i in range(st['slotCount']):
        sl = mk.cutter('cut_slot_%d' % i, (od * 0.24, st['slotWidth'], od * 2.0), col,
                       tr, (mirror_span(st['slotCount'], i) * od / 4.0,
                            -ln / 2.0 + st['slotCentreY'], 0.0))
        mk.boolean(t, [sl], expect_removal=False)

    # ---- collar with bolt ears -------------------------------------------
    # A clamp band, not a flange. The first version was od + 15 with a 30 mm
    # face, which read in the sensors view as a jar lid sitting on the pipe: a
    # collar is a strap that grips the tube, so it is od + 9 and collarHeight tall, and
    # the ears are the flat pads the bolt pulls together rather than tabs
    # sticking out into the air.
    ch = st['collarHeight']
    cy = ln / 2.0 - ch / 2.0 - 8.0
    crig = P(mk.tube('TUB_collar', od + 9.0, 4.5, ch, M['galvSteel'], col, axis='y',
                     verts=44, rim_bevel=1.0), tr, (0, cy, 0))
    for i in range(st['collarEars']):
        sx = mirror_span(st['collarEars'], i)
        P(mk.box('TUB_ear_%d' % i, (26.0, ch - 4.0, 9.0), M['galvSteel'], col,
                 bevel=1.4), crig, (sx * (od / 2.0 + 7.0), 0, 0))
        P(mk.cyl('TUB_bolt_%d' % i, st['earBoltDia'], 16.0, M['steelDark'], col,
                 axis='z'), crig, (sx * (od / 2.0 + 5.5), 0, 3.0))
        P(mk.poly_prism('TUB_nut_%d' % i,
                        hex_across_flats(nut_across_flats(st['earBoltDia'])), 4.6,
                        M['steelDark'], col, axis='z'),
          crig, (sx * (od / 2.0 + 5.5), 0, 11.0))

    # ---- boom out over the water ------------------------------------------
    # LOAD PATH: a band clamp on the mast carries the boom, the boom lands on
    # the collar's ear, and a diagonal strut from a second clamp about 260 mm
    # below picks up the boom's mid-span. A metre of cantilever with a 660 mm
    # pipe (and the water in it) hanging on its end is not something one clamp
    # should take in bending, which is why the strut exists at all.
    #
    # The OLD bracket here was a dead end: it bolted to the clamp and reached
    # 30 mm BACKWARD, never touching the tube it was meant to carry. Nobody
    # noticed, because a detached bracket renders exactly like an attached one
    # until the contract's boom length changes -- which this pass does.
    #
    # The strut clamp's height is NOT clampY - 300: at -300 it landed at 277,
    # band spanning 264-290, which ran 9 mm into the soil sensor's own band
    # (247-273, clamp at 260). Two band clamps cannot occupy the same 9 mm of
    # pole. -262 clears it by 29 mm at the top of the soil band.
    m_clear, t_clear = m['od'] / 2.0, od / 2.0
    strut_y = st['clampY'] - 262.0
    clamp_rig = band_clamp(M, col, R, mast_rig, st['clampY'], 'TUB_clamp')
    strut_rig = band_clamp(M, col, R, mast_rig, strut_y, 'TUB_strut_clamp')
    boom_x0 = m_clear - 14.0                        # buried in the band's face
    boom_x1 = TUBE_POS[0] - (t_clear + 7.0) + 4.0   # lands on the collar's ear
    P(mk.box('TUB_boom', (boom_x1 - boom_x0, 26.0, 20.0), M['galvSteel'], col,
             bevel=1.6),
      clamp_rig, ((boom_x0 + boom_x1) / 2.0, 0.0, 0.0))
    # Strut: the angle is SOLVED from its two endpoints, not picked. It runs
    # from the lower band's face to the boom's underside at mid-span.
    sx0, sy0 = m_clear - 6.0, strut_y + 4.0
    sx1, sy1 = (boom_x0 + boom_x1) / 2.0, st['clampY'] - 15.0
    P(mk.box('TUB_strut', (hypot(sx1 - sx0, sy1 - sy0), 14.0, 12.0),
             M['galvSteel'], col, bevel=1.0),
      strut_rig, ((sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0 - strut_y, 0.0),
      (0.0, 0.0, degrees(atan2(sy1 - sy0, sx1 - sx0))))

    # ---- the transducer, hung inside -------------------------------------
    # The face hangs from the RIM, not from the water: rim minus headClearance
    # minus the head's own height. layout() now puts the rim at 600 and the face
    # at 524 -- 434 mm above the datum, inside the blanking constraint the
    # derived chain asserts. The rim itself sits 76 mm above the face, a 152 mm
    # round trip, deliberately INSIDE the ~210 mm dead zone so the shroud's own
    # echo cannot be resolved.
    hd, fd = j['headH'], j['headDia']
    hrig = P(mk.cyl('TUB_head', fd, hd, M['pvcWhite'], col, axis='y', verts=40,
                    bevel=2.0), tr, (0, ln / 2.0 - st['headClearance'] - hd / 2.0, 0))
    P(mk.cyl('TUB_face', fd - 5.0, 1.8, M['nickel'], col, axis='y'),
      hrig, (0, -hd / 2.0 + 0.9, 0))
    P(mk.cyl('TUB_shoulder', fd + 6.0, 10.0, M['absGreyDeep'], col, axis='y',
             bevel=1.0), hrig, (0, hd / 2.0 + 4.5, 0))
    P(mk.cyl('TUB_boot', 15.0, 28.0, M['rubberBlack'], col, axis='y', dia2=11.0),
      hrig, (0, hd / 2.0 + 23.0, 0))

    # ---- shroud cap at the rim --------------------------------------------
    # The head reads as MOUNTED IN A SHROUD rather than dropped down a hole
    # because the pipe's mouth is closed by an annular cap with a bore just
    # oversize for the boot. It seats on the cut rim, and its job is doubly
    # acoustic: it shields the transducer from off-axis clutter and it stops
    # the tube's own top edge from returning a short-range echo.
    P(mk.tube('TUB_shroud', od + 14.0,
              (od + 14.0 - (fd + 4.0)) / 2.0, 9.0, M['absGreyDeep'], col,
              axis='y', verts=44, rim_bevel=1.0),
      tr, (0, ln / 2.0 + 4.5, 0))

    # centring spider: three thin arms holding the head concentric in the pipe.
    # Solved from the BORE, not typed: the first version hung the arms as
    # CHORDS 43 mm long at (fd + 4) / 2 + half that radius, so their tips ended
    # 4 mm THROUGH the 2.6 mm wall and three stubs poked out of the pipe.
    arm_len = (od / 2.0 - wall) - fd / 2.0
    arm_r = fd / 2.0 + arm_len / 2.0
    for k in range(3):
        # The arm has to sit ON its own radius, so the offset rotates with the
        # arm: T(mid) then R(azimuth) then T(radius) then R(90 to lie radial),
        # which P() cannot express in one placement -- hence the matrix.
        ob = mk.box('TUB_spider_%d' % k, (arm_len, 3.0, 11.0),
                    M['absGreyDeep'], col)
        ob.matrix_world = (hrig
                           @ Matrix.Translation((0, hd / 2.0 + 7.0, 0))
                           @ Matrix.Rotation(radians(120.0 * k), 4, 'Y')
                           @ Matrix.Translation((0, 0, arm_r))
                           @ Matrix.Rotation(radians(90.0), 4, 'Y'))
    return t, tr


def build_cables(M, col, R):
    """Cable looms as swept curves, not straight rods.

    A cable is never straight and never a constant section. These use a
    bevel-depth curve so the bundle has a body, and every one sags. A node with
    no visible loom is the fastest way to look like a CAD exercise rather than
    an installation.

    ROUTING RULE. Every waypoint is either on the gland circle, on the pole's
    surface at r = 28, on a sensor's own gland, or on the panel's back -- never a
    hand-placed world coordinate. The first version was five lists of absolute
    numbers written by eye: the loom flew through empty air beside the mast,
    crossed the front of the stilling tube, and one run ended 40 mm inside the
    pole. Here the pole surface is computed from the mast's own OD, so the runs
    stay on it when the mast changes.
    """
    e = R['enclosure']
    m = R['mast']
    s = R['topology']['soilSensor']
    curve = bpy.data.curves.new('LOOM_curve', 'CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = 2.3
    curve.bevel_resolution = 4
    curve.resolution_u = 12

    ez = ENC_POS[2]
    gy = ENC_POS[1] - e['h'] / 2.0 - 44.0          # gland outlet, under the box
    r = m['od'] / 2.0 + 4.0                        # loom stands off the mast
    soil_x = -(s['bracketArm'] + s['bodyW'] / 2.0 + 13.0)
    soil_z = m['od'] / 2.0 * 1.4 + 10.0
    soil_y = s['bodyY'] + s['bodyH'] / 2.0 + 3.0   # its own cable gland
    tx, ty, tz = TUBE_POS
    panel_y = m['length'] - 56.0

    # three down-runs on the mast's surface at r, one per gland
    a = (-r * 0.97, 0.0)
    b = (r * 0.56, r * 0.83)
    c = (r * 0.90, -r * 0.44)
    paths = [
        # left gland -> down the mast -> out along the bracket to the soil probe
        [(-42.0, gy, ez - 2.0), (-40.0, gy - 20.0, ez - 30.0),
         (-34.0, gy - 56.0, 22.0), (a[0], 336.0, a[1]), (a[0], 300.0, a[1]),
         (-42.0, 268.0, 8.0), (-78.0, 238.0, 18.0),
         (soil_x + 22.0, soil_y + 46.0, soil_z + 6.0),
         (soil_x + 2.0, soil_y, soil_z)],
        # centre gland -> drip loop under the box -> up the mast's +x face ->
        # along the boom top -> SERVICE LOOP sagging under the boom -> up over
        # the shroud onto the head's boot. The service loop is the point: the
        # head rides a metre of cantilever now, so its cable needs a take-up
        # that a rigid run cannot give it, and the sag is what the eye reads.
        [(0.0, gy, ez - 2.0), (6.0, gy - 16.0, ez - 24.0),
         (11.0, gy - 34.0, 20.0), (16.0, gy + 30.0, 26.0),
         (24.0, gy + 112.0, 12.0), (34.0, 560.0, 7.0),
         (70.0, ty + 322.0, tz + 1.0), (140.0, ty + 322.0, tz),
         (380.0, ty + 320.0, tz), (640.0, ty + 304.0, tz),
         (700.0, ty + 212.0, tz), (830.0, ty + 198.0, tz),
         (960.0, ty + 272.0, tz), (1012.0, ty + 350.0, tz),
         (tx, ty + 334.0, tz)],
        # right gland -> up the back of the mast -> the junction on the panel
        [(42.0, gy, ez - 2.0), (44.0, gy - 22.0, ez - 26.0),
         (34.0, gy - 62.0, -14.0), (c[0], 420.0, c[1]), (c[0], 496.0, c[1]),
         (r * 0.3, 552.0, -r * 0.95), (2.0, panel_y - 10.0, -r - 12.0)],
    ]
    for pts in paths:
        sp = curve.splines.new('BEZIER')
        sp.bezier_points.add(len(pts) - 1)
        for bp, p in zip(sp.bezier_points, pts):
            bp.co = Vector(p)
            bp.handle_left_type = bp.handle_right_type = 'AUTO'
    obj = bpy.data.objects.new('LOOM', curve)
    col.objects.link(obj)
    obj.data.materials.append(M['rubberBlack'])
    obj.matrix_world = mk.ROOT_M
    return obj


# ---------------------------------------------------------------------------
# MARKINGS. Legends are geometry with a colour: a moulded-in etch is a shadowed
# recess with its own albedo, a pad print is white ink, a silkscreen is ink on
# laminate. They are placed LAST, against surfaces that already exist, and
# parented to the object they are drawn on -- so the exploded view carries a
# legend away with its own panel instead of leaving it in mid-air.
# ---------------------------------------------------------------------------
def marking_anchor(name, item, p):
    """Where a legend sits, in the LOCAL frame of the object it is drawn on.

    Named, rather than typed into the contract as coordinates, because every one
    of these is a position RELATIVE to real geometry -- the window bezel, the
    rating pad, the board's two free pockets -- and a literal coordinate would
    survive the window being resized by silently floating in the wrong place.
    """
    if name == 'lid_below_window':
        wx, wy, _bw, bh2 = MARK_ANCHORS['lid_window']
        return (wx, wy - bh2 / 2.0 - item['sizeMm'] * 0.62,
                MARK_ANCHORS['lid_face_z']), (0, 0, 0)
    if name == 'lid_above_window':
        wx, wy, _bw, bh2 = MARK_ANCHORS['lid_window']
        return (wx, wy + bh2 / 2.0 + item['sizeMm'] * 1.15,
                MARK_ANCHORS['lid_face_z']), (0, 0, 0)
    if name == 'lid_rating_pad':
        px, py, pz = MARK_ANCHORS['lid_pad']
        return (px, py, pz), (0, 0, 0)
    if name == 'plate_outer_face':
        return (0.0, 0.0, MARK_ANCHORS['plate_face_z']), (0, 180, 0)
    if name == 'pcb_top_band':
        return (0.0, p['h'] / 2.0 - 2.0, p['t'] / 2.0), (0, 0, 0)
    if name.startswith('pcb_'):
        sx = -1.0 if name.startswith('pcb_left') else 1.0
        row = 1 if name.endswith('_1') else 2
        return ((p['w'] / 2.0 - 21.0) * sx,
                -(p['h'] / 2.0 - 16.5 - (row - 1) * 4.5),
                p['t'] / 2.0), (0, 0, 0)
    raise SystemExit('ABORT: markings anchor %r is not one this build resolves'
                     % name)


def build_markings(M, col, R):
    p = R['topology']['pcb']
    objs = {o.name: o for o in col.objects}
    for item in CONTRACT['markings']['items']:
        label = item['label']
        target = objs.get(item['target'])
        if target is None:
            raise SystemExit('ABORT: markings.%s targets %r, which the build did '
                             'not create' % (label, item['target']))
        if item['mat'] not in M:
            raise SystemExit('ABORT: markings.%s uses material %r, which is not '
                             'in the PALETTE' % (label, item['mat']))
        pos, rot = marking_anchor(item['anchor'], item, p)
        # ETCH sinks into its surface, PRINT stands on it. The anchor names the
        # SURFACE exactly and the legend's own thickness decides which side of it
        # the ink goes: an etch is held entirely below the surface it is cut into
        # (a moulded-in mark has no proud edge), a print entirely above it. The
        # 0.02 is the separation, not a fudge -- two coplanar faces are one
        # z-fighting artefact, not a legend.
        relief = item['reliefMm']
        if item['kind'] == 'etch':
            lift = -relief / 2.0 - 0.02
        elif item['kind'] == 'print':
            lift = relief / 2.0 + 0.02
        else:
            raise SystemExit('ABORT: markings.%s kind %r is neither etch nor '
                             'print' % (label, item['kind']))
        txt = mk.text('%s_mark_%s' % (target.name.split('_')[0], label),
                      item['text'], item['sizeMm'], M[item['mat']], col,
                      relief=relief, tracking=item['tracking'], align=item['align'])
        mk.place(txt, pos, rot, parent=mk.rigid_of(target.matrix_world),
                 extra=Matrix.Translation((0.0, 0.0, lift)))
    return True


def build_cyc(M, col, R):
    """A circular cyclorama. Replaces the flat studio floor.

    A flat floor disc cannot be made to work by scaling it up. A point-above-a-
    plane camera always sees that plane's horizon, and at a 7.4 degree downward
    optical axis the horizon sits 7.3 degrees ABOVE frame centre no matter how
    far away the disc's edge is -- so the front view came back with a hard seam
    across the product at 22 % down the frame, which is exactly as bad as it
    sounds. A cyclorama removes the horizon instead of moving it: the floor
    sweeps up into a wall through a radius, and because it is then ONE continuous
    surface there is no edge, no seam, and no horizon at any camera angle.

    Built as a surface of revolution from a profile of (radius, height) pairs,
    because the sweep is a curve and a lathe is how you make a curve of
    revolution. 72 segments so the silhouette is smooth at render scale.
    """
    back = M['backdrop']
    # Profile from the contract, so the backdrop is a render parameter rather
    # than a magic number buried in the geometry builder.
    r_flat, r_wall, h_wall, h_top = R['siteContext']['cycProfileMm']
    prof = [(0.0, -40.0), (r_flat, -40.0)]
    n = 14
    for i in range(1, n + 1):
        t = i / float(n)
        prof.append((r_flat + (r_wall - r_flat) * sin(t * pi / 2.0),
                     -40.0 + (h_wall + 40.0) * (1.0 - cos(t * pi / 2.0))))
    prof.append((r_wall, h_top))

    seg = 72
    bm = bmesh.new()
    # centre as a SINGLE vertex, not a zero-radius ring: a 72-vertex n-gon with
    # all its points coincident is a degenerate face, and the sweep below would
    # then build a ring of zero-width quads against it.
    hub = bm.verts.new((0.0, 0.0, prof[0][1]))
    rings = []
    for (rr, zz) in prof[1:]:
        ring = []
        for k in range(seg):
            a = 2.0 * pi * k / seg
            ring.append(bm.verts.new((rr * cos(a), rr * sin(a), zz)))
        rings.append(ring)
    for k in range(seg):
        bm.faces.new((hub, rings[0][k], rings[0][(k + 1) % seg]))
    for i in range(len(rings) - 1):
        lo, hi = rings[i], rings[i + 1]
        for k in range(seg):
            k2 = (k + 1) % seg
            bm.faces.new((lo[k], lo[k2], hi[k2], hi[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('ctx_cyc')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(back)
    obj = bpy.data.objects.new('ctx_cyc', me)
    col.objects.link(obj)
    for p in me.polygons:
        p.use_smooth = True
    # THE SWEEP IS CAMERA-ONLY, and this is the line that makes the rig legible
    # instead of a four-way balance between a backdrop, a world and four lamps.
    #
    # A cyclorama that participates in light transport is an integrating sphere:
    # it wraps the subject, it is the largest surface in the scene, and every
    # bounce off it returns off the subject and comes back. Three attempts at
    # tuning it as a reflector converged on the same failure from three
    # directions -- the box's lid came back at 1.02, then 0.94, then 0.91 of the
    # background -- because once the bowl lights the room, the subject's value is
    # set by the bowl and no key setting moves it anywhere. Turning off the cyc's
    # diffuse and glossy visibility keeps everything a sweep is FOR -- it is still
    # a seamless wall, it still receives light, it still takes the contact shadow
    # -- and removes the one thing it was never meant to be, which is the light
    # source. The room is then lit by the world and the four lamps, so those
    # numbers mean what light rig numbers normally mean.
    obj.visible_diffuse = False
    obj.visible_glossy = False
    return obj


def add_ripples(mat, scale, strength, distance):
    """A second, coarser bump stage on top of a material's own noise.

    The water disc already carries 2 mm noise at 0.10: the texture of water, not
    its SHAPE. A paddy at rest still has wind chop across hundreds of
    millimetres, and without it the pond renders as a mirror plane -- the node's
    reflection lands in it with nothing to bend, and the field shot reads as a
    render rather than as a place.

    Two NOISE octaves, not a wave. The first attempt used a distorted wave and
    the field shot came back with graph paper on the pond: a wave texture is
    periodic by construction, so at any scale where it is strong enough to see it
    is also regular enough to read as a manufactured surface. Noise at two
    scales gives swell plus chop and has no period to give it away.
    """
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    coord = nt.nodes.new('ShaderNodeTexCoord')
    big = nt.nodes.new('ShaderNodeTexNoise')             # the swell
    big.inputs['Scale'].default_value = scale
    big.inputs['Detail'].default_value = 3.0
    small = nt.nodes.new('ShaderNodeTexNoise')           # the chop
    small.inputs['Scale'].default_value = scale * 3.4
    small.inputs['Detail'].default_value = 4.0
    small.inputs['Roughness'].default_value = 0.6
    add = nt.nodes.new('ShaderNodeMath')
    add.operation = 'ADD'
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = strength
    bump.inputs['Distance'].default_value = distance
    nt.links.new(coord.outputs['Object'], big.inputs['Vector'])
    nt.links.new(coord.outputs['Object'], small.inputs['Vector'])
    nt.links.new(big.outputs['Fac'], add.inputs[0])
    nt.links.new(small.outputs['Fac'], add.inputs[1])
    nt.links.new(add.outputs['Value'], bump.inputs['Height'])
    # Chain AFTER whatever already drives the normal, so the material keeps its
    # own micro-texture and the chop rides on top of it.
    existing = bsdf.inputs['Normal'].links
    if existing:
        nt.links.new(existing[0].from_socket, bump.inputs['Normal'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def scatter_linked(col, proto, name, count, place_fn):
    """`count` linked instances of one prototype mesh.

    Linked, not copied: a paddy is 400 blades of the same two shapes, and 400
    unique meshes is 400 meshes to build, to trip the exporter and to hold in
    memory for no visible gain. The prototype itself is removed, so only the
    instances are in the scene.
    """
    out = []
    me = proto.data
    for i in range(count):
        ob = bpy.data.objects.new('%s_%d' % (name, i), me)
        col.objects.link(ob)
        ob.matrix_world = place_fn(i)
        out.append(ob)
    bpy.data.objects.remove(proto, do_unlink=True)
    return out


def build_context(M, col, R):
    """Scene furniture: a studio cyclorama, and the paddy the field shot stands in.

    Both are built once and then swapped per view by set_context_mode, because
    the sheet asks for two different backgrounds: a clean product shot and a
    realistic one standing in a rice field. Building them separately would mean
    building the node twice.

    None of this is product geometry and none of it is exported.
    """
    ctx = R['siteContext']
    build_cyc(M, col, R)

    # ---- AGRI-GRID farm (the environment, not a demo paddy) ----------------
    # The inline demo environment that used to be built here (soil disc, water
    # disc, 420 blades, panicles, far bank) is GATED OFF below: farm_world owns
    # terrain, plots, bunds, channel, path, crop, weeds, the AWD tube and the
    # far vegetation belts now, and it is the same module the farm previews
    # render from, so the production field shot and the previews cannot drift
    # apart. One farm root ('ctx_farm'), because set_context_mode swaps the
    # whole environment between the studio family and the field shots exactly
    # like ctx_cyc does. CONTRACT (not R) is passed whole: the farm builds the
    # ripple spots from every revision's mast and tube.
    farm_root = bpy.data.objects.new('ctx_farm', None)
    col.objects.link(farm_root)
    farm_stats = farm_world.build_environment(farm_root, mk, M, CONTRACT)
    print('FARM-STATS %s' % farm_stats)
    return

    # ---- gated-off demo environment (never runs; kept as the record) -------
    # The water disc has to run past the CYCLORAMA's wall, or its far edge draws
    # the same horizon seam the flat floor did -- the field shot came back with a
    # line across the paddy at exactly the water plane's radius.
    water_r = 5200.0
    soil = mk.cyl('ctx_soil', water_r * 2.0, ctx['soilDepth'], M['mud'], col,
                  axis='y', verts=72)
    mk.place(soil, (0, -ctx['soilDepth'] / 2.0, 0))
    water = mk.cyl('ctx_water', water_r * 2.0, 3.0, M['water'], col, axis='y',
                   verts=72)
    mk.place(water, (0, ctx['waterLevel'], 0))

    # Rice. Three things had to change from the first scatter. The blades were
    # 9 mm square columns, which at a 620 mm model scale read as fence posts; they
    # are now 5 mm and tapered. They were placed over the node itself, so leaves
    # grew out of the enclosure; they now start clear of a keep-out radius. And
    # they were vertical, where a rice leaf at tillering arcs over under its own
    # weight -- two segments of a wedge, not a bar.
    keep_out = 430.0
    # Blades out to siteContext.paddyRadius, not to the water disc's own radius.
    # The two were the same number by accident before; the paddy is a patch of
    # crop standing in water, and its extent is a scene parameter in its own right.
    outer = R['siteContext']['paddyRadius']
    for i in range(420):
        a = 2 * pi * ((i * 0.6180339887) % 1.0)          # golden-angle scatter
        u = ((i * 37) % 13) / 13.0
        rr = keep_out + (outer - keep_out) * (0.06 + 0.94 * u ** 1.6)
        hgt = 320.0 + ((i * 53) % 11) * 34.0
        lean = radians(6.0 + ((i * 29) % 9) * 2.2)
        ob = mk.cyl('ctx_paddy_%d' % i, 7.0, hgt, M['paddy'], col, axis='y',
                    verts=10, dia2=1.8, bevel=0.6)
        # The blade's basis is composed explicitly, because assigning
        # rotation_euler to an object whose pose came from mk.place REPLACES the
        # ROOT_M basis rather than adding to it -- the first attempt at a leaning
        # blade therefore laid every stalk flat on the water, which is a paddock
        # after a storm rather than a paddy at tillering.
        #
        # A RICE LEAF IS A STRIP, NOT A ROD. A round section 7 mm across and
        # 600 mm tall is a needle, and a field of needles is a rush bed -- the
        # first full-resolution field shot read exactly that way. Squashing the
        # section to 1.9:0.55 makes it a 13 x 4 mm blade, and turning each blade
        # to its own heading (the golden angle's own storm of angles) is what
        # makes strips at different lights read as a crop. The strip is scaled,
        # not modelled, so it is the same 20 polygons per blade as before.
        loc = Vector((rr * cos(a), -rr * sin(a),
                      ctx['waterLevel'] + hgt / 2.0 - 40.0))
        ob.matrix_world = (Matrix.Translation(loc)
                           @ Euler((lean * sin(a), 0.0, lean * cos(a)),
                                   'XYZ').to_matrix().to_4x4()
                           @ Matrix.Rotation(a + ((i * 71) % 180) * pi / 180.0,
                                             4, 'Z')
                           @ Matrix.Diagonal((1.9, 0.55, 1.0, 1.0))
                           @ mk.ROOT_M)
        # Half the blades are the second green: two greens at one roughness read
        # as a crop, one green reads as a carpet, and the difference costs a
        # material assignment.
        ob.data.materials.clear()
        ob.data.materials.append(M['paddy'] if i % 3 else M['paddyLeaf'])

    # ---- panicles ---------------------------------------------------------
    # A paddy is not one height of leaf. By the time this node is standing in
    # the water the crop has headed, and the heads are a different colour and a
    # different shape from the leaves -- which is also how a photograph of a
    # paddy is told from a photograph of a lawn. Stalk and head are two linked
    # prototypes scattered on the same golden angle as the blades, and the head
    # rides at the top of its own stalk by being offset along the stalk's own
    # axis, so the pair leans together.
    def _plant_matrix(i, r_in, base_h):
        a = 2 * pi * ((i * 0.6180339887 + 0.37) % 1.0)
        u = ((i * 41) % 17) / 17.0
        rr = r_in + (outer - r_in) * (0.05 + 0.95 * u ** 1.4)
        lean = radians(10.0 + ((i * 23) % 8) * 2.6)
        loc = Vector((rr * cos(a), -rr * sin(a),
                      ctx['waterLevel'] + base_h + ((i * 31) % 9) * 20.0 - 40.0))
        return (Matrix.Translation(loc)
                @ Euler((lean * sin(a), 0.0, lean * cos(a)),
                        'XYZ').to_matrix().to_4x4()
                @ mk.ROOT_M)

    stalk = mk.cyl('ctx_panicle_stalk_proto', 2.6, 250.0, M['paddyLeaf'], col,
                   axis='y', verts=6, dia2=1.4)
    scatter_linked(col, stalk, 'ctx_panicle_stalk', 90,
                   lambda i: _plant_matrix(i, keep_out * 0.5, 640.0))
    head = mk.cyl('ctx_panicle_head_proto', 7.5, 64.0, M['riceGrain'], col,
                  axis='y', verts=8, dia2=2.6, bevel=0.8)
    scatter_linked(col, head, 'ctx_panicle_head', 90,
                   lambda i: _plant_matrix(i, keep_out * 0.5, 640.0)
                   @ Matrix.Translation((0.0, 108.0, 0.0)))

    # wind chop on the water: a material property, not more geometry
    add_ripples(M['water'], 0.0032, 0.30, 24.0)

    # ---- the far bank -----------------------------------------------------
    # The horizon used to be the water disc's own edge. Two passes at a TREE
    # line failed the same way: a cone at 3 to 5 m is a witch hat, because the
    # only thing that makes a distant tree read as one is the detail a real
    # camera loses first. So the far side is a low bank instead -- squashed wide
    # blobs, tops under half a metre, in the hazier green above. It reads as the
    # far end of the paddy with scrub on the bund, which is what is actually
    # there, and it gives the water an edge without inventing a silhouette.
    #
    # IT ALSO AVOIDS THE CAMERA'S OWN BEARING. The field camera stands about 3 m
    # out at an azimuth of roughly 29 deg here, so the band runs 100 to 320 deg
    # and the near quarter of the horizon stays open.
    bank = mk.cyl('ctx_bank_proto', 700.0, 900.0, M['farGreen'], col,
                  axis='y', verts=9, dia2=200.0, bevel=60.0)
    for i in range(64):
        u = ((i * 19) % 23) / 23.0
        v = ((i * 13) % 17) / 17.0
        a = radians(100.0 + 220.0 * v)
        # The band is WIDE and OVERLAPPING, and it stands ON the water disc's
        # own edge: the first pass left gaps, and through them the disc's rim --
        # a 3 mm lip 5 m away -- drew a dark line across the horizon like a
        # scratch on the negative. A bank with no gaps is also the truthful
        # thing: the far end of a paddy is continuous bund and scrub.
        rr = 4500.0 + 650.0 * u
        s = 2.0 + 1.2 * u
        sz = 0.22 + 0.22 * v
        base_z = ctx['waterLevel'] + 20.0 * v
        ob = bpy.data.objects.new('ctx_bank_%d' % i, bank.data)
        col.objects.link(ob)
        ob.matrix_world = (Matrix.Translation(Vector((rr * cos(a), -rr * sin(a), 0.0)))
                           @ Matrix.Translation((0.0, 0.0, base_z + 450.0 * sz))
                           @ Matrix.Diagonal((s, s, sz, 1.0))
                           @ mk.ROOT_M)
    bpy.data.objects.remove(bank, do_unlink=True)


def set_context_mode(col, mode):
    """Swap the backdrop between the studio cyclorama and the paddy.

    Also swaps the WORLD, not just the geometry. A studio environment over a
    green paddy is the one combination that looks wrong from any angle: the field
    shot came back with rice standing in a void with a studio's lighting on it.
    The world colour is part of the backdrop, so it moves with it.

    Every `ctx_` object belongs to exactly one of the two backdrops, and the rule
    is written as a prefix test rather than as a list of names so that adding a
    tree line cannot leave a tree standing in the studio shot.
    """
    for o in col.objects:
        # Children of a ctx_ root belong to that backdrop too: the farm is one
        # root object with thousands of children and hide_render does not
        # inherit, so the prefix test has to see through the parent.
        if o.name.startswith('ctx_') or (o.parent is not None
                                         and o.parent.name.startswith('ctx_')):
            o.hide_render = (o.name != 'ctx_cyc') if mode == 'studio' \
                else (o.name == 'ctx_cyc')
    if mode == 'studio':
        setup_world('#9AA1A8', 0.28, mode='studio')
    else:
        setup_world('#A8C4DC', float(os.environ.get('AGRI_SKY', '0.26')),
                    mode='field')


# ---------------------------------------------------------------------------
# LAYOUT
# ---------------------------------------------------------------------------

ENC_POS = [0.0, 0.0, 0.0]
PCBSTACK_X = 0.0
BATT_X = 0.0
PCB_Z = 0.0
TUBE_POS = [0.0, 0.0, 0.0]


def layout(R):
    """Resolve every position FROM the contract.

    The box is placed so its back ribs land on the pole; the stilling tube so
    its rim clears the transducer's blanking distance above the water; the soil
    sensor so its tine tips reach the soil. Change a dimension in the contract
    and the layout follows -- which is the whole point of having a contract.
    """
    e, m, st = R['enclosure'], R['mast'], R['stillingTube']
    ctx, top = R['siteContext'], R['topology']
    j = top['jsn']
    g = {}

    g['enc_z'] = m['od'] / 2.0 + e['d'] / 2.0 + 6.0
    g['enc_y'] = m['length'] - 58.0 - e['h'] / 2.0 - e['lidHeight'] * 0.4 - 30.0

    # THE TUBE NOW HANGS FROM THE END OF A BOOM, OVER THE WATER.
    #
    # It used to stand beside the mast, on the bund. That is where a stilling
    # tube cannot work: the slotted bottom has to sit in open water to be one
    # at all, and on the crest it was rooted in the bund's own crack network.
    # The chain is now bottom -> rim -> face:
    #
    #   bottom = datum - submergeMm   (bottom slots stay wet across the range)
    #   rim    = bottom + length      (the CUT LENGTH stays authoritative; an
    #                                  earlier build computed its own length and
    #                                  WROTE IT BACK over the contract, so the
    #                                  contract said 430 while the model was 456)
    #   face   = rim - headClearance - headH
    #
    # and the blanking check below proves the derived face still clears the
    # datasheet's minimum range above the datum.
    g['tube_bottom_y'] = ctx['waterLevel'] - st['submergeMm']
    g['tube_rim_y'] = g['tube_bottom_y'] + st['length']
    g['head_face_y'] = g['tube_rim_y'] - st['headClearance'] - j['headH']
    g['tube_len'] = st['length']

    # Interior x budget. The cavity's clear width has to carry the battery frame,
    # a service gap, and the board, and the three of them very nearly fill it, so
    # both x positions are CENTRED on the leftover width rather than picked. An
    # earlier pair was picked: it put the board's outer edge 2 mm inside the
    # moulding and its inner edge overlapping the battery.
    cell = top['cell18650']
    frame_w = 2 * cell['d'] + cell['gap'] + 2 * cell['holderWall']
    clear_w = e['w'] - 2 * e['wall']
    free = clear_w - (top['pcb']['w'] + 4.0 + frame_w)
    left = -clear_w / 2.0
    g['batt_x'] = left + free / 2.0 + frame_w / 2.0
    g['pcbstack_x'] = clear_w / 2.0 - free / 2.0 - top['pcb']['w'] / 2.0
    # The single z the board's PLANE lives on. Both the stack and the moulded
    # rails in the enclosure read it, so the board cannot end up resting beside
    # its own slot when a dimension in the contract moves.
    g['pcb_z'] = (-e['d'] / 2.0 + e['wall'] + 6.0
                  + top['pcb']['railSlotT'] / 2.0 + 3.0)

    # The boom rule: mast surface + clear span + tube surface. Read from
    # stillingTube.boomMm rather than typed, and farm_world's ripple patch
    # mirrors the same arithmetic from the same contract.
    g['tube_x'] = m['od'] / 2.0 + st['boomMm'] + st['od'] / 2.0
    g['tube_z'] = 4.0
    g['tube_clamp_y'] = g['tube_rim_y'] - st['collarHeight'] / 2.0 - 8.0

    # Soil sensor: derived BACKWARD from where the tine tips have to land, so the
    # "Tines at correct depth" fix is a consequence of the arithmetic rather than
    # a number someone eyeballed. tip_y = bodyY - bodyH/2 + 5 - tineL.
    s = top['soilSensor']
    g['soil_tip_y'] = -s['tineDepth']
    g['soil_body_y'] = (g['soil_tip_y'] + s['tineL'] + s['bodyH'] / 2.0 - 5.0)
    g['soil_clamp_y'] = g['soil_body_y'] + s['bodyH'] / 2.0 + 78.0

    # The old first test was a vertical proxy for a plan collision between the
    # box and a tube standing beside the mast. The tube left the mast for the
    # end of a 1000 mm boom, so the collision to test is now the plan itself:
    # the boom's run (+x) has to clear the box's corner, the head face has to
    # clear the datasheet's blanking distance above the datum, and the bottom
    # has to reach the bottom slots under it.
    assert g['tube_x'] - st['od'] / 2.0 > e['w'] / 2.0 + 150.0, \
        'stilling tube boom would foul the enclosure'
    assert g['head_face_y'] - ctx['waterLevel'] >= j['rangeCm'][0] * 10.0, \
        'ultrasonic head face is inside the blanking distance'
    assert g['tube_bottom_y'] < ctx['waterLevel'] - 80.0, \
        'stilling tube bottom would float above the mud'
    assert g['soil_tip_y'] < 0.0, 'soil tine tips would float above the soil'
    assert g['soil_body_y'] - s['bodyH'] / 2.0 > ctx['waterLevel'] + 20.0, \
        'soil sensor body would sit in the water'
    return g


def build(rev):
    global ENC_POS, PCBSTACK_X, BATT_X, TUBE_POS, PCB_Z
    R = dict(CONTRACT['revisions'][rev])
    R['topology'] = json.loads(json.dumps(CONTRACT['topology']))
    R['siteContext'] = CONTRACT['siteContext']
    R['render'] = CONTRACT['render']

    clean_scene()
    col = bpy.context.scene.collection
    M = build_materials()
    g = layout(R)

    ENC_POS = [0.0, g['enc_y'], g['enc_z']]
    PCBSTACK_X, BATT_X, PCB_Z = g['pcbstack_x'], g['batt_x'], g['pcb_z']
    TUBE_POS = [g['tube_x'], (g['tube_bottom_y'] + g['tube_rim_y']) / 2.0, g['tube_z']]
    # (There was a write-back here: the build used to stamp its derived length
    # over the contract's. Removed deliberately -- a build that edits its own
    # source of truth turns every later reader's number into a guess, and it hid
    # this mismatch instead of failing on it.
    R['stillingTube']['clampY'] = g['tube_clamp_y']
    R['topology']['soilSensor']['clampY'] = g['soil_clamp_y']
    R['topology']['soilSensor']['bodyY'] = g['soil_body_y']

    mast_rig = build_mast(M, col, R)
    band_clamp(M, col, R, mast_rig, g['enc_y'] + 36.0, 'ENC_clamp_a')
    band_clamp(M, col, R, mast_rig, g['enc_y'] - 36.0, 'ENC_clamp_b')

    enc, enc_rig = build_enclosure(M, col, R)
    build_lid(M, col, R, enc_rig)
    build_pcb_stack(M, col, R, enc_rig)
    build_battery(M, col, R, enc_rig)
    build_wiring(M, col, R, enc_rig)
    build_solar(M, col, R, mast_rig)
    build_soil_sensor(M, col, R, mast_rig)
    build_stilling_tube(M, col, R, mast_rig)
    build_cables(M, col, R)
    build_markings(M, col, R)
    build_context(M, col, R)

    return col, g


# ---------------------------------------------------------------------------
# EXPLODE
# ---------------------------------------------------------------------------

# group prefix -> displacement in mm. Applied by adding to each member's world
# translation, which works because nothing is parented: every object carries an
# absolute matrix, so there is no double transform.
# Exploded-view separation, in MULTIPLES OF render.explodeStepMm.
#
# Written as multiples rather than as absolute millimetres so that the step is a
# single number in the contract that both this build and the web viewer's
# exploded view read; with the offsets baked in here, `explodeStepMm` was a key
# with no consumer and the two exploded views were free to separate by different
# amounts. The products are the geometry the exploded view was tuned at, so
# changing the units changed nothing on screen.
EXPLODE = {
    'SOL_': (0.0, 7.5, 0.0),
    'PCB_': (0.0, 0.0, 13.0),
    'WIR_': (0.0, 0.0, 15.0),
    'BAT_': (-7.5, 0.0, 10.5),
    'LID_': (0.0, 0.0, 8.25),
    'ENC_': (-3.5, -1.5, 0.0),
    'TUB_': (6.75, 0.0, 0.0),
    'SOIL_': (-6.75, -1.0, 0.0),
    'MAST_': (1.7, -2.0, 0.0),
    'LOOM': (0.0, 0.0, 15.0),
}


def apply_explode(col, step_mm):
    """Separate the sub-assemblies by `step_mm` times each part's own direction."""
    if step_mm <= 0.0:
        return
    for o in col.objects:
        if o.type != 'MESH' or o.name.startswith('ctx_'):
            continue
        for pre, d in EXPLODE.items():
            if o.name.startswith(pre):
                o.matrix_world = (Matrix.Translation(Vector(d) * step_mm)
                                  @ o.matrix_world)
                break


def build_grouped(rev, step_mm):
    """Build a revision, optionally separated into its exploded view.

    `step_mm` is read from render.explodeStepMm by main(), which is the point:
    the exploded view is not a separate model, it is this model with its
    assemblies translated, so a dimension change cannot leave a stale explosion
    behind.
    """
    col, g = build(rev)
    apply_explode(col, step_mm)
    return col, g


# ---------------------------------------------------------------------------
# SCENE, LIGHTING, CAMERAS
# ---------------------------------------------------------------------------


def setup_world(bg_hex='#9AA1A8', strength=0.28, mode='studio'):
    """The environment: a light studio gradient, or a physical sky.

    STUDIO. A smooth light gradient, NOT a flat white. A Cycles Background node
    is EMISSIVE: at strength 1.0 with a near-white colour it is not a backdrop,
    it is a giant softbox that floods from every direction, blows every surface
    to near-white and destroys the form. The earlier build ran 0.28 against a
    near-white colour, which is the opposite failure -- almost all the
    illumination came from the four area lights, so the shadow side carried no
    information and everything read as flat grey plastic.

    A light world is a real softbox and that is now the POINT -- the sheet's
    panels are shot in a bright room -- but it is a softbox at 0.34, not at 1.0,
    so the key still has something to be the key against. The gradient runs
    lighter at the bottom and a step darker at the top, which is how a real
    sweep falls off away from the subject.

    FIELD. A Nishita sky: Rayleigh and Mie scattering solved for a real
    atmosphere, so there is a blue dome, a warm horizon band and a sun whose
    position is SHARED with the sun lamp (FIELD_SUN_*), which is what stops the
    sky's bright quarter and the shadows on the water from disagreeing. The flat
    blue this replaces was a colour, not an environment: it lit the pond
    identically from every direction, so the water had no horizon glow and the
    rice had no sunward side. `sun_disc` is OFF and the separate sun lamp casts,
    because a disc inside the environment light would double the sun.
    """
    w = bpy.data.worlds.new('AGRI_world')
    w.use_nodes = True
    nodes = w.node_tree
    for n in list(nodes.nodes):
        nodes.nodes.remove(n)
    out = nodes.nodes.new('ShaderNodeOutputWorld')
    bg = nodes.nodes.new('ShaderNodeBackground')
    if mode == 'field':
        sky = nodes.nodes.new('ShaderNodeTexSky')
        sky.sky_type = 'NISHITA'
        sky.sun_elevation = radians(FIELD_SUN_ELEV_DEG)
        sky.sun_rotation = radians(FIELD_SUN_ROT_DEG)
        sky.sun_disc = False
        sky.altitude = 180.0
        # Air and dust back UP. Thinning both for the preview after the sun was
        # lowered bought a bluer sky and paid for it with the whole field: with
        # less scattering in the model the sky dome is BRIGHTER, so the water
        # turned to pale celadon and every green went mint. A humid paddy at
        # midday is a hazy scene; the haze is what keeps the water dark.
        sky.air_density = 1.0
        sky.dust_density = 0.28
        nodes.links.new(sky.outputs['Color'], bg.inputs['Color'])
    else:
        grad = nodes.nodes.new('ShaderNodeTexGradient')
        ramp = nodes.nodes.new('ShaderNodeValToRGB')
        tc = nodes.nodes.new('ShaderNodeTexCoord')
        grad.gradient_type = 'LINEAR'
        ramp.color_ramp.interpolation = 'EASE'
        ramp.color_ramp.elements[0].position = 0.02
        ramp.color_ramp.elements[0].color = mk.hex_rgba('#C4C9CD')
        ramp.color_ramp.elements[1].position = 0.88
        ramp.color_ramp.elements[1].color = mk.hex_rgba(bg_hex)
        nodes.links.new(tc.outputs['Window'], grad.inputs['Vector'])
        nodes.links.new(grad.outputs['Fac'], ramp.inputs['Fac'])
        nodes.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs[1].default_value = strength
    nodes.links.new(bg.outputs['Background'], out.inputs['Surface'])
    bpy.context.scene.world = w
    return w


def setup_render(preview):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = 24 if preview else 160
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 8
    s.cycles.transmission_bounces = 4
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    s.render.resolution_x = 900 if preview else 1600
    s.render.resolution_y = 620 if preview else 1100
    s.render.film_transparent = False
    # Film exposure, in EV. Exposed as an env var because the studio rig has to
    # be balanced against a scene authored in millimetres, and finding that
    # balance one full build at a time is far slower than sweeping it.
    #
    # The base is 0 EV and the rig is set to land the materials where the sheet
    # has them, rather than the rig being set somewhere arbitrary and the
    # exposure pulled down to rescue it. The previous pair was a 2.3 W/m2 key
    # against a -0.85 EV film: the two cancelled and the arrangement was
    # unreadable in a way that made every later tweak a guess about which of the
    # two numbers was wrong. absGrey is #B0B4B7, and a #B0B4B7 moulding lit by
    # the key below renders at roughly 45 %, which is where the sheet has it.
    s.view_settings.exposure = float(os.environ.get('AGRI_EXPOSURE', '0.0'))
    # AgX is Blender 4.x's filmic transform and the only one that keeps a
    # specular highlight from clipping to flat white while retaining shadow
    # detail. Standard (the previous build's setting) is a straight sRGB encode:
    # on a scene with four lights it crushes the shadow side and blows the key,
    # which is most of why the earlier renders read as flat untextured plastic.
    try:
        s.view_settings.view_transform = 'AgX'
        s.view_settings.look = 'AgX - Medium Contrast'
    except TypeError:
        s.view_settings.view_transform = 'Filmic'
        s.view_settings.look = 'None'
    return s


def look_at(obj, target):
    """Aim at a Blender-world point.

    rotation_euler is RADIANS and to_track_quat already returns radians through
    to_euler(). An earlier version printed the result through math.degrees() and
    assigned those DEGREES straight into rotation_euler, rotating the camera by
    67 rad instead of 67 deg and framing empty sky.
    """
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def add_light(col, name, kind, energy, loc, target, size=None, color=(1, 1, 1)):
    data = bpy.data.lights.new(name, type=kind)
    data.energy = energy
    data.color = color
    if kind == 'AREA':
        data.shape = 'DISK'
        data.size = size or 500.0
    elif kind == 'SUN':
        data.angle = radians(2.5)
    obj = bpy.data.objects.new(name, data)
    col.objects.link(obj)
    obj.location = loc
    look_at(obj, target)
    return obj


def add_camera(col, name, loc, target, lens=62.0):
    """A camera that can actually see a millimetre-scale scene.

    clip_start / clip_end are MANDATORY. Blender's default clip_end is 1000, and
    this model is authored in millimetres: the node is ~800 mm tall and the
    frame sits 1300-3000 mm out, so with the default everything past one metre
    is clipped to nothing and the render comes back as bare background. It looks
    exactly like broken geometry and is neither.
    """
    data = bpy.data.cameras.new(name)
    obj = bpy.data.objects.new(name, data)
    col.objects.link(obj)
    obj.location = loc
    data.lens = lens
    data.sensor_width = 36
    # PIN THE SENSOR FIT TO HORIZONTAL. Blender's default is 'AUTO', which maps
    # sensor_width onto the frame's LONGER edge. fit_camera assumes sensor_width
    # is the frame's WIDTH, so on the portrait shots the assumption inverted:
    # AUTO treated 36 mm as the vertical sensor, the solver believed it was the
    # horizontal one, and the derived vertical field came out 1/aspect too wide
    # -- so the solver placed the camera ~20 % too close and cropped the solar
    # panel off the top of the hero. Pinning the fit makes the solver's premise
    # true by construction rather than by luck of the aspect ratio.
    data.sensor_fit = 'HORIZONTAL'
    data.clip_start = 2.0
    data.clip_end = 200000.0
    look_at(obj, target)
    return obj


def frame_distance(cam, radius, margin=1.28):
    """Distance at which a sphere of `radius` exactly fills the frame, times a
    margin.

    The previous build framed on `radius * 2.45`, a constant picked by eye. That
    works only for the one aspect ratio and lens it was picked for: on a
    landscape frame the VERTICAL field is the binding one, so the same constant
    that framed the pole clipped the solar panel off the top. Deriving the
    distance from the actual frustum means a lens or resolution change cannot
    silently crop the product.
    """
    s = bpy.context.scene
    ar = float(s.render.resolution_y) / float(s.render.resolution_x)
    sw, f = cam.data.sensor_width, cam.data.lens
    hfov = 2.0 * atan(sw / 2.0 / f)
    vfov = 2.0 * atan(sw * ar / 2.0 / f)
    return radius / sin(min(hfov, vfov) / 2.0) * margin


def fit_camera(cam, bbox, dirv, look, margin=1.06):
    """Place `cam` on `dirv` from `look`, at the closest distance that still
    contains every corner of `bbox`.

    Framing on the bounding SPHERE is what the previous build did, and it is
    wasteful for a tall thin product: the sphere that contains a 253 x 158 x
    634 mm node has a 350 mm radius, most of which is empty air beside the pole,
    so the node ends up occupying a third of the frame. Projecting the eight
    corners and solving for the distance directly fills the frame instead.

    Closed form rather than a search. With the camera on `dirv` aimed at `look`,
    a corner at camera-space offset `v` from the aim point sits at depth
    `dist - v.z`, so it is inside the frustum when
        dist >= v.z + |v.x| / tan(hfov/2)   and the same for y.
    """
    s = bpy.context.scene
    ar = float(s.render.resolution_y) / float(s.render.resolution_x)
    sw, f = cam.data.sensor_width, cam.data.lens
    hf = sw / 2.0 / f
    vf = hf * ar

    d = dirv.normalized()
    # The camera basis is taken from the SAME quaternion look_at will assign,
    # not from cam.matrix_world. matrix_world is only recomputed when the
    # depsgraph evaluates, and assigning location/rotation_euler does not trigger
    # that: reading it back here returns the identity, every corner projects to
    # the same point and the solver collapses to a nonsense distance. (This is the
    # same trap as the "camera renders as bare background" note further down --
    # matrix_world is not live in a background session.)
    q = (-d).to_track_quat('-Z', 'Y')
    inv = q.to_matrix().inverted()

    mn, mx = bbox
    dist = 0.0
    for x in (mn.x, mx.x):
        for y in (mn.y, mx.y):
            for z in (mn.z, mx.z):
                v = inv @ (Vector((x, y, z)) - look)
                dist = max(dist, v.z + abs(v.x) / hf, v.z + abs(v.y) / vf)

    cam.location = look + d * (dist * margin)
    look_at(cam, look)
    return dist * margin


def model_bounds(col, skip=('ctx_', 'CAM_', 'LIGHT', 'LOOM'), above_ground=True):
    """World-space bounds of the product geometry.

    `above_ground` drops the buried part of the mast. The mast is modelled
    200 mm into the soil because a pole that stops at the mud line looks like it
    is resting on the surface, but framing a product shot on it wastes a fifth of
    the frame on something the viewer cannot see.
    """
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in col.objects:
        if o.type != 'MESH' or any(s in o.name for s in skip):
            continue
        # The farm hangs under one ctx_ root; the 'model' frame is the NODE,
        # not the 96 m of paddy around it, so children of a skipped root are
        # skipped here too (the field camera solves against this box).
        if o.parent is not None and any(s in o.parent.name for s in skip):
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            if above_ground:
                w = Vector((w.x, w.y, max(w.z, -12.0)))
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    return mn, mx


# name, direction, lens, focus frame, context mode
VIEWS = [
    # name, camera direction (the camera sits at target + dir * distance),
    # focal length, which focus frame to solve against, which backdrop, which
    # object prefixes to suppress for this shot, how much air to leave, what
    # aspect to shoot, and any exposure override for this shot alone.
    #
    # `hide` exists because two of these are DETAIL shots and a detail shot is
    # allowed to remove what is in the way. The interior view cannot show the
    # cavity with the solar panel hanging over it: the panel's lower edge sits
    # 21 mm below the box's lid, so no camera framing can separate them -- fitting
    # the box tight enough to push the panel out of frame crops the lid instead,
    # which is exactly what the production pass did. Suppressing SOL_ for the
    # interior is the same move as taking the door off, and it also stops the
    # panel throwing its own shadow into the cavity.
    #
    # `res` IS NOT COSMETIC. The node is 661 mm tall and 246 wide, so in a 1.45:1
    # landscape frame it fills the height and leaves a third of the width as
    # empty backdrop. Shooting the four whole-node views 4:5 portrait puts that
    # width to work; the fit solver reads the aspect from the scene, so the
    # framing follows without a second set of numbers.
    #
    # `ev` is for the interior. An open box in a bright studio is brightly lit
    # inside by construction -- all four suns AND a light environment see the
    # cavity directly through the open lid and nothing occludes them -- so the
    # same exposure that gives the exterior its range maps the cavity's white
    # mouldings onto the top of the curve. Seven tenths of a stop down brings the
    # mouldings back to a readable grey without touching the exterior shots.
    {'name': 'hero', 'dir': Vector((0.34, -0.93, 0.22)), 'lens': 58.0,
     'frame': 'model', 'bg': 'studio', 'hide': (), 'margin': 1.10,
     'res': (1240, 1550)},
    {'name': 'front', 'dir': Vector((0.12, -0.99, 0.13)), 'lens': 58.0,
     'frame': 'model', 'bg': 'studio', 'hide': (), 'margin': 1.10,
     'res': (1240, 1550)},
    {'name': 'right', 'dir': Vector((0.96, -0.24, 0.12)), 'lens': 58.0,
     'frame': 'model', 'bg': 'studio', 'hide': (), 'margin': 1.10,
     'res': (1240, 1550)},
    # The fourth cardinal elevation, added on request. The sheet shipped front,
    # right and back; the left face was never shot on its own. Same lens, margin,
    # aspect and light rig as its three siblings, with only the bearing mirrored,
    # so it reads as part of the same set rather than a different shoot.
    {'name': 'left', 'dir': Vector((-0.96, -0.24, 0.12)), 'lens': 58.0,
     'frame': 'model', 'bg': 'studio', 'hide': (), 'margin': 1.10,
     'res': (1240, 1550)},
    {'name': 'back', 'dir': Vector((-0.42, 0.86, 0.28)), 'lens': 58.0,
     'frame': 'model', 'bg': 'studio', 'hide': (), 'margin': 1.10,
     'res': (1240, 1550)},
    {'name': 'interior', 'dir': Vector((0.24, -0.93, 0.27)), 'lens': 50.0,
     'frame': 'enc', 'bg': 'studio', 'hide': ('SOL_',), 'margin': 1.02,
     'res': (1600, 1150), 'ev': -0.20},
    {'name': 'sensors', 'dir': Vector((0.70, -0.66, 0.28)), 'lens': 55.0,
     'frame': 'lower', 'bg': 'studio', 'hide': (), 'margin': 1.10,
     'res': (1240, 1550)},
    # THE FIELD SHOT IS COMPOSED, NOT SOLVED.
    #
    # Every other view answers "does the product fit"; this one answers "does
    # it read as a photograph". The fit solver frames the node's bounding box,
    # and a bounding box is not a composition: it put the node dead centre with
    # equal air all round, standing in a sea of crop with no receding plot and
    # no horizon. So this view carries an explicit EYE and AIM instead, and the
    # solver is bypassed.
    #
    # Numbers are the JS frame's (x east, y up, z south); render_views places
    # them in Blender world directly. Eye is 1600 mm above the bund crown
    # (280 + 1600 = 1880), 3.86 m out on the node's own 3/4 bearing -- the same
    # bearing `dir` documents, which is why `dir` stays as the fallback. The
    # aim is the point 3.9 m along that bearing at 965 mm, a steady 13.4 deg
    # down: far enough that the horizon lands in the frame's upper fifth, and
    # shallow enough -- with the 32 mm lens -- that the stilling tube's
    # waterline, the whole point of the boom, sits at ~92% H with its ripple
    # rings and reflection inside the bottom edge. The node's mast-to-waterline
    # cluster then spans about a third of frame height.
    # (Rendered at 40 mm first: the waterline rode at 97% H and its rings
    # never read. 35 mm brought it to ~96% H, still too tight -- the contact
    # and the near arc of the ring sat on the frame edge. The physical
    # constraint is that a 1.97 m eye 3.9 m from a 90 mm waterline needs
    # ~13 deg of tilt to see it, and the tilt, plus the wider lens, is what
    # buys the water.)
    {'name': 'field', 'dir': Vector((0.86, -0.48, 0.20)), 'lens': 32.0,
     'frame': 'field', 'bg': 'field', 'hide': (), 'margin': 1.10,
     'res': (1600, 1100),
     'eye': Vector((3300.0, -2000.0, 1880.0)),
     'aim': Vector((-66.0, -121.0, 965.0))},

    # THE SAME SCENE FROM THE FOUR SIDES, added for review. Same eye height
    # (1880 = 1600 above the bund crown), same horizontal radius (3855) and the
    # same aim as the composed shot above -- only the bearing changes, so the
    # four frames read as four sides of one installation instead of four
    # different compositions. The light rig re-aims at `aim` per view and the
    # field sun is a fixed direction, so the lighting matches across bearings
    # too. Compass in the Blender frame: +x is east and +y is north (the
    # contract frame's +z south maps to Blender -y), so 'field-east' is the
    # camera due +x of the aim. The shipped 'field' shot sits between these,
    # on the 3/4 bearing.
    {'name': 'field-east', 'dir': Vector((0.97, 0.0, 0.23)), 'lens': 32.0,
     'frame': 'field', 'bg': 'field', 'hide': (), 'margin': 1.10,
     'res': (1600, 1100),
     'eye': Vector((3789.0, -121.0, 1880.0)),
     'aim': Vector((-66.0, -121.0, 965.0))},
    {'name': 'field-north', 'dir': Vector((0.0, 0.97, 0.23)), 'lens': 32.0,
     'frame': 'field', 'bg': 'field', 'hide': (), 'margin': 1.10,
     'res': (1600, 1100),
     'eye': Vector((-66.0, 3734.0, 1880.0)),
     'aim': Vector((-66.0, -121.0, 965.0))},
    {'name': 'field-west', 'dir': Vector((-0.97, 0.0, 0.23)), 'lens': 32.0,
     'frame': 'field', 'bg': 'field', 'hide': (), 'margin': 1.10,
     'res': (1600, 1100),
     'eye': Vector((-3921.0, -121.0, 1880.0)),
     'aim': Vector((-66.0, -121.0, 965.0))},
    {'name': 'field-south', 'dir': Vector((0.0, -0.97, 0.23)), 'lens': 32.0,
     'frame': 'field', 'bg': 'field', 'hide': (), 'margin': 1.10,
     'res': (1600, 1100),
     'eye': Vector((-66.0, -3976.0, 1880.0)),
     'aim': Vector((-66.0, -121.0, 965.0))},

    # The sheet's Exploded View panel, and the one view that is NOT shot against
    # the assembled model.
    #
    # It cannot be: build() creates the objects, so calling it twice in a process
    # duplicates the node rather than separating it, and apply_explode() moves
    # what is already there. So this view is produced by a SECOND run of the
    # script with --explode, which builds once and separates once. render_views
    # enforces the pairing from the other side -- an --explode run renders only
    # this view, and an assembled run cannot render it -- because the failure
    # mode of getting that wrong is a picture labelled "exploded" that is not.
    #
    # The lens is wider than the whole-node shots for the same reason the frame is
    # solved against the exploded bounds: once the assemblies separate, the model
    # grows from 246 x 848 mm to roughly 500 x 1000, and a lens chosen for the
    # assembled node puts the separated lid on the frame edge. The margin came
    # down from 1.30 once it was measured rather than guessed -- the panel is
    # nearly horizontal now, so the explode throws the assemblies further apart in
    # x than they used to go, and 1.30 left the group occupying half the frame.
    {'name': 'exploded', 'dir': Vector((0.44, -0.82, 0.30)), 'lens': 52.0,
     'frame': 'model', 'bg': 'studio', 'hide': (), 'margin': 1.16,
     'res': (1500, 1250)},
]


def render_views(col, out_dir, preview, rev, explode):
    """The customer sheet's panels: seven of the assembled node, one of it
    separated into its assemblies."""
    sceneb = model_bounds(col)
    ctr = (sceneb[0] + sceneb[1]) / 2.0
    rad = (sceneb[1] - sceneb[0]).length / 2.0
    print('BOUNDS min=%s max=%s radius=%.0f'
          % ([round(v) for v in sceneb[0]], [round(v) for v in sceneb[1]], rad))

    # Focus frames: an explicit box and aim point, all in Blender world space and
    # all DERIVED from the layout, so a contract change moves the cameras with
    # it. A box rather than a radius because fit_camera projects it and solves
    # for the true distance -- see its docstring for why the sphere is wasteful.
    e = CONTRACT['revisions'][rev]['enclosure']
    enc_c = Vector((ENC_POS[0], -(ENC_POS[2] + e['d'] / 2.0 + e['lidHeight'] * 0.5),
                    ENC_POS[1]))
    # THE DEPTH HERE IS LOAD-BEARING. It was 148 mm -- the box plus 6 mm behind
    # and 30 mm in front, numbers left from when a mast and a bracket were meant
    # to be in shot. The box is 75 mm deep. fit_camera projects all eight corners
    # and the camera looks along a direction that is 0.27 of the way along the
    # depth axis, so 73 mm of empty air in front of the lid was being projected
    # into the frame as ~20 mm of extra height and solving the camera further
    # back: the box came out at 69 % of frame height with a 1.02 margin. The box
    # AND its lid are what this view exists to show, and nothing else is in the
    # frame, so nothing else is in the box.
    enc_box = (Vector((-(e['w'] / 2.0 + 7.0), -(ENC_POS[2] + e['d'] / 2.0 + 14.0),
                       ENC_POS[1] - e['h'] / 2.0 - 6.0)),
               Vector((e['w'] / 2.0 + 7.0, -(ENC_POS[2] - e['d'] / 2.0 - 4.0),
                       ENC_POS[1] + e['h'] / 2.0 + e['lidHeight'] + 2.0)))
    # The 'lower' frame spans the WHOLE lower assembly now: the soil sensor and
    # box underside at -x, the boom's end with the tube, shroud and submerged
    # bottom at +x. Written against TUBE_POS so it follows the boom contract
    # the same way the build does.
    low_c = Vector(((TUBE_POS[0] - 118.0) / 2.0, 0.0, 250.0))
    low_box = (Vector((-118.0, -115.0, -130.0)),
               Vector((TUBE_POS[0] + 80.0, 55.0, 630.0)))

    focus = {'model': (sceneb, ctr), 'enc': (enc_box, enc_c),
             'lower': (low_box, low_c), 'field': (sceneb, Vector((0, 0, 300.0)))}

    only = [v.strip() for v in os.environ.get('AGRI_VIEWS', '').split(',') if v.strip()]
    if only:
        views = [v for v in VIEWS if v['name'] in only]
    elif preview:
        views = [VIEWS[0]]
    else:
        views = VIEWS
    if rev == 'v2':
        views = [v for v in views if v['name'] not in ('interior', 'sensors')]

    # The exploded view and the assembled model are mutually exclusive, and the
    # pairing is enforced here rather than trusted. An --explode run has already
    # separated every assembly, so any other view would be shot against a node
    # with its lid floating 165 mm above it and be filed under its assembled
    # name; and an assembled run asked for 'exploded' would produce a picture
    # labelled "exploded" showing a solid node. Both are worse than no frame.
    if explode > 0.0:
        views = [v for v in VIEWS if v['name'] == 'exploded']
    else:
        views = [v for v in views if v['name'] != 'exploded']

    # setup_render has already applied AGRI_EXPOSURE; each view may bias from it.
    base_ev = bpy.context.scene.view_settings.exposure

    for v in views:
        name, dirv, lens = v['name'], v['dir'], v['lens']
        which, bg = v['frame'], v['bg']
        set_context_mode(col, bg)
        # Resolution and exposure go in BEFORE the fit: fit_camera reads the
        # frame's aspect ratio out of the scene, so a portrait shot solved against
        # landscape dimensions would be framed for the wrong frustum.
        s = bpy.context.scene
        rw, rh = v['res']
        if preview:
            # Preview keeps the view's aspect so the fit is solved for the same
            # frustum the production run will use, just at a smaller size.
            k = min(900.0 / rw, 620.0 / rh)
            rw, rh = max(2, int(rw * k)), max(2, int(rh * k))
        s.render.resolution_x, s.render.resolution_y = rw, rh
        s.view_settings.exposure = v.get('ev', base_ev)
        # The film's look is per shot, like its exposure. On the neutral sweep
        # the Punchy look's extra mid-tone contrast is what makes a 0.5 % 
        # roughness difference visible at all; on the field shot the same look
        # would push the crop's greens, so the open-air views keep Medium.
        try:
            s.view_settings.look = ('AgX - Punchy' if v['bg'] == 'studio'
                                    else 'AgX - Medium Contrast')
        except TypeError:
            pass
        # The sheet's "Enclosure Interior (Detailed)" panel is the one an
        # engineer checks the build against, and it cannot be shot with the door
        # on. Every other view gets the lid back.
        for o in col.objects:
            if o.name.startswith('LID_'):
                o.hide_render = (name == 'interior')
            elif v['hide'] and o.name.startswith(v['hide']):
                o.hide_render = True
            elif o.name.startswith(('SOL_', 'ENC_', 'LID_', 'PCB_', 'BAT_', 'WIR_',
                                    'SOIL_', 'TUB_', 'MAST_', 'LOOM')):
                o.hide_render = False

        bbox, tgt = focus[which]
        # An explicit eye/aim overrides the solver: this shot is COMPOSED, and a
        # solver that centres a bounding box would recompose it. The rig still
        # sizes itself off the subject's bounds, but it re-aims at the shot's
        # own aim point so the key lands where the frame is pointed.
        if 'eye' in v:
            tgt = v['aim']
        # Light-rig scale uses the bbox's CIRCUMSPHERE, not its width: the hero
        # box is 246 mm wide but 634 mm tall, so sizing the rig on width alone
        # would put the key lights inside the model's own bounding volume, where
        # they light one face and leave the rest of it in the dark.
        r = max(60.0, (bbox[1] - bbox[0]).length / 2.0)
        cam = add_camera(col, 'CAM_' + name, Vector((0, 0, 0)), tgt, lens)
        if 'eye' in v:
            cam.location = v['eye']
            look_at(cam, tgt)
        else:
            fit_camera(cam, bbox, dirv, tgt, margin=v['margin'])
        bpy.context.scene.camera = cam

        # Studio rig.
        #
        # SUN, not AREA, for the key/fill/rim. A Blender point or area light's
        # contribution falls off as 1/d^2 in SCENE units, and this scene is
        # authored in MILLIMETRES: the subject sits ~1,300 units from the lights,
        # so matching a metres-scale studio needs roughly a million times the
        # wattage. That is why the previous pass, at 1.9 MW per lamp, still came
        # back under-exposed -- the number was being tuned blind against a
        # 10^6-scale unknown. A Sun's `energy` is irradiance in W/m^2 and does
        # not fall off at all, so the value means the same thing in a millimetre
        # scene as in a metre one and can be reasoned about directly.
        #
        # Four sources: a warm key over the front-left shoulder, a cool rim from
        # behind-right, a soft fill opposing the key, and a dim upward bounce.
        # One source leaves the shadow side carrying no information, which is
        # what makes a CG render read as flat grey plastic.
        #
        # THE ENVIRONMENT NOW DOES THE FILLING, so the fill and bounce lamps are
        # small corrections rather than the main source on the shadow side. That
        # is the one real difference a light sweep makes to a rig: a bright room
        # bounces from every direction through the open frames, and two are
        # enough -- a soft kick opposite the key so the shadow side is not dead,
        # and a weak upward bounce so the undersides of the clamps and the boot
        # are not black holes.
        #
        # The rim gained, not lost: against a sweep this light, a dark edge is
        # what separates the node's silhouette from its background, so the rim
        # exists to draw a cool highlight along the -x edge and the top of the
        # tube rather than to light anything. Without it the pole and the sweep
        # merge -- which is exactly the failure the sheet's own panels avoid by
        # keeping the subject's edges bright.
        # The key is a key again. With the sweep out of the light path the room is
        # the world plus these four, so the numbers here mean what light-rig numbers
        # normally mean: a 2.4 W/m2 key, a rim at 40 % of it for edge separation
        # against a light background, a fill, and a bounce for the undersides.
        for nm, en, ldir, ang, cc in LIGHT_RIG['studio' if bg == 'studio' else 'field']:
            lgt = add_light(col, '%s_%s' % (name, nm), 'SUN', en,
                            tgt + Vector(ldir).normalized() * r * 4.0, tgt, color=cc)
            lgt.data.angle = radians(ang)
        # One large area light purely for the soft specular shape a sun cannot
        # give: a bare sun leaves a hard pinpoint highlight that reads as a
        # raytrace, where a real photograph of a moulding shows a broad sheen.
        add_light(col, '%s_soft' % name, 'AREA', SOFT_AREA_ENERGY['studio' if bg == 'studio' else 'field'],
                  tgt + Vector((-0.5, -0.6, 0.9)).normalized() * r * 2.6, tgt,
                  size=r * 1.3, color=(1.0, 0.98, 0.94))

        if bg == 'field':
            # The sun the sky texture is already drawn around. It is placed from
            # FIELD_SUN_DIR, the same direction FIELD_SUN_ELEV_DEG/ROT_DEG encode
            # for the sky, so the highlight in the water and the shadow under the
            # enclosure agree with where the sky's bright quarter is.
            add_light(col, '%s_sun' % name, 'SUN', FIELD_SUN_ENERGY,
                      tgt + Vector(FIELD_SUN_DIR).normalized() * r * 6.0, tgt,
                      color=(1.0, 0.95, 0.84))

        bpy.context.scene.render.filepath = os.path.join(
            out_dir, 'agri-grid-node-%s%s.png' % (name, '-rev2' if rev == 'v2' else ''))
        # MANDATORY: setting cam.location does not refresh matrix_world in
        # background mode, and Cycles renders from matrix_world. Without
        # frame_set the camera is evaluated at the origin -- inside the pole --
        # and every render comes back as bare background.
        bpy.context.scene.frame_set(bpy.context.scene.frame_current)
        bpy.ops.render.render(write_still=True)
        print('RENDERED', bpy.context.scene.render.filepath)


def render_interior_open_lid(col):
    """Hide the lid and its fasteners for the interior shot.

    The sheet's "Enclosure Interior (Detailed)" panel is the one an engineer
    checks the build against, and it cannot be shot with the door on.
    """
    for o in col.objects:
        if o.name.startswith('LID_'):
            o.hide_render = True


def export_all(out_dir, tag, col):
    """Export GEOMETRY ONLY.

    The dimension layer is FONT curves with no mesh data: handing them to a
    glTF/STL/OBJ/FBX exporter is at best skipped and at worst a hard failure.
    They are annotation, not product, so a CAD or slicer consumer gets the node
    alone.
    """
    dim_coll = bpy.data.collections.get('AGRI_DIMENSIONS')
    prev = [o.name for o in bpy.context.selected_objects]
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in bpy.context.scene.objects:
        if o.type == 'MESH' and not o.name.startswith('ctx_') and \
                (dim_coll is None or o.name not in dim_coll.objects):
            o.select_set(True)

    for fmt, fn in (
            ('STL', os.path.join(out_dir, 'agri-grid-node%s.stl' % tag)),
            ('OBJ', os.path.join(out_dir, 'agri-grid-node%s.obj' % tag)),
            ('GLB', os.path.join(out_dir, 'agri-grid-node%s.glb' % tag)),
            ('FBX', os.path.join(out_dir, 'agri-grid-node%s.fbx' % tag))):
        if fmt == 'STL':
            bpy.ops.wm.stl_export(filepath=fn, export_selected_objects=True)
        elif fmt == 'OBJ':
            bpy.ops.wm.obj_export(filepath=fn, export_selected_objects=True)
        elif fmt == 'GLB':
            bpy.ops.export_scene.gltf(filepath=fn, export_format='GLB',
                                      use_selection=True)
        elif fmt == 'FBX':
            bpy.ops.export_scene.fbx(filepath=fn, use_selection=True)
        print('EXPORTED', fn)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for n in prev:
        o = bpy.data.objects.get(n)
        if o is not None:
            o.select_set(True)


def report_geometry(col):
    verts = tris = 0
    meshes = [o for o in col.objects if o.type == 'MESH']
    for o in meshes:
        verts += len(o.data.vertices)
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
    print('GEOMETRY meshes=%d verts=%d tris=%d' % (len(meshes), verts, tris))
    return verts, tris


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------


def product_objects(col):
    """Every mesh in the assembly, and nothing else.

    The cyclorama and the paddy are scene furniture, not the product. Exporting
    them would put a 16 m backdrop in the STL and make the file useless in a
    slicer and unreadable in any viewer, so the exclusion is by name prefix
    rather than by a hand-kept list that goes stale the first time an object is
    renamed.
    """
    skip = ('ctx_', 'CAM_', 'LIGHT')
    return [o for o in col.objects
            if o.type in ('MESH', 'CURVE')
            and not o.name.startswith(skip)
            and not (o.parent is not None and o.parent.name.startswith(skip))]


def object_world_bbox(o):
    """World-space bounds from the VERTICES, not from obj.bound_box.

    bound_box is a cached value that a background session does not refresh after
    a matrix_world assignment, which is the same trap that made `cam.matrix_world`
    stale earlier in this build. Reading the vertices costs a few milliseconds
    and cannot be wrong.
    """
    mn = Vector((1e18, 1e18, 1e18))
    mx = Vector((-1e18, -1e18, -1e18))
    if o.type != 'MESH':
        return None
    mw = o.matrix_world
    for v in o.data.vertices:
        w = mw @ v.co
        for i in range(3):
            if w[i] < mn[i]:
                mn[i] = w[i]
            if w[i] > mx[i]:
                mx[i] = w[i]
    return mn, mx


def export_assets(col, out, rev):
    """Write the deliverables the web viewer, the print queue and the validator
    actually read: .blend, .stl, .obj/.mtl, .glb, and a bbox manifest.

    THE REBUILD DROPPED THIS STEP and the consequence was not visible in a
    render: out/ still held the PREVIOUS model's .obj, .stl and .glb, dated
    before the rebuild. The shipped mesh was therefore the model the rebuild
    replaced. A build that renders the new node and exports the old one is worse
    than one that exports nothing, because the exports look current.

    The manifest matters as much as the files. It records each object's
    world-space bounding box measured from the mesh, so validate_contract.py can
    compare what was actually BUILT against what the contract SAYS, in
    millimetres, instead of trusting that the two agree.
    """
    tag = '-rev2' if rev == 'v2' else ''
    base = os.path.join(out, 'agri-grid-node' + tag)
    meshes = sorted(product_objects(col), key=lambda o: o.name)
    if not meshes:
        raise RuntimeError('export_assets: no product geometry in the collection')

    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]

    # Z-up for STL and OBJ: that is what a slicer and a CAD importer expect, and
    # the scene is already authored Z-up in world space after ROOT_M.
    bpy.ops.wm.save_as_mainfile(filepath=base + '.blend')
    bpy.ops.wm.stl_export(filepath=base + '.stl', export_selected_objects=True,
                          forward_axis='Y', up_axis='Z', apply_modifiers=True)
    bpy.ops.wm.obj_export(filepath=base + '.obj', export_selected_objects=True,
                          forward_axis='Y', up_axis='Z', apply_modifiers=True)
    bpy.ops.export_scene.gltf(filepath=base + '.glb', export_format='GLB',
                              use_selection=True, export_apply=True,
                              export_yup=True)

    manifest = {'revision': rev, 'units': 'mm',
                'axis': 'Z-up world; yup for the glb',
                'files': [os.path.basename(base) + e
                          for e in ('.blend', '.stl', '.obj', '.glb')],
                'objects': {}, 'counts': {}}
    tot_mn = Vector((1e18, 1e18, 1e18))
    tot_mx = Vector((-1e18, -1e18, -1e18))
    for o in meshes:
        bb = object_world_bbox(o)
        if bb is None:
            continue
        mn, mx = bb
        manifest['objects'][o.name] = {
            'min': [round(v, 3) for v in mn],
            'max': [round(v, 3) for v in mx],
            'size': [round(mx[i] - mn[i], 3) for i in range(3)]}
        for i in range(3):
            tot_mn[i] = min(tot_mn[i], mn[i])
            tot_mx[i] = max(tot_mx[i], mx[i])
    manifest['bounds'] = {'min': [round(v, 3) for v in tot_mn],
                          'max': [round(v, 3) for v in tot_mx],
                          'size': [round(tot_mx[i] - tot_mn[i], 3) for i in range(3)]}
    manifest['counts'] = {
        'meshes': len([o for o in meshes if o.type == 'MESH']),
        'curves': len([o for o in meshes if o.type == 'CURVE']),
        'tris': sum(len(o.data.loop_triangles) if o.type == 'MESH'
                    and (o.data.calc_loop_triangles() or True) else 0 for o in meshes
                    if o.type == 'MESH')}
    with open(os.path.join(out, 'export-manifest.json'), 'w') as fh:
        json.dump(manifest, fh, indent=1)
    print('EXPORTED %s.{blend,stl,obj,glb} + export-manifest.json (%d objects, bbox %s)'
          % (os.path.basename(base), len(manifest['objects']),
             manifest['bounds']['size']))


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    preview = '--preview' in argv
    do_export = '--export' in argv
    rev = 'v2' if '--rev2' in argv else 'rev1'
    out = next((a for a in argv if not a.startswith('--')), '/tmp/agri-grid-build')
    os.makedirs(out, exist_ok=True)

    # ONE scene reset, before anything exists, so bpy.context.scene is stable
    # for the whole run and the cameras and the geometry share a scene.
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # The exploded view is this same build with its assemblies translated by the
    # contract's step, so it cannot drift from the assembled model. --explode is
    # a separate run because build() creates the objects: calling it twice in one
    # process duplicates the node rather than separating it.
    explode = float(CONTRACT['render']['explodeStepMm']) if '--explode' in argv else 0.0
    col, g = build_grouped(rev, explode)
    print('LAYOUT', {k: round(v, 2) for k, v in g.items()})
    report_geometry(col)

    setup_world()
    setup_render(preview)
    render_views(col, out, preview, rev, explode)
    if do_export:
        export_assets(col, out, rev)

    print('BUILD COMPLETE ->', out)


if __name__ == '__main__':
    main()
