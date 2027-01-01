"""
Make data version 7.5.2 from 7.5.1: fill in the manual readings of phono_transcr.

In 7.4.1, 670 words of phono_transcr had a glyph that the decoder of the Ben-Hayyim scan could not
read (U+FFFD). They were read by eye in the scan after 7.5.0 had been made from 7.4.1, so 7.5.0 and
7.5.1 do not have these readings. This version adds them.

Input: the column 'reading' of review/phono_fffd_7.4.1.tsv (node numbers are the same in 7.4.1 and
7.5.1). Three of the 670 words (Gen 48:20 יברך, Lev 9:18 ה, Num 13:19 ישׁב) were already read for
7.5.1, with the same result.

Gen 48:20 לאמר after ישׂראל (2 word nodes) keeps U+FFFD: the print has no reading for it, see
scripts/make_7_5_1.py. Other errors noticed in neighbouring words are listed in
review/phono_fffd_7.4.1_side.tsv; only some of them are corrected here.

After that, the corrections in review/phono_corrections_7.5.2.tsv are applied. They come from a second
check in the scan of the readings with medium or low confidence and of the words around them, and from
a check of all words with a spurious ē before š inside the word (mūēši for mūši). The column 'note' gives the reason; it also says where the print itself has a misprint or is garbled.

Slots, nodes and all other features do not change.
"""
import csv
import os

from tf.fabric import Fabric

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TF_FOLDER = os.path.join(ROOT_DIR, 'tf')
REVIEW_FILE = os.path.join(ROOT_DIR, 'review', 'phono_fffd_7.4.1.tsv')
CORRECTIONS = os.path.join(ROOT_DIR, 'review', 'phono_corrections_7.5.2.tsv')
OLD_VERSION = '7.5.1'
NEW_VERSION = '7.5.2'

# Already read for 7.5.1; the reading must be the same there.
READ_IN_7_5_1 = {433316, 464083, 484860}
# Gen 48:20, second לאמר: no reading in the print.
NO_READING = {433318, 433319}

SKIP_META = {'dateWritten', 'writtenBy'}
FFFD = '�'


def read_metadata(path):
    """Read the @-header of a .tf file, without the fields that Text-Fabric writes itself."""
    meta = {}
    with open(path, encoding='utf8') as f:
        for line in f:
            if not line.startswith('@'):
                break
            key, _, value = line[1:].rstrip('\n').partition('=')
            if key in {'node', 'edge', 'config'} or key in SKIP_META:
                continue
            meta[key] = value
    meta['version'] = NEW_VERSION
    return meta


def read_manual_readings():
    """Return {word node: (value with U+FFFD, reading)}."""
    readings = {}
    with open(REVIEW_FILE, encoding='utf8', newline='') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            w, old, reading = int(row['node']), row['phono_transcr'], row['reading']
            assert w not in readings, w
            assert FFFD in old, (w, old)
            assert reading and reading == reading.strip() and FFFD not in reading, (w, reading)
            readings[w] = (old, reading)
    return readings


def read_corrections():
    """Return {word node: (old value, new value)}."""
    corrections = {}
    with open(CORRECTIONS, encoding='utf8', newline='') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            w, old, new = int(row['node']), row['old'], row['new']
            assert w not in corrections, w
            assert new and new == new.strip() and FFFD not in new and new != old, (w, old, new)
            corrections[w] = (old, new)
    return corrections


if __name__ == '__main__':
    old_location = os.path.join(TF_FOLDER, OLD_VERSION)
    feature_names = sorted(f[:-3] for f in os.listdir(old_location) if f.endswith('.tf') and f != '.tf')
    data_features = [f for f in feature_names if f not in {'otype', 'oslots', 'otext'}]

    TF = Fabric(locations=old_location, silent='deep')
    api = TF.load(' '.join(data_features), silent='deep')
    F, E = api.F, api.E

    node_features = {'otype': {n: F.otype.v(n) for n in range(1, F.otype.maxNode + 1)}}
    for feat in data_features:
        node_features[feat] = dict(getattr(F, feat).items())
    oslots = {n: set(E.oslots.s(n)) for n in range(F.otype.maxSlot + 1, F.otype.maxNode + 1)}

    phono = node_features['phono_transcr']
    readings = read_manual_readings()
    assert len(readings) == 670, len(readings)
    changed = 0
    for w, (old, reading) in readings.items():
        assert F.otype.v(w) == 'word', w
        if w in READ_IN_7_5_1:
            assert phono[w] == reading, (w, phono[w], reading)
            continue
        assert phono[w] == old, (w, phono[w], old)
        phono[w] = reading
        changed += 1

    assert changed == 667, changed
    corrections = read_corrections()
    assert len(corrections) == 217, len(corrections)
    for w, (old, new) in corrections.items():
        assert F.otype.v(w) == 'word', w
        assert phono.get(w, '') == old, (w, phono.get(w), old)
        phono[w] = new

    remaining = {w for w, v in phono.items() if FFFD in (v or '')}
    assert remaining == NO_READING, remaining
    print(f'{changed} words filled in, {len(corrections)} words corrected, {len(remaining)} words with U+FFFD left')

    meta_data = {f: read_metadata(os.path.join(old_location, f'{f}.tf')) for f in feature_names}

    TF.save(
        nodeFeatures=node_features,
        edgeFeatures={'oslots': oslots},
        metaData=meta_data,
        location=TF_FOLDER,
        module=NEW_VERSION,
    )
