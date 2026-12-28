# Shape Note Colours: MuseScore plugin

Colours the noteheads in a MuseScore score by tonic sol-fa, using the same colours as the [multi-touch keyboard](../major_notes_with_touch_online.html). It's written for MuseScore 4.

## Installing

1. Copy `shape_note_colours.qml` into your MuseScore plugins folder. To find the folder, look in MuseScore under **Edit → Preferences → General → Folders → Plugins**.
2. Restart MuseScore, open **Plugins → Manage plugins**, and enable **Shape Note Colours**.
3. Run it from the **Plugins** menu.

## Using it

- If notes are selected, only those notes are coloured. If nothing is selected, the whole score is coloured.
- Undo (Ctrl+Z) removes the colours again in one step.
- *do* is taken from the key signature, and the key is read at every note, so key changes are followed. Minor keys are treated as their relative major, so their tonic is *la*.
- A score without a key signature is treated as C major.
- Enharmonic notes share a colour, e.g. *di* and *ra*.
- Grace notes are coloured too. Stems, accidentals and the rest of the score stay black.

## Known limitations

- Transposing instruments (e.g. B♭ clarinet) haven't been fully tested. It's worth checking with Concert Pitch both on and off.
- If you change a key signature after colouring, run the plugin again to update the colours.
