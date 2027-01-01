import os
import re
import pytest
import collections

from tf.fabric import Fabric

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TF_FOLDER = 'tf'
latest_data_folder = sorted(os.listdir(os.path.join(ROOT_DIR, TF_FOLDER)), key=lambda v: tuple(int(p) for p in v.split('.')))[-1]

TF = Fabric(locations=os.path.join(ROOT_DIR, TF_FOLDER, latest_data_folder))
api = TF.load('''
    otype g_cons_raw g_cons g_cons_utf8 lex gloss language g_pfm g_vbs g_lex g_vbe g_nme g_uvf g_prs sp vt vs ps nu gn prs_nu prs_ps prs_gn trailer ETCBC_parsing typ function mt_feat grammar_note phono_transcr
''')
api.loadLog()
api.makeAvailableIn(globals())

F, L, T = api.F, api.L, api.T

EXPECTED_PHRASE_TYPE = ['VP', 'PP', 'CP', 'NP', 'PrNP', 'NegP', 'AdvP', 'PPrP', 'InjP', 'AdjP', 'InrP', 'IPrP', 'DPrP']

EXPECTED_PHRASE_FUNCTION = ['Pred', 'Conj', 'Subj', 'Cmpl', 'Objc', 'PreC', 'Adju', 'Rela', 'Nega', 'PreO', 'Time', 'Modi',
                            'Loca', 'Intj', 'Voct', 'Ques', 'Frnt', 'PreS', 'NCop', 'IntS', 'PrAd', 'Supp', 'PtcO', 'Exst',
                            'NCoS', 'ModS', 'EPPr', 'ExsS', 'PrcS']

#Auxilary functions to reconstruct g_cons and lex from the feature ETCBC_parsing:
def reconstruct_g_cons(w):
    w = re.sub(r'\(.','', w) #Remove bracket
    w = re.sub(r'&', '', w) #Remove matres lectionis
    w = re.sub(r'[\/\[\+\!\]\=\:\~a-z]','',w) #Remove special signs
    return w

def reconstruct_lex(w):
    w = re.sub(r'\(','', w) #Remove bracket
    w = re.sub(r'&.', '', w) #Remove matres lectionis
    w = re.sub(r'!?[A-Z\>\<]*=?=?!','', w) #Remove verbal prefixes and possible disambiguation of prefixes
    w = re.sub(r'\]?[A-Z]*\]', '', w) #Remove verbal stem
    w = re.sub(r'\[/[A-Z\>\<]*','[', w) #Remove nominal ending from participle and infinitive
    w = re.sub(r'\[[A-Z\>\<]*=?=?','[', w) #Remove verbal endings
    w = re.sub(r'/[A-Z\>\<]*=?=?','/', w) #Remove nominal endings
    w = re.sub(r'\+[A-Z\>\<]*=?=?','',w) #Remove pronominal suffixes
    w = re.sub(r'\~[A-Z\>\<]*','',w) #Remove univalent final
    w = re.sub(r':?[a-z]', '', w) #Remove state and verbal stem
    return w

#PHRASE-ATOM AND PHRASE LEVEL TESTS
def test_all_words_occur_in_one_phrase():
    assert all([len(L.u(w, 'phrase')) == 1 for w in F.otype.s('word')])

def test_all_words_occur_in_one_phrase_atom():
    assert all([len(L.u(w, 'phrase_atom')) == 1 for w in F.otype.s('word')])

def test_last_word_of_verse_is_last_word_of_phrase_atom():
    final_words_of_verses = [L.d(ve, 'word')[-1] for ve in F.otype.s('verse')]
    final_words_of_phrase_atoms = [L.d(pa, 'word')[-1] for pa in F.otype.s('phrase_atom')]
    assert all([node in final_words_of_phrase_atoms for node in final_words_of_verses])

def test_last_word_of_verse_is_last_word_of_phrase():
    final_words_of_verses = [L.d(ve, 'word')[-1] for ve in F.otype.s('verse')]
    final_words_of_phrases = [L.d(pa, 'word')[-1] for pa in F.otype.s('phrase')]
    assert all([node in final_words_of_phrases for node in final_words_of_verses])

def test_last_word_of_phrase_is_last_word_of_phrase_atom():
    final_words_of_phrases = [L.d(ph, 'word')[-1] for ph in F.otype.s('phrase')]
    final_words_of_phrase_atoms = [L.d(pa, 'word')[-1] for pa in F.otype.s('phrase_atom')]
    all([node in final_words_of_phrase_atoms for node in final_words_of_phrases])

def test_every_phrase_atom_nested_to_exactly_one_phrase():
    assert all([len(L.u(pa, 'phrase')) == 1 for pa in F.otype.s('phrase_atom')])

def test_every_phrase_has_words():
    assert all(L.d(p, 'word') for p in F.otype.s('phrase'))

def test_every_phrase_atom_has_words():
    assert all(L.d(pa, 'word') for pa in F.otype.s('phrase_atom'))

def test_phrase_atoms_are_in_word_order():
    phatoms = F.otype.s('phrase_atom')
    starts = [L.d(pa, 'word')[0] for pa in phatoms]
    assert starts == sorted(starts)

def test_phrases_are_in_word_order():
    phrases = F.otype.s('phrase')
    starts = [L.d(p, 'word')[0] for p in phrases]
    assert starts == sorted(starts)

def test_all_phrases_have_typ():
    assert all(F.typ.v(p) for p in F.otype.s('phrase'))

def test_phrase_typ_have_valid_values():
    assert all(F.typ.v(p) in EXPECTED_PHRASE_TYPE for p in F.otype.s('phrase'))

def test_all_phrases_have_function():
    assert all(F.function.v(p) for p in F.otype.s('phrase'))

def test_phrase_function_have_valid_values():
    assert all(F.function.v(p) in EXPECTED_PHRASE_FUNCTION for p in F.otype.s('phrase'))

#CLAUSE-ATOM LEVEL TESTS
def test_all_words_occur_in_one_clause_atom():
    assert all([len(L.u(w, 'clause_atom')) == 1 for w in F.otype.s('word')])

def test_last_word_of_clause_atom_is_last_word_of_phrase_atom():
    final_words_of_clause_atoms = [L.d(ph, 'word')[-1] for ph in F.otype.s('clause_atom')]
    final_words_of_phrase_atoms = [L.d(pa, 'word')[-1] for pa in F.otype.s('phrase_atom')]
    all([node in final_words_of_phrase_atoms for node in final_words_of_clause_atoms])

def test_every_clause_atom_nested_to_exactly_one_clause():
    assert all([len(L.u(ca, 'clause')) == 1 for ca in F.otype.s('clause_atom')])

def test_every_clause_atom_has_words():
    assert all(L.d(ca, 'word') for ca in F.otype.s('clause_atom'))

def test_clause_atoms_are_in_word_order():
    clatoms = F.otype.s('clause_atom')
    starts = [L.d(ca, 'word')[0] for ca in clatoms]
    assert starts == sorted(starts)

#CLAUSE LEVEL TESTS
def test_all_words_occur_in_one_clause():
    assert all([len(L.u(w, 'clause')) == 1 for w in F.otype.s('word')])

def test_last_word_of_clause_is_last_word_of_clause_atom():
    final_words_of_clauses = [L.d(ve, 'word')[-1] for ve in F.otype.s('clause')]
    final_words_of_clause_atoms = [L.d(pa, 'word')[-1] for pa in F.otype.s('clause_atom')]
    assert all([node in final_words_of_clause_atoms for node in final_words_of_clauses])

def test_last_word_of_clause_is_last_word_of_phrase_atom():
    final_words_of_clauses = [L.d(ve, 'word')[-1] for ve in F.otype.s('clause')]
    final_words_of_phrase_atoms = [L.d(pa, 'word')[-1] for pa in F.otype.s('phrase_atom')]
    all([node in final_words_of_phrase_atoms for node in final_words_of_clauses])

def test_every_clause_has_words():
    assert all(L.d(c, 'word') for c in F.otype.s('clause'))

def test_clauses_are_in_word_order():
    clauses = F.otype.s('clause')
    starts = [L.d(c, 'word')[0] for c in clauses]
    assert starts == sorted(starts)

#WORD LEVEL TESTS
def test_last_word_trailer():
    assert all({F.trailer.v(L.d(v, 'word')[-1]) == ' ' for v in F.otype.s('verse')})

def test_g_cons_raw_length():
    assert all({len(F.g_cons_raw.v(w)) == len(F.g_cons.v(w)) for w in F.otype.s('word')})

def test_g_cons_utf8_length():
    assert all({len(F.g_cons_utf8.v(w)) == len(F.g_cons.v(w)) for w in F.otype.s('word')})

def test_g_cons_raw_F():
    assert all({not 'F' in F.g_cons_raw.v(w) for w in F.otype.s('word')})

def test_g_cons_disambiguation():
    assert all({'F' in F.g_cons.v(w) for w in F.otype.s('word') if 'F' in F.lex.v(w)})

def test_lex_disambiguation():
    assert all({'F' in F.lex.v(w) for w in F.otype.s('word') if 'F' in F.g_cons.v(w)})

def test_allowed_sp():
    assert all({F.sp.v(w) in {'subs','prep','verb','conj','nmpr','art','adjv','nega','prps','advb','prde','intj','inrg','prin'} for w in F.otype.s('word')})

def test_each_lex_only_one_sp():
    lex_sp = collections.defaultdict(set)
    for w in F.otype.s('word'):
        lex_sp[F.lex.v(w)].add(F.sp.v(w))
    assert all({len(lex_sp[F.lex.v(w)]) == 1 for w in F.otype.s('word')})

def test_lexemes_verb_ending():
    assert all({F.lex.v(w)[-1] == '[' for w in F.otype.s('word') if F.sp.v(w) == 'verb'})

def test_lexemes_advb_conj_prep_pron_nega_inrg_intj_ending():
    assert all({F.lex.v(w)[-1] not in {'/','['} for w in F.otype.s('word') 
               if F.sp.v(w) in {'advb', 'conj', 'art', 'prep', 'prps', 'prde', 'prin', 'intj', 'nega', 'inrg'}})
    
def test_lexemes_subs_adjv_ending():
    assert all({F.lex.v(w)[-1] == '/' for w in F.otype.s('word') if F.sp.v(w) in {'subs', 'nmpr', 'adjv'}})

def test_glosses_content():
    assert all({F.gloss.v(w) != '' for w in F.otype.s('word')})

def test_glosses_consistency(): #Each lexeme may only have one gloss
    lex_gloss_dict = collections.defaultdict(set)
    for w in F.otype.s('word'):
        lex_gloss_dict[F.lex.v(w)].add(F.gloss.v(w))
    assert all({w for w in lex_gloss_dict if len(lex_gloss_dict[w]) > 1})

def test_language():
    assert all({F.language.v(w) in {'Hebrew','Aramaic'} for w in F.otype.s('word')})

def test_unexpected_preformative():
    assert all({not F.g_pfm.v(w) for w in F.otype.s('word') if F.sp.v(w) not in {'verb'}})

def test_allowed_preformative():
    assert all({F.g_pfm.v(w) in {'','!J!','!!','!T!','!>!','!M!','!N!','!H!'} for w in F.otype.s('word')})

def test_unexpected_verbal_stem_morpheme():
    assert all({not F.g_vbs.v(w) for w in F.otype.s('word') if F.sp.v(w) not in {'verb'}})

def test_allowed_verbal_stem_morphemes():
    assert all({F.g_vbs.v(w) in {'',']]',']H]',']N]',']T]',']HT]',']W]',']CT]',']HW]',']HCT]',']S]',']>]',']F]',']HF]',']Y]',']X]'} for w in F.otype.s('word')})

def test_expected_verbal_ending():
    assert all({F.g_vbe.v(w) for w in F.otype.s('word') if F.sp.v(w) in {'verb'}})

def test_unexpected_verbal_ending():
    assert all({not F.g_vbe.v(w) for w in F.otype.s('word') if F.sp.v(w) not in {'verb'}})

def test_allowed_verbal_ending():
    assert all({F.g_vbe.v(w) in {'','[','[W','[T','[TJ','[H','[TM','[TH','[WN','[NW','[NH','[J','[TN','[N','[JN'} for w in F.otype.s('word')})

def test_expected_nominal_ending():
    assert all({F.g_nme.v(w) for w in F.otype.s('word') if F.sp.v(w) in {'subs','nmpr', 'adjv'}})

def test_unexpected_nominal_ending():
    assert all({not F.g_nme.v(w) for w in F.otype.s('word') if F.sp.v(w) not in {'subs','nmpr', 'adjv','verb'}})

def test_allowed_nominal_ending():
    assert all({F.g_nme.v(w) in {'','/','/J','/JM','/T','/H','/WT','/TJ','/M','/TJM','/WTJ','/>T','/>TJ'} for w in F.otype.s('word')})

def test_uvf_H():
    assert all({F.sp.v(w) in {'advb', 'nmpr', 'subs'} for w in F.otype.s('word') if F.g_uvf.v(w) == '~H'})

def test_uvf_J():
    assert all({F.sp.v(w) in {'adjv','subs'} or F.vt.v(w) in {'inf','ptca','ptcp'} for w in F.otype.s('word') if F.g_uvf.v(w) == '~J'})

def test_uvf_N():
    assert all({F.sp.v(w) in {'verb','subs','intj','inrg'} and F.g_prs.v(w) for w in F.otype.s('word') if F.g_uvf.v(w) == '~N'})

def test_allowed_g_uvf():
    assert all({F.g_uvf.v(w) in {'','~J','~H','~N','~','~W','~>'} for w in F.otype.s('word')})

def test_unexpected_prs():
    assert all({not F.g_prs.v(w) for w in F.otype.s('word') if F.sp.v(w) not in {'subs','verb','prep','inrg','intj','adjv'}})

def test_allowed_g_prs():
    assert all({F.g_prs.v(w) in {'','+W','+K','+KM','+M','+H','+J','+HM','+NW','+','+HW','+NJ','+HN','+MW','+N','+KH','+KN','+NH'} for w in F.otype.s('word')})

def test_morphemes_combined():
    assert all({re.sub(r'[\]\[\!\/\+\~]','',f'{F.g_pfm.v(w)}{F.g_vbs.v(w)}{F.g_lex.v(w)}{F.g_vbe.v(w)}{F.g_nme.v(w)}{F.g_uvf.v(w)}{F.g_prs.v(w)}') == F.g_cons.v(w)
                for w in F.otype.s('word') if F.lex.v(w) not in {'absent'} and (F.g_pfm.v(w)!='?' and F.g_vbs.v(w)!='?' and 
			F.g_lex.v(w)!='?' and F.g_vbe.v(w)!='?' and F.g_nme.v(w)!='?' and F.g_uvf.v(w)!='?' and F.g_prs.v(w)!='?')})

def test_expected_verbal_stem():
    assert all({F.vs.v(w) in {'qal','nif','piel','pual','hit','hif','hof','hsht'} for w in F.sp.s('verb') if T.sectionFromNode(w)[0] == 'Genesis'})

def test_unexpected_verbal_stem():
    assert all({F.vs.v(w) == '' for w in F.otype.s('word') if F.sp.v(w) not in {'verb'}})

def test_allowed_verbal_stem():
    assert all({F.vs.v(w) in {'','qal','nif','piel','pual','hit','hif','hof','hsht'} for w in F.otype.s('word')})

def test_nifal_stem():
    assert all({F.vs.v(w) == 'nif' for w in F.sp.s('verb') if F.g_vbs.v(w) in {']N]'} and T.sectionFromNode(w)[0] == 'Genesis'})

def test_nifal_morphemes():
    assert all({F.g_vbs.v(w) in {']]',']N]'} for w in F.vs.s('nif')})

def test_nifal_imperatives_infinitives():
    assert all({F.g_pfm.v(w) in {'!!','!H!'} for w in F.vs.s('nif') if F.vt.v(w) in {'impv','inf'}})

def test_hifil_stem():
    assert all({F.vs.v(w) in {'hif','hof'} for w in F.sp.s('verb') if F.g_vbs.v(w) in {']H]'} and T.sectionFromNode(w)[0] == 'Genesis'})

def test_hifil_morphemes():
    assert all({F.g_vbs.v(w) in {']]',']H]',']W]',']HW]'} for w in F.sp.s('verb') if F.vs.v(w) in {'hif','hof'}})

def test_hitpael_stem():
    assert all({F.vs.v(w) == 'hit' for w in F.sp.s('verb') if F.g_vbs.v(w) in {']HT]',']T]',']Y]'} and T.sectionFromNode(w)[0] == 'Genesis'})

def test_hitpael_morphemes():
    assert all({F.g_vbs.v(w) in {']]',']HT]',']T]',']Y]'} for w in F.vs.s('hit')})

def test_M_preformative_participles():
    assert all({F.vs.v(w) in {'hif','hof','piel','pual','hit','hsht'} for w in F.sp.s('verb') if F.g_pfm.v(w) == '!M!' and T.sectionFromNode(w)[0] == 'Genesis'})

def test_unexpected_verbal_tense():
    assert all({F.vt.v(w) == 'NA' for w in F.otype.s('word') if F.sp.v(w) not in {'verb'}})

def test_expected_verbal_tense():
    assert all({F.vt.v(w) != 'NA' for w in F.otype.s('word') if F.sp.v(w) in {'verb'}})

def test_allowed_verbal_tense():
    assert all({F.vt.v(w) in {'NA','impf','perf','inf','ptca','impv','ptcp'} for w in F.otype.s('word')})

def test_perf_tense():
    assert all({F.vt.v(w) == 'perf' for w in F.sp.s('verb') if not F.g_pfm.v(w) and not F.g_nme.v(w)})

def test_perf_tense_morphemes():
     assert all({not F.g_pfm.v(w) and not F.g_nme.v(w) for w in F.sp.s('verb') if F.vt.v(w) == 'perf'})

def test_impf_tense():
    assert all({F.vt.v(w) in {'impf','wayq'} for w in F.sp.s('verb') if F.g_pfm.v(w) and F.g_pfm.v(w) not in {'!!','!H!'} and not F.g_nme.v(w)})

def test_impf_tense_morphemes():
    assert all({F.g_pfm.v(w) and not F.g_pfm.v(w) in {'!!','!H!'} and not F.g_nme.v(w) for w in F.sp.s('verb')
                     if F.vt.v(w) in {'impf','wayq'}})

def test_impv_tense():
    assert all({F.vt.v(w) == 'impv' for w in F.sp.s('verb') if F.g_pfm.v(w) in {'!!','!H!'} and not F.g_nme.v(w)
                and F.vt.v(w) not in {'absent','?'}})

def test_impv_tense_morphemes():
    assert all({F.g_pfm.v(w) in {'!!','!H!'} and not F.g_nme.v(w) for w in F.sp.s('verb') if F.vt.v(w) == 'impv'})

def test_infinitive_tense():
    assert all({F.vt.v(w) == 'inf' for w in F.sp.s('verb') if F.g_pfm.v(w) in {'!!','!H!'} and F.g_nme.v(w)})

def test_infinitive_tense_morphemes():
    assert all({F.g_pfm.v(w) in {'!!','!H!','!M!'} and F.g_nme.v(w) for w in F.sp.s('verb') if F.vt.v(w) =='inf'})

def test_participle_tense():
    assert all({F.vt.v(w) in {'inf','ptca','ptcp'} for w in F.sp.s('verb') if F.g_pfm.v(w) in {'','!M!'} and F.g_nme.v(w)})

def test_participle_tense_morphemes():
    assert all({F.g_pfm.v(w) in {'','!M!'} and F.g_nme.v(w) for w in F.sp.s('verb') if F.vt.v(w) in {'ptca','ptcp'}})

def test_active_participle_stem_morpheme():
    assert all({not F.vt.v(w) == 'ptca' for w in F.sp.s('verb') if F.g_vbs.v(w) == ']W]'})

def test_passive_participle_stem_morpheme():
    assert all({not F.vt.v(w) == 'ptcp' for w in F.sp.s('verb') if F.g_vbs.v(w) == ']N]'})

def test_expected_person():
    assert all({F.ps.v(w) in {'p1','p2','p3','unknown'} for w in F.otype.s('word') if F.sp.v(w) in {'verb','prps'}})

def test_unexpected_person():
    assert all({F.ps.v(w) == 'NA' for w in F.otype.s('word') if F.sp.v(w) not in {'verb','prps'}})

def test_first_person():
    assert all({F.g_pfm.v(w) in {'','!>!','!N!'} and F.g_vbe.v(w) in {'[','[H','[NW','[TJ','[T'} for w in F.sp.s('verb') if F.ps.v(w) == 'p1'})

def test_second_person():
    assert all({F.g_pfm.v(w) in {'','!!','!H!','!T!'} and F.g_vbe.v(w) in {'[','[H','[J','[JN','[N','[NH','[T','[TH','[TJ',            '[TM','[TN','[W','[WN'} for w in F.sp.s('verb') if F.ps.v(w) == 'p2'})

def test_third_person():
    assert all({F.g_pfm.v(w) in {'','!J!','!T!'} and F.g_vbe.v(w) in {'[','[H','[HN','[N','[NH','[T','[TH','[W','[WN'} for w in F.sp.s('verb') if F.ps.v(w) == 'p3'})

def test_unknown_person():
    assert all({F.g_pfm.v(w) in {'','!!','!H!','!M!'} and F.g_vbe.v(w) in {'['} and F.g_nme.v(w) in {'/','/H','/J','/JM','/T','/TJ','/WT','/WTJ'} for w in F.otype.s('word') if F.ps.v(w) == 'unknown'})

def test_allowed_sfx_person():
    assert all({F.prs_ps.v(w) in {'NA','p3','p2','p1'} for w in F.otype.s('word')})

def test_first_person_sfx():
    assert all({F.g_prs.v(w) in {'+','+J','+NJ','+NW','+W'} for w in F.otype.s('word') if F.prs_ps.v(w) == 'p1'})

def test_first_person_sfx_morphemes():
    assert all({F.prs_ps.v(w) == 'p1'} for w in F.otype.s('word') if F.g_prs.v(w) in {'+','+J','+NJ','+NW','+W'})

def test_second_person_sfx():
    assert all({F.g_prs.v(w) in {'+K','+KH','+KM','+KN'} for w in F.otype.s('word') if F.prs_ps.v(w) == 'p2'})

def test_second_person_sfx_morphemes():
    assert all({F.prs_ps.v(w) == 'p2'} for w in F.otype.s('word') if F.g_prs.v(w) in {'+K','+KH','+KM','+KN'})

def test_third_person_sfx():
    assert all({F.g_prs.v(w) in {'+H','+HM','+HN','+HW','+M','+MW','+N','+NH','+W'} for w in F.otype.s('word') if F.prs_ps.v(w) == 'p3'})

def test_third_person_sfx_morphemes():
    assert all({F.prs_ps.v(w) == 'p3' for w in F.otype.s('word') if F.g_prs.v(w) in {'+H','+HM','+HN','+HW','+M','+MW','+N','+NH'}})

def test_expected_number():
    assert all({F.nu.v(w) in {'sg','du','pl','unknown'} for w in F.otype.s('word') if F.sp.v(w) in {'subs','nmpr','adjv','verb','prps','prde','prin'}})

def test_unexpected_number():
    assert all({F.nu.v(w) == 'NA' for w in F.otype.s('word') if F.sp.v(w) not in {'subs','nmpr','adjv','verb','prps','prde','prin'}})

def test_singular_number():
    assert all({F.g_pfm.v(w) in {'','!!','!>!','!H!','!J!','!M!','!T!'} and F.g_vbe.v(w) in {'','[','[H','[J','[JN','[T','[TH','[TJ'} and F.g_nme.v(w) in {'','/','/H','/J','/T'} for w in F.otype.s('word') if F.nu.v(w) == 'sg'})

def test_dual_number():
    assert all({not F.g_pfm.v(w) and not F.g_vbe.v(w) and F.g_nme.v(w) in {'/','/J','/JM','/TJ','/TJM'} 
         for w in F.otype.s('word') if F.nu.v(w) == 'du'})

def test_plural_number():
    assert all({F.g_pfm.v(w) in {'','!!','!H!','!J!','!M!','!N!','!T!'} and F.g_vbe.v(w) 
                    in {'','[','[H','[HN','[N','[NH','[NW','[T','[TM','[TN','[W','[WN'}
                     and F.g_nme.v(w) in {'','/','/>T','/>TJ','/J','/JM','/M','/T','/TJ','/WT','/WTJ'}
                     for w in F.otype.s('word') if F.nu.v(w) == 'pl'})
 
def test_unknown_number():
    assert all({F.g_pfm.v(w) in {'','!!','!H!'} and F.g_vbe.v(w) in {'','['} and F.g_nme.v(w) in {'','/','/H','/T','/TJ','/WT'}
                for w in F.otype.s('word') if F.nu.v(w) == 'unknown'})

def test_singular_number_sfx():
    assert all({F.g_prs.v(w) in {'+','+H','+HW','+J','+K','+KH','+NJ','+W'} for w in F.otype.s('word') 
                if F.prs_nu.v(w) == 'sg'})

def test_plural_number_sfx():
    assert all({F.g_prs.v(w) in {'+HM','+HN','+KM','+KN','+M','+MW','+N','+NH','+NW','+W'} for w in F.otype.s('word') 
                if F.prs_nu.v(w) == 'pl'})

def test_expected_gender():
    assert all({F.gn.v(w) in {'m','f','unknown'} for w in F.otype.s('word') if F.sp.v(w) in {'subs','nmpr','adjv','verb','prps','prde','prin'}})

def test_unexpected_gender():
    assert all({F.gn.v(w) == 'NA' for w in F.otype.s('word') if F.sp.v(w) 
                not in {'subs','nmpr','adjv','verb','prps','prde','prin'}})

def test_masculine_gender():
    assert all({F.g_pfm.v(w) in {'','!!','!J!','!T!','!M!','!H!'} and F.g_vbe.v(w) in {'','[','[W','[WN','[H','[T','[TH','[TM','[J'}
                 and F.g_nme.v(w) in {'','/','/H','/J','/JM','/M','/T','/TJ','/WT','/WTJ'} for w in F.otype.s('word') if F.gn.v(w) == 'm'})

def test_feminine_gender():
    assert all({F.g_pfm.v(w) in {'','!!','!H!','!J!','!T!','!M!'} and F.g_vbe.v(w) in {'','[','[H','[HN','[J','[JN','[N','[NH','[T','[TH','[TJ','[TN'}
                      and F.g_nme.v(w) in {'','/','/>T','/>TJ','/H','/J','/JM','/T','/TJ','/TJM','/WT','/WTJ'} for w in F.otype.s('word') if F.gn.v(w) == 'f'})

def test_unknown_gender():
    assert all({F.g_pfm.v(w) in {'','!!','!>!','!H!','!N!'} and F.g_vbe.v(w) in {'','[','[H','[NW','[T','[TJ','[W'}
                  and F.g_nme.v(w) in {'','/','/H','/J','/JM','/T','/TJ','/WT'} for w in F.otype.s('word') if F.gn.v(w) == 'unknown'})

def test_masculine_gender_sfx():
    assert all({F.g_prs.v(w) in {'+H','+HM','+HW','+K','+KH','+KM','+M','+MW','+W'} for w in F.otype.s('word') if F.prs_gn.v(w) == 'm'})

def test_feminine_gender_sfx():
    assert all({F.g_prs.v(w) in {'+H','+HN','+K','+KN','+N','+NH'} for w in F.otype.s('word') if F.prs_gn.v(w) == 'f'})

def test_etcbc_parsing_g_cons():
    assert all({reconstruct_g_cons(F.ETCBC_parsing.v(w)) == F.g_cons.v(w) for w in F.otype.s('word')})

def test_etcbc_parsing_lex():
    assert all({reconstruct_lex(F.ETCBC_parsing.v(w)) == F.lex.v(w) for w in F.otype.s('word')})

def test_exodus_19_24_lk():
    w = L.d(T.nodeFromSection(('Exodus', 19, 24)), 'word')[4]
    assert (F.g_cons.v(w), F.lex.v(w)) == ('LK', 'HLK[')

def test_etcbc_parsing_stem_formative():
    #The stem formative in ETCBC_parsing (e.g. ]] or ]H]) must agree with g_vbs
    def stem(w):
        m = re.search(r'\][^\[\]]*\]', F.ETCBC_parsing.v(w))
        return re.sub(r'\(.|&', '', m.group(0)) if m else ''
    assert all({stem(w) == (F.g_vbs.v(w) or '') for w in F.otype.s('word')})

def test_participles_person_unknown():
    assert all({F.ps.v(w) == 'unknown' for w in F.otype.s('word') if F.vt.v(w) in {'ptca', 'ptcp'}})

def test_active_participles_no_state_marker():
    assert all({not F.ETCBC_parsing.v(w).endswith(':a') for w in F.otype.s('word') if F.vt.v(w) == 'ptca'})

#Schorch, Die Vokale des Gesetzes I, Genesis (data version 7.4.0)
def word_in_verse(ref, g_cons, index=0):
    return [w for w in L.d(T.nodeFromSection(ref), 'word') if F.g_cons.v(w) == g_cons][index]

@pytest.mark.parametrize('ref, g_cons, index, features', [
    (('Genesis', 3, 16), '>RBH', 0, {'lex': 'RBH[', 'vs': 'piel', 'g_vbs': '', 'ETCBC_parsing': '!>!RBH['}),
    (('Genesis', 8, 10), 'JSP', 0, {'vs': 'qal', 'vt': 'perf', 'g_pfm': '', 'ETCBC_parsing': 'JSP['}),
    (('Genesis', 18, 3), 'T<BRW', 0, {'vs': 'piel'}),
    (('Genesis', 48, 2), 'JGD', 0, {'vs': 'hof'}),
    (('Genesis', 8, 8), 'QLW', 0, {'lex': 'QWL['}),
    (('Genesis', 17, 10), 'MWL', 0, {'lex': 'MWL[', 'ETCBC_parsing': '!!MWL[/'}),
    (('Genesis', 31, 30), 'NKSPT', 0, {'lex': 'NKSP[', 'vs': 'qal', 'g_vbs': ''}),
    (('Genesis', 31, 39), '>XVNH', 0, {'lex': 'XWV[', 'vs': 'hif'}),
    (('Genesis', 3, 9), '>JKH', 0, {'lex': '>JKH', 'g_prs': '', 'prs_ps': 'NA'}),
    (('Genesis', 14, 20), 'MGN', 0, {'lex': 'MGN/', 'sp': 'subs', 'vs': '', 'vt': 'NA'}),
    (('Genesis', 25, 8), '<MW', 0, {'lex': '<M/', 'sp': 'subs', 'prs_ps': 'p3'}),
    (('Genesis', 30, 3), 'BRKJ', 0, {'lex': 'BRK[', 'sp': 'verb', 'vs': 'piel', 'vt': 'inf', 'g_prs': '+J'}),
    (('Genesis', 49, 24), 'CM', 0, {'lex': 'CM/', 'sp': 'subs'}),
    (('Genesis', 30, 26), '>TK', 0, {'lex': '>T=='}),
    (('Genesis', 11, 31), '>TM', 0, {'lex': '>T'}),
    (('Genesis', 2, 23), '<YMJ', 0, {'nu': 'sg', 'g_nme': '/', 'g_prs': '+J'}),
    (('Genesis', 47, 19), '>DMTNW', 0, {'nu': 'pl'}),
    (('Genesis', 49, 25), 'BRKT', 0, {'nu': 'sg'}),
    (('Genesis', 44, 28), '>MR', 0, {'ps': 'p3', 'gn': 'm'}),
    (('Genesis', 33, 13), 'JD<', 0, {'ETCBC_parsing': '!J!(JD<['}),
])
def test_schorch_genesis_corrections(ref, g_cons, index, features):
    w = word_in_verse(ref, g_cons, index)
    assert {f: getattr(F, f).v(w) or '' for f in features} == features
    assert F.mt_feat.v(w) == ''
    # Gen 33:13 JD< is a parsing consistency fix without a reference to Schorch, so it has no note.
    assert bool(F.grammar_note.v(w)) == (ref != ('Genesis', 33, 13))

def test_grammar_note_only_in_genesis():
    assert {T.sectionFromNode(n)[0] for n, _ in F.grammar_note.items()} == {'Genesis'}

def test_grammar_note_cites_a_page():
    for n, note in F.grammar_note.items():
        assert re.search(r'Schorch 2004, pp?\. \d+', note), (n, note)

@pytest.mark.parametrize('ref, g_cons, index, start', [
    (('Genesis', 3, 16), '>RBH', 0, 'Schorch 2004, pp. 95-96:'),
    (('Genesis', 8, 10), 'JSP', 0, 'Schorch 2004, p. 108:'),
    (('Genesis', 32, 18), 'C>LK', 0, 'Schorch 2004, p. 164 (ad Gen 24:47):'),
    (('Genesis', 49, 26), 'GB<T', 0, 'Schorch 2004, pp. 239-240:'),
])
def test_grammar_note_page(ref, g_cons, index, start):
    assert F.grammar_note.v(word_in_verse(ref, g_cons, index)).startswith(start)

#Unreadable glyphs (U+FFFD) in phono_transcr (data version 7.4.1)
#U+FFFD marks a glyph in the Ben-Hayyim scan that the decoder could not read. 7.4.1 fills in 429 of
#the 1,099 words; the other 670 were read by eye (review/phono_fffd_7.4.1.tsv) and added in 7.5.2.
#The 2 that are left are the word nodes of the second L>MR in Gen 48:20, which the print does not have.
MAX_PHONO_FFFD = 2

def test_phono_transcr_fffd_does_not_increase():
    assert sum('\ufffd' in (F.phono_transcr.v(w) or '') for w in F.otype.s('word')) <= MAX_PHONO_FFFD

@pytest.mark.parametrize('ref, g_cons, index, phono', [
    (('Genesis', 4, 3), '>DMH', 0, ':dā̊må'),
    (('Genesis', 48, 17), '>PRJM', 0, 'ifrəm'),
    (('Leviticus', 25, 38), '>LHJM', 0, 'ēluwwəm'),
    (('Deuteronomy', 14, 8), 'T>KLW', 0, 'tā̊ʾūkēlu'),
])
def test_phono_transcr_fffd_filled_in(ref, g_cons, index, phono):
    assert F.phono_transcr.v(word_in_verse(ref, g_cons, index)) == phono

#Glyphs read by eye in the scan (data version 7.5.2)
@pytest.mark.parametrize('ref, g_cons, index, phono', [
    (('Genesis', 4, 3), 'QJN', 0, 'qen'),
    (('Genesis', 4, 4), 'HBL', 0, 'ēbəl'),
    (('Leviticus', 9, 18), 'H', 0, 'aš'),
    (('Numbers', 13, 19), 'JCB', 0, 'yēšəb'),
])
def test_phono_transcr_manual_readings(ref, g_cons, index, phono):
    assert F.phono_transcr.v(word_in_verse(ref, g_cons, index)) == phono

#Corrections after a second check in the scan (data version 7.5.2), see review/phono_corrections_7.5.2.tsv
@pytest.mark.parametrize('ref, g_cons, index, phono', [
    (('Genesis', 5, 1), 'DMWT', 0, 'dēmot'),
    (('Exodus', 9, 31), 'PCTH', 0, 'fišta'),
    (('Exodus', 9, 31), 'PCTH', 1, 'fišta'),
    (('Exodus', 4, 14), 'MCH', 0, 'mūši'),
    (('Numbers', 11, 26), 'MXNH', 1, 'mā̊ni'),
    (('Numbers', 25, 14), 'JFR>L', 0, 'yišrā̊ʾəl'),
    (('Deuteronomy', 8, 20), 'GWJM', 0, 'guwwəm'),
])
def test_phono_transcr_second_check(ref, g_cons, index, phono):
    assert F.phono_transcr.v(word_in_verse(ref, g_cons, index)) == phono

def test_phono_transcr_no_spurious_e_before_shin_inside_word():
    #The same decoder error as ēšē for š, after a vowel or stress mark: mūēši for mūši.
    vowel = "(?:[aeiouāēīūåə]\u030a?|')"
    assert not [w for w in F.otype.s('word') if re.search(vowel + 'ēš', F.phono_transcr.v(w) or '')]

def test_phono_transcr_article_takes_first_consonant():
    #aš + šabbēləm, not a + ššabbēləm
    assert not [w for w in F.otype.s('word') if F.lex.v(w) == 'H' and F.phono_transcr.v(w) == 'a'
                and re.match(r'(.)\1', F.phono_transcr.v(w + 1) or '')]

#Decoding errors in phono_transcr corrected against the printed page (data version 7.5.1)
#See scripts/print_corrections/phono_print_corrections.tsv.
@pytest.mark.parametrize('ref, g_cons, index, phono', [
    (('Exodus', 12, 50), 'J<FW', 0, 'yāššu'),
    (('Leviticus', 12, 6), 'TBJ>', 0, 'tībi'),
    (('Genesis', 39, 5), 'JHWH', 0, 'šēmå'),
    (('Exodus', 20, 4), 'T<FH', 0, 'tēšši'),
    (('Numbers', 1, 33), 'PQDJHM', 0, 'fēqādīyyimma'),
    (('Genesis', 41, 24), 'CBLJM', 0, 'šabbēləm'),
    (('Genesis', 48, 20), 'JBRK', 0, 'yibbårråk'),
    (('Genesis', 39, 22), '>CR', 0, 'ēšår'),
    (('Numbers', 13, 19), 'JCB', 0, 'yēšəb'),
])
def test_phono_transcr_print_corrections(ref, g_cons, index, phono):
    assert F.phono_transcr.v(word_in_verse(ref, g_cons, index)) == phono

def test_phono_transcr_no_spurious_e_next_to_shin():
    #The decoder's most frequent error: ēšē for š, as in ēšēmå for šēmå.
    assert not [w for w in F.otype.s('word') if (F.phono_transcr.v(w) or '').startswith('ēšē')]

def test_phono_transcr_no_doubled_e_before_shin():
    #Second most frequent error: ēēš for ēš, as in ēēšår for ēšår.
    assert not [w for w in F.otype.s('word') if 'ēēš' in (F.phono_transcr.v(w) or '')]
