# shape-notes
Software associated with coloured shape notes for music. The shape notes use the popular Aikin convention to show tonic solfa. Colours are based on the circle of fifths and are optimised for colour blindness.

The colours are defined in [OKLCH](https://www.w3.org/TR/css-color-4/#ok-lab), a perceptual colour space that browsers support natively. The 12 hues are 30° apart, starting from a red at 24° (*la*). Lightness follows a sine wave around the hue circle, peaking at yellow-green and lowest at violet. Each note is as vivid as the screen's colour range allows, up to a limit: its chroma (how vivid it is) is never more than 0.10 above that of the least vivid note. Screens that support Display P3 get a more vivid set of colours from the same rule. The background is perceptual middle grey. The hues, lightness and background are explained in [issue #2](https://github.com/speechchemistry/shape-notes/issues/2#issuecomment-6709456574), and the chroma rule and full values are in [issue #11](https://github.com/speechchemistry/shape-notes/issues/11#issuecomment-8278124290). Browsers without OKLCH support get the equivalent sRGB hex colours.

For now I've made the Wicki–Hayden multi-touch keyboard available at [https://speechchemistry.github.io/shape-notes/major_notes_with_touch_online.html](https://speechchemistry.github.io/shape-notes/major_notes_with_touch_online.html) .

## Options

Settings go in the page address rather than on screen, so they stay out of the way (and out of reach of curious fingers). Add them after a `?`, joined with `&`.

| Option | Values | Default | Effect |
|---|---|---|---|
| `start` | A note name such as `C3`, `D3`, `Eb3`, `Fs2` | `C3` | Pitch of the bottom-left *do* hexagon. Middle C is `C4`. Write sharps with `s` (`Fs2`), because `#` has a special meaning in web addresses. Unrecognised values fall back to `C3`. |
| `layout` | `diatonic`, `pentatonic`, `chromatic` | `diatonic` | Which notes have keys. `diatonic` has the seven notes *do* to *ti*. `pentatonic` leaves out *fa* and *ti*. `chromatic` has all 12 notes, with a wider keyboard; each in-between key shows both spellings (e.g. *di* and *ra*). Unrecognised values fall back to `diatonic`. |
| `sustain` | `on` | off | Off: a note sounds only while it's being touched. On: like a piano's sustain pedal, each note rings for about 4 seconds after it's played. |

Examples:

- [Start on D3](https://speechchemistry.github.io/shape-notes/major_notes_with_touch_online.html?start=D3)
- [Pentatonic](https://speechchemistry.github.io/shape-notes/major_notes_with_touch_online.html?layout=pentatonic)
- [Chromatic](https://speechchemistry.github.io/shape-notes/major_notes_with_touch_online.html?layout=chromatic)
- [Start on G2 with sustain](https://speechchemistry.github.io/shape-notes/major_notes_with_touch_online.html?start=G2&sustain=on)

## Colouring scores

The same colours can be added to sheet music:

- [`musescore-plugin/`](musescore-plugin/): a MuseScore 4 plugin that colours notes by tonic sol-fa and gives them Aikin shape noteheads, relative to the key signature.
- [`python/colour_notes_using_music21.py`](python/colour_notes_using_music21.py): a [music21](https://web.mit.edu/music21/) script that colours the notes of a MIDI or MusicXML file and saves the result as MusicXML.
- [`python/musescore_to_html.py`](python/musescore_to_html.py): turns a coloured score's SVG page exports from MuseScore into one HTML page, on the keyboard's grey background. It keeps the score's sRGB colours and adds the more vivid Display P3 colours for screens that support them. Needs only the Python standard library.

### Running the Python scripts

Colour a MIDI or MusicXML file with music21 (install it first with `pip install music21 pandas`):

```
python3 python/colour_notes_using_music21.py hymn.mid hymn_coloured.musicxml
```

Turn a coloured score into a web page: in MuseScore, use **File → Export** and choose **SVG**, which writes one file per page. Then combine the pages:

```
python3 python/musescore_to_html.py hymn-1.svg hymn-2.svg -o hymn.html
```

## Licence

The work relies on the shapes defined in Musescore, and makes use of the WebAudioFontPlayer.js . This is why the license is GPL.
