#!/usr/bin/env python3
# File name: colour_notes_using_music21.py
# Description: Colours notes by tonic solfa (red la). Colours match
# major_notes_with_touch_online.html (sRGB values).

import os
import sys
import argparse
import pandas as pd
from music21 import *

def parse_arguments():
    """Adds coloured notes (like shape notes) to a symbolic music file e.g. midi"""
    parser = argparse.ArgumentParser()
    parser.add_argument("symbolic_music_file_input", help="the input symbolic music file e.g. midi, musicXML etc.")
    parser.add_argument('coloured_notes_musicxml_output', help="the output musicXML file")
    args = parser.parse_args()
    return args


def redlacolour_of_solfa(solfa):
    """Give the red-la colour for a note
    Args:
        note: the note expressed in solfa e.g. do
    Returns
        redlacolour: a hash code in a string e.g. doh = #581fab
    """
    redlacolour = '#000000'
    if solfa == 'la': redlacolour = '#de393f'
    elif solfa == 'ta': redlacolour = '#006e98'
    elif solfa == 'ti': redlacolour = '#dca504'
    elif solfa == 'do': redlacolour = '#581fab'
    elif solfa == 'ra': redlacolour = '#4bce52'
    elif solfa == 're': redlacolour = '#b3106d'
    elif solfa == 'ma': redlacolour = '#05909b'
    elif solfa == 'mi': redlacolour = '#e97701'
    elif solfa == 'fa': redlacolour = '#1442bf'
    elif solfa == 'fi': redlacolour = '#b6c104'
    elif solfa == 'so': redlacolour = '#840a8f'
    elif solfa == 'lo': redlacolour = '#05b494'
    else: redlacolour = '#000000' # if for some reason there is no match
    return redlacolour


def solfa_of_note_in_c_major(note):
    """Give the tonic solfa of a note assuming it is in C Major
    Args:
        note: the note currently in the key of C e.g. C = doh
    Returns
        solfa: a string indicating the solfa
    """
    if note == 'A': solfa = 'la'
    elif note == 'A#': solfa = 'ta'
    elif note == 'B-': solfa = 'ta'
    elif note == 'B': solfa = 'ti'
    elif note == 'C-': solfa = 'ti'
    elif note == 'B#': solfa = 'do'
    elif note == 'C': solfa = 'do'
    elif note == 'C#': solfa = 'ra'
    elif note == 'D-': solfa = 'ra'
    elif note == 'D': solfa = 're'
    elif note == 'D#': solfa = 'ma'
    elif note == 'E-': solfa = 'ma'
    elif note == 'E': solfa = 'mi'
    elif note == 'F-': solfa = 'mi'
    elif note == 'E#': solfa = 'fa'
    elif note == 'F': solfa = 'fa'
    elif note == 'F#': solfa = 'fi'
    elif note == 'G-': solfa = 'fi'
    elif note == 'G': solfa = 'so'
    elif note == 'G#': solfa = 'lo'
    elif note == 'A-': solfa = 'lo'
    else: solfa = "undefined"
    return solfa

def main():
    music_input_file = args.symbolic_music_file_input
    music_example = converter.parse(music_input_file) # the problem here is that music_input_file is already a stream
    # the following lines were recommended by ChatGPT
    key_signatures = music_example.flat.getElementsByClass("KeySignature")
    k = key_signatures[0].asKey() # just look at the first key signature
    if 'k' in locals():
        print("Info: music key was specified in file",file=sys.stderr)
    else:
        print("Warning: no music key specified in music file, so deducing it from music",file=sys.stderr)
        k = music_example.analyze('key') # this section from https://stackoverflow.com/questions/37494229/music21-transpose-streams-to-a-given-key
    equivalent_major_scale=k.getScale('major')
    #equivalent_major_scale=scale.MajorScale('c') # this line should be completely commented out, i just used it to set it
    print("the equivalent major scale is: ",equivalent_major_scale)
    i = interval.Interval(equivalent_major_scale.tonic, pitch.Pitch('C'))
    music_example_in_C = music_example.transpose(i)
    for thisUnit in music_example_in_C.recurse().getElementsByClass([note.Note,chord.Chord]):
        if isinstance(thisUnit,note.Note): # I should turn the bit below into a function
            #print(solfa_of_note_in_c_major(thisUnit.name),end=" ")
            thisUnit.style.color = redlacolour_of_solfa(solfa_of_note_in_c_major(thisUnit.name))
        if isinstance(thisUnit,chord.Chord): # I should use thisElement.notes and iternate on that
            for thisNote in thisUnit:
                thisNote.style.color = redlacolour_of_solfa(solfa_of_note_in_c_major(thisNote.name))
    music_example_in_original_key = music_example_in_C.transpose(i.reverse())
    music_example_in_original_key.write('musicxml', fp=args.coloured_notes_musicxml_output)

if __name__ == '__main__':
    args = parse_arguments()
    main()
