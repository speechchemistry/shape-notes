import QtQuick
import MuseScore 3.0

// Colours notes by tonic sol-fa ("red la" scheme), relative to the key signature,
// and gives them Aikin 7-shape noteheads.
// Colours from https://github.com/speechchemistry/shape-notes
// (major_notes_with_touch_online.html, sRGB values).
// Minor keys are treated as their relative major (la-based minor),
// like the original music21 script.

MuseScore {
    id: shapeNoteColours
    title: "Shape Note Colours"
    description: "Colours notes by tonic sol-fa degree (red la) and gives them Aikin shape noteheads, relative to the key signature. Works on the selection, or the whole score if nothing is selected."
    version: "0.2"
    categoryCode: "color-notes"

    // Index = semitones above do. Enharmonic pairs share a colour.
    property var solfaColours: [
        "#5a11b4", //  0 do
        "#27d23a", //  1 di / ra
        "#b2146d", //  2 re
        "#19909a", //  3 ri / ma
        "#e6791c", //  4 mi
        "#0336d6", //  5 fa
        "#b6c123", //  6 fi / se
        "#830f8e", //  7 so
        "#21b395", //  8 si / lo
        "#e91d33", //  9 la
        "#116e96", // 10 li / ta
        "#daa621"  // 11 ti
    ]

    // tpc (tonal pitch class) runs along the circle of fifths: C = 14, G = 15, F = 13 ...
    // A key signature with k sharps (negative = flats) has its major tonic at tpc 14 + k.
    // Each step of a fifth is 7 semitones, so the distance in semitones from do is:
    function semitonesAboveDo(tpc, keySig) {
        var fifths = tpc - (14 + keySig)
        return (((fifths * 7) % 12) + 12) % 12
    }

    function colourNote(note, keySig) {
        note.color = solfaColours[semitonesAboveDo(note.tpc, keySig)]
        // Aikin 7-shape noteheads. If you only want the colours, comment out the next line:
        note.headScheme = NoteHeadScheme.HEAD_SHAPE_NOTE_7_AIKIN
    }

    function colourChord(chord, keySig) {
        var i, j
        for (i = 0; i < chord.notes.length; i++)
            colourNote(chord.notes[i], keySig)
        var graces = chord.graceNotes
        for (i = 0; i < graces.length; i++)
            for (j = 0; j < graces[i].notes.length; j++)
                colourNote(graces[i].notes[j], keySig)
    }

    onRun: {
        if (!curScore) {
            console.warn("No score is currently open.")
            quit()
            return
        }

        var cursor = curScore.newCursor()
        var startStaff, endStaff, endTick
        var fullScore = false

        cursor.rewind(Cursor.SELECTION_START)
        if (!cursor.segment) {
            fullScore = true
            startStaff = 0
            endStaff = curScore.nstaves - 1
        } else {
            startStaff = cursor.staffIdx
            cursor.rewind(Cursor.SELECTION_END)
            endTick = cursor.segment ? cursor.tick : curScore.lastSegment.tick + 1
            endStaff = cursor.staffIdx
        }

        curScore.startCmd()
        for (var staff = startStaff; staff <= endStaff; staff++) {
            for (var voice = 0; voice < 4; voice++) {
                cursor.rewind(Cursor.SELECTION_START)
                cursor.voice = voice
                cursor.staffIdx = staff
                if (fullScore)
                    cursor.rewind(Cursor.SCORE_START)

                while (cursor.segment && (fullScore || cursor.tick < endTick)) {
                    var el = cursor.element
                    if (el && el.type === Element.CHORD)
                        colourChord(el, cursor.keySignature)
                    cursor.next()
                }
            }
        }
        curScore.endCmd()
        quit()
    }
}
