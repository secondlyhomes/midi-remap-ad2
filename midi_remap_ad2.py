#!/usr/bin/env python3
"""
MIDI Drum Remapper: General MIDI -> Addictive Drums 2

Reads a GM-mapped drum MIDI file and remaps all note numbers
to the Addictive Drums 2 default keymap.

Usage:
    python midi-remap-ad2.py input.mid [output.mid]

If no output path is given, saves as "<input>_AD2.mid".
"""

import sys
from pathlib import Path
from copy import deepcopy

try:
    from mido import MidiFile, MidiTrack
except ImportError:
    print("Error: 'mido' package required. Install with: pip install mido")
    sys.exit(1)


# General MIDI drum note -> Addictive Drums 2 note mapping
# Source: Addictive Drums 2 Keymap PDF (XLN Audio, June 2021)
GM_TO_AD2 = {
    35: 36,  # Acoustic Bass Drum   -> AD2 Kick
    36: 36,  # Bass Drum 1          -> AD2 Kick
    37: 42,  # Side Stick           -> AD2 Snare SideStick
    38: 38,  # Acoustic Snare       -> AD2 Snare Open Hit
    39: 39,  # Hand Clap            -> AD2 Snare Rimshot (dbl)
    40: 40,  # Electric Snare       -> AD2 Snare Open Hit (dbl)
    41: 65,  # Low Floor Tom        -> AD2 Tom 4 Open Hit
    42: 49,  # Closed Hi-Hat        -> AD2 HiHat Closed 1 Tip
    43: 67,  # High Floor Tom       -> AD2 Tom 3 Open Hit
    44: 48,  # Pedal Hi-Hat         -> AD2 HiHat Pedal Closed
    45: 69,  # Low Tom              -> AD2 Tom 2 Open Hit
    46: 57,  # Open Hi-Hat          -> AD2 HiHat Open D
    47: 69,  # Low-Mid Tom          -> AD2 Tom 2 Open Hit
    48: 71,  # Hi-Mid Tom           -> AD2 Tom 1 Open Hit
    49: 77,  # Crash Cymbal 1       -> AD2 Cymbal 1 Hit
    50: 71,  # High Tom             -> AD2 Tom 1 Open Hit
    51: 60,  # Ride Cymbal 1        -> AD2 Ride 1 Tip
    52: 89,  # Chinese Cymbal       -> AD2 Cymbal 4 Hit
    53: 61,  # Ride Bell            -> AD2 Ride 1 Bell
    54: 47,  # Tambourine           -> AD2 Flexi 1 Hit A
    55: 91,  # Splash Cymbal        -> AD2 Cymbal 5 Hit
    56: 76,  # Cowbell              -> AD2 Flexi 1 Hit D
    57: 77,  # Crash Cymbal 2       -> AD2 Cymbal 1 Hit
    58: 100, # Vibraslap            -> AD2 Flexi 3 Hit A
    59: 62,  # Ride Cymbal 2        -> AD2 Ride 1 Shaft
}


def remap_midi(input_path: str, output_path: str) -> dict:
    """Remap a GM drum MIDI file to AD2 mapping. Returns stats."""
    mid = MidiFile(input_path)
    new_mid = deepcopy(mid)

    stats = {"remapped": 0, "unchanged": 0, "unmapped": set()}

    for track in new_mid.tracks:
        for msg in track:
            if msg.type in ("note_on", "note_off") and msg.channel == 9:
                # Channel 10 (0-indexed: 9) is GM drums
                if msg.note in GM_TO_AD2:
                    msg.note = GM_TO_AD2[msg.note]
                    stats["remapped"] += 1
                else:
                    stats["unmapped"].add(msg.note)
                    stats["unchanged"] += 1
            elif msg.type in ("note_on", "note_off"):
                # Some MIDI files put drums on channel 0 instead of 9
                if msg.note in GM_TO_AD2:
                    msg.note = GM_TO_AD2[msg.note]
                    stats["remapped"] += 1
                else:
                    stats["unmapped"].add(msg.note)
                    stats["unchanged"] += 1

    new_mid.save(output_path)
    return stats


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    input_path = Path(sys.argv[1])
    if not input_path.exists():
        print(f"Error: File not found: {input_path}")
        sys.exit(1)

    if len(sys.argv) >= 3:
        output_path = Path(sys.argv[2])
    else:
        output_path = input_path.with_stem(input_path.stem + "_AD2")

    print(f"Input:  {input_path}")
    print(f"Output: {output_path}")
    print()

    stats = remap_midi(str(input_path), str(output_path))

    print(f"Done! Remapped {stats['remapped']} note events.")
    if stats["unmapped"]:
        print(f"Warning: {len(stats['unmapped'])} unmapped notes left unchanged: {sorted(stats['unmapped'])}")
    print(f"\nSaved to: {output_path}")


if __name__ == "__main__":
    main()
