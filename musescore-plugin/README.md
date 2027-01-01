# Shape Note Colours: MuseScore plugin

Colours the noteheads in a MuseScore score by tonic sol-fa and gives them Aikin (7-shape) noteheads, using the same colours as the [multi-touch keyboard](../major_notes_with_touch_online.html). It's written for MuseScore 4.

## Installing

1. Copy `shape_note_colours.qml` into your MuseScore plugins folder. To find the folder, look in MuseScore under **Edit → Preferences → General → Folders → Plugins**.
2. Restart MuseScore, open **Plugins → Manage plugins**, and enable **Shape Note Colours**.
3. Run it from the **Plugins** menu.

## Using it

- If notes are selected, only those notes are changed. If nothing is selected, the whole score is changed.
- Undo (Ctrl+Z) removes the colours and shapes again in one step.
- *do* is taken from the key signature, and the key is read at every note, so key changes are followed. Minor keys are treated as their relative major, so their tonic is *la*.
- A score without a key signature is treated as C major.
- Enharmonic notes share a colour, e.g. *di* and *ra*.
- Chromatic notes take the shape of the scale degree they're written on, e.g. *fi* has the same shape as *fa*, and only the colour differs.
- If you only want the colours, comment out the `note.headScheme` line in `shape_note_colours.qml`. Notes that already have Aikin shapes will keep them.
- Grace notes are changed too. Stems, accidentals and the rest of the score stay black.

## Making a web page from the score

MuseScore can only store sRGB colours. To add the more vivid Display P3 colours that the keyboard uses on screens that support them:

1. Export the coloured score with **File → Export**, choosing **SVG**. MuseScore writes one file per page.
2. Combine the pages with [`musescore_to_html.py`](../python/musescore_to_html.py):

   ```
   python3 musescore_to_html.py hymn-1.svg hymn-2.svg -o hymn.html
   ```

The script recognises notes by the plugin's current colours. If the score was coloured with an older version of the plugin, run the current version on it before exporting.

## Known limitations

- The shapes are set on each note, not on the staff, so run the plugin again after adding notes.
- Transposing instruments (e.g. B♭ clarinet) haven't been fully tested. It's worth checking with Concert Pitch both on and off.
- If you change a key signature after colouring, run the plugin again to update the colours.
