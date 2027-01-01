# The CACCHT Samaritan Pentateuch dataset

<img src="images/caccht-logo.png" alt="CACCHT logo" height="200">

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.7734632.svg)](https://doi.org/10.5281/zenodo.7734632) [![License: CC BY-NC 4.0](https://img.shields.io/badge/License-CC_BY--NC_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc/4.0/)

This is the [Text-Fabric](https://github.com/annotation/text-fabric) representation of the Samaritan Pentateuch.
The dataset is work in progress, and so far, we have added a number of word features, which you find in the tf folder. The [feature documentation](https://github.com/DT-UCPH/sp/blob/main/docs/README.md) can be found in the docs folder. They are similar to those of the Biblia Hebraica Stuttgartensia Amstelodamensis (BHSA), so we refer to the [BHSA feature documentation](https://etcbc.github.io/bhsa/) for more explanation of the features.
Apart from word level annotations, the dataset contains phrase (atom) boundaries, clause (atom) boundaries, and phrase features, such as phrase type and phrase function.

### Publications

For an introduction to the dataset and its features, see these papers:

Naaijer, M., Højgaard, C. C., Schorch, S., & Ehrensvärd, M. (2024). Text-Fabric Dataset of the Samaritan Pentateuch. Research Data Journal for the Humanities and Social Sciences, 9(1), 1-13. https://doi.org/10.1163/24523666-bja10051

Cantanhêde, S. d. O., Naaijer, M., Højgaard, C. C., & Glanz, O. (2026). Identifying Phrase Boundaries in the Samaritan Pentateuch with Machine Learning. Religions, 17(2), 192. https://doi.org/10.3390/rel17020192

### Use of the dataset

You can use the dataset freely for research and education. If you do so, please refer to the papers. Also refer to the dataset in the following way:

Christian Canu Højgaard, Martijn Naaijer, & Stefan Schorch. (2023).
Text-Fabric Dataset of the Samaritan Pentateuch. Zenodo.
https://doi.org/10.5281/zenodo.7734632

You can also refer to specific versions of the dataset.

The dataset is licensed under the [Creative Commons Attribution-NonCommercial 4.0 International License (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/). See [LICENSE](LICENSE) for the full text.
 
### The CACCHT project: Creating Annotated Corpora of Classical Hebrew Text

This dataset is developed as part of the [CACCHT project](https://github.com/CACCHT), which is a collaboration of Christian Canu Højgaard, Martijn Naaijer, Martin Ehrensvärd, Robert Rezetko, Oliver Glanz, and Willem van Peursen. The goal of CACCHT is to prepare and publish ancient Semitic texts digitally that can be used for research.

### Text

The text was provided by the Samaritanus-project based at Martin-Luther-Universität Halle-Wittenberg, directed by Stefan Schorch, and is based on a transcription MS Dublin Chester Beatty Library 751 (Gen 1-Deut 32:36) + MS Garizim 1 (Deut 32:36b-34), cf. Stefan Schorch (ed.), The Samaritan Pentateuch: A critical editio maior. Berlin: de Gruyter, 2018-.

We have made a small change in the original verse division. Instead of assigning the additions after Genesis 30:36 to the verse numbers 36a, 36b, and 36 c, we group these under verse 36.

### Variants from the Tal & Florentin edition

From version 7.5.0, the dataset contains the readings of Moshe Florentin and Abraham Tal, *The Samaritan Pentateuch: An English Translation with a Parallel Annotated Hebrew Text* (Open Book Publishers, 2024, https://doi.org/10.11647/OBP.0415, licensed [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)), wherever its Hebrew text differs from ours. T&F print MS Nablus 6 (1204 CE), with gaps filled from other manuscripts. Our text is not changed: the T&F readings are annotations on the words, in the features [`var_ft_utf8`](docs/var_ft_utf8.md), [`var_ft`](docs/var_ft.md), [`var_ft_type`](docs/var_ft_type.md) and [`var_ft_span`](docs/var_ft_span.md), and different verse numbers are in [`verse_ft`](docs/verse_ft.md). There are 1,074 differences in 927 verses; most are plene/defective spellings. Example search for all words where T&F have an extra conjunction or lack one:

```
word var_ft_type=conjunction_waw
```

The comparison scripts are in [scripts/tal_florentin](scripts/tal_florentin).

### Samaritan reading tradition

The Samaritan reading-tradition transcription is from Ze'ev Ben-Hayyim, *The Literary and Oral Tradition of Hebrew and Aramaic amongst the Samaritans, Vol. IV: The Words of the Pentateuch* (Jerusalem: The Academy of the Hebrew Language, 1977), used with the permission of the Academy of the Hebrew Language.

<div dir="rtl" lang="he">

עברית: התעתיק של מסורת הקריאה השומרונית לקוח מתוך: זאב בן־חיים, עברית וארמית נוסח שומרון, כרך ד: מלי תורה (ירושלים: האקדמיה ללשון העברית, תשל"ז), ומובא ברשות האקדמיה ללשון העברית.

</div>

## Get started

This data can be processed by Text-Fabric.

Text-Fabric will automatically download the SP data.

After installing Text-Fabric, you can start the Text-Fabric browser by this command

```tf DT-UCPH/sp```

Alternatively, you can work in a Jupyter notebook and say

```from tf.app import use
A = use('DT-UCPH/sp')
```


In both cases the data is downloaded and ends up in your home directory, under text-fabric-data.

For a general tutorial to working with Text-Fabric in a Jupyter notebook, we recommend [start](https://nbviewer.jupyter.org/github/etcbc/bhsa/blob/master/tutorial/start.ipynb)
and
[search](https://nbviewer.jupyter.org/github/etcbc/bhsa/blob/master/tutorial/search.ipynb), both of which use the BHSA database of the Hebrew Bible.

## Versions

This repo is work in progress. Before version 2.0, the dataset consisted of the text of Genesis. In 3.0 all morphemes have been added for the entire Samaritan Pentateuch. In 4.0 phrase atom boundaries have been added for the entire text.

Version
- 0.1 November 2022 First data of the book of Genesis.
- 1.0 December 2022.
- 2.0 February 2023 Addition of g_cons_raw of Exodus-Deuteronomy.
- 3.0 June 2023 Addition of all morphemes of Genesis-Deuteronomy.
- 4.0 May 2025 addition of phrase atoms by Saulo de Oliveira Cantanhêde.
- 5.0.1 October 2025 addition of phrases.
- 6.0.0 February 2026 addition of clause atoms.
- 7.0.0 April 2026 addition of clauses.
- 7.1.0 July 2026 addition of phrase types.
- 7.2.0 September 2026 addition of phrase functions.
- 7.2.12 October 2026 addition of phonetic transcription, addition of verbal stem (only Genesis)
- 7.3.0 October 2026 text correction in Exodus 19:24 (K corrected to LK), addition of missing g_lex of H in Genesis 17:13.
- 7.4.0 November 2026 corrections in Genesis following Schorch, *Die Vokale des Gesetzes* I (2004): verbal stem, lexeme, part of speech, person/gender/number, and consistency of ETCBC_parsing with g_vbs (see scripts/make_7_4_0.py). The new feature grammar_note gives, for every changed word, the page in Schorch where the reason for the change is found.
- 7.4.1 November 2026 phono_transcr: 429 of the 1,099 unreadable glyphs (U+FFFD) from the decoding of the Ben-Hayyim scan filled in from identical words elsewhere (see scripts/make_7_4_1.py). The other 670 are listed with their place in the scan in review/phono_fffd_7.4.1.tsv.
- 7.5.0 November 2026 addition of the readings of Florentin and Tal (2024) where they differ from our text: var_ft_utf8, var_ft, var_ft_type, var_ft_span and verse_ft (see scripts/make_7_5_0.py).
- 7.5.1 December 2026 phono_transcr: decoding errors corrected against the printed page of Ben-Hayyim (see scripts/make_7_5_1.py).
- 7.5.2 January 2027 phono_transcr: the 670 glyphs that were still unreadable in 7.4.1 read by eye in the scan (column 'reading' of review/phono_fffd_7.4.1.tsv) and filled in. Only the second L>MR in Genesis 48:20, which is not in the print, keeps U+FFFD. In addition, 217 words corrected after a check in the scan, mostly a spurious ē before š and the division between article and noun (review/phono_corrections_7.5.2.tsv). Other errors noticed in neighbouring words are listed in review/phono_fffd_7.4.1_side.tsv (see scripts/make_7_5_2.py).

### Features
Currently, the following features exist for all books.
- book
- chapter
- verse
- g_cons
- lex
- phono_transcr
- gloss
- sp
- g_vbs
- g_pfm
- g_lex
- g_vbe
- g_nme
- g_uvf
- g_prs
- vt
- ps
- nu
- gn
- prs_ps
- prs_nu
- prs_gn
- language
- trailer
- typ
- function

### Textual issues
Some annotations are dubious due to idiosyncrasies in the SP manuscript used for this project. The issues are documented in the folder textual_issues.
