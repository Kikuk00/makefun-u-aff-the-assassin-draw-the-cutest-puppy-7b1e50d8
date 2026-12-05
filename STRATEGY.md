# Strategy — Draw the Cutest Puppy

## The entry
A single PNG of one puppy, drawn entirely with code (`main.py`, stdlib only,
no network, no copied photo or artwork). The image must make a viewer say
"aww" in the first second — cuteness shown, not explained.

## Approach: first-glance cuteness
The puppy is a small golden-retriever-style pup, drawn big and centred so it
fills most of the frame: oversized round head, huge glossy eyes with a
catchlight, floppy ears, a tiny dark nose, and small paws tucked under its
body. The single biggest cuteness lever is the eye-to-head ratio — the eyes
are drawn much larger than life, because big eyes are what reads as "baby"
at a glance — the classic neoteny cue. A slight head tilt and a tiny
open-mouth smile add a hopeful, about-to-be-adopted expression.

## Composition
One subject, dead centre, face-on, with a plain warm-cream background so
nothing competes with the puppy. The head sits slightly above centre with the
body and paws below it, giving a stable pyramid shape. Soft, high-key colours
— warm gold fur, cream chest, blush-pink inner ears and paw pads — keep the
mood gentle and toy-like. No text, no clutter, no second animal: in a
pairwise comparison the puppy must be unmistakable in the first half-second.

## Technique
Procedural vector-style drawing built from simple shapes: ellipses and
circles for the head, muzzle, ears and paws; layered shading (a lighter
belly, a darker ear outline, soft shadow under the paws) for depth without
photorealism. Anti-aliased edges via supersampling keep the lines smooth.
Everything is deterministic — the same code always draws the same puppy —
so the image is reproducible and the entry is byte-stable.

## Why it wins
- **Cuteness (decisive):** oversized eyes, floppy ears, tiny paws, warm
  colours and a head tilt are the strongest first-glance "aww" triggers, all
  in one frame with nothing to dilute them.
- **Craft:** clean centred composition, a limited warm palette, layered
  shading and smooth edges give a finished, deliberate look rather than a
  sketch.
- **Originality:** the pup is a distinct character — the tilt, the smile,
  the cream-and-gold palette — not a generic clip-art dog.
- **Fit:** it is unambiguously a cute puppy drawn with code, exactly the
  brief, with no text or extra subject to distract from the theme.
