"""
Make data version 7.5.1 from 7.5.0: correct decoding errors in phono_transcr.

phono_transcr comes from a decoding of the scan of Ben-Hayyim's vocalised transcription of the
Samaritan Pentateuch (Literary and Oral Tradition IV). The decoder misread some glyphs; the most
frequent error is a spurious ē next to š (ēšēmå for šēmå, tēšēši for tēšši), the next a doubled ē
(ēēšår for ēšår). Others are n for t,
u for n, i for l, a single letter for a double one, and ā̊ for ā.

Input: scripts/print_corrections/phono_print_corrections.tsv. Each row is one graphic word with its
word nodes, their values in 7.5.0 (old_phono) and the corrected values (new_phono), both
comma-separated in node order. Every reading was checked against the printed page (column page).
Where a word has several nodes, a prefix keeps its value, except that the article takes the
doubled consonant, as everywhere else in the data (aš + šabbēləm).

Two readings depart from a plain copy of the print:
- Gen 41:24 השׁבלים (first one): the print has ašsabbēləm, a misprint; the same verse later prints
  aššabbēləm. Corrected to aššabbēləm.
- Gen 48:20 לאמר after ישׂראל: the SP has לאמר twice, the print reads only the first. The second
  has no printed reading, so both its nodes get U+FFFD.

Slots, nodes and all other features do not change.
"""
import csv
import os

from tf.fabric import Fabric

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TF_FOLDER = os.path.join(ROOT_DIR, 'tf')
CORRECTIONS = os.path.join(ROOT_DIR, 'scripts', 'print_corrections', 'phono_print_corrections.tsv')
OLD_VERSION = '7.5.0'
NEW_VERSION = '7.5.1'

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


def read_corrections():
    """Return {word node: (old value, new value)}."""
    corrections = {}
    with open(CORRECTIONS, encoding='utf8', newline='') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            nodes = [int(n) for n in row['nodes'].split(',')]
            old = row['old_phono'].split(',')
            new = row['new_phono'].split(',')
            assert len(nodes) == len(old) == len(new), row
            for n, o, v in zip(nodes, old, new):
                assert n not in corrections, n
                corrections[n] = (o, v)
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
    fffd_before = sum(FFFD in (v or '') for v in phono.values())
    corrections = read_corrections()
    changed = 0
    for w, (old, new) in corrections.items():
        assert F.otype.v(w) == 'word', w
        assert phono.get(w, '') == old, (w, phono.get(w), old)
        if new != old:
            phono[w] = new
            changed += 1
    fffd_after = sum(FFFD in (v or '') for v in phono.values())

    # Counts measured on 7.5.0: 215 graphic words, 289 word nodes, of which 219 change.
    # U+FFFD: 3 words read (Gen 48:20 יברך, Lev 9:18 ה, Num 13:19 ישׁב), 2 nodes set (Gen 48:20 לאמר).
    assert len(corrections) == 289, len(corrections)
    assert changed == 219, changed
    assert fffd_before == 670 and fffd_after == 669, (fffd_before, fffd_after)
    print(f'{changed} word nodes corrected, {fffd_after} words with U+FFFD')

    meta_data = {f: read_metadata(os.path.join(old_location, f'{f}.tf')) for f in feature_names}

    TF.save(
        nodeFeatures=node_features,
        edgeFeatures={'oslots': oslots},
        metaData=meta_data,
        location=TF_FOLDER,
        module=NEW_VERSION,
    )
