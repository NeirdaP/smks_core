from smks_core.src.headless.linguistics.english.constants import IRREGULAR_PAST


def get_verb_past_tense(verb: str):
    """Return past tense (preterit) form for given verb"""
    past_tense_verb = verb
    if past_tense_verb.endswith('y'):
        past_tense_verb = f'{past_tense_verb[:-1]}i'
    return IRREGULAR_PAST.get(past_tense_verb, past_tense_verb + 'ed')
