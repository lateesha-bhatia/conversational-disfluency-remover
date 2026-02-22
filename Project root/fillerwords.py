import re
import spacy
from typing import List

# Load the model once globally for efficiency
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    spacy.cli.download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

# Configuration Constants
CONTEXTUAL_FILLERS = {
    'like': ['INTJ', 'ADV', 'PART'],
    'so': ['INTJ', 'ADV'],
    'well': ['INTJ'],
    'the': ['DET']
}
SIMPLE_FILLERS = {
    'um', 'uh', 'uhmm', 'uhm', 'er', 'ah', 'ahem', 'hmm', 'huh', 'mhm', 'uh-huh', 'like', 'you know',
    'i mean', 'so', 'well', 'right', 'basically', 'actually',
    'i guess', 'i suppose', 'totally', 'literally', 'you see',
    'or something', 'sort of', 'kind of', 'i think', 'and stuff'
}
CONTRADICTION_PAIRS = [
    ("do", "don't"), ("can", "can't"), ("will", "won't"), ("is", "isn't"), ("what's", "it's"),
    ("are", "aren't"), ("was", "wasn't"), ("were", "weren't"), ("have", "haven't"),
    ("has", "hasn't"), ("had", "hadn't"), ("should", "shouldn't"), ("could", "couldn't"),
    ("would", "wouldn't"), ("might", "mightn't"), ("must", "mustn't"), ("shall", "shan't")
]

def step_a_filler_removal(text: str) -> str:
    # 1. Regex Clean: Catch any variation of um/uh (e.g., uhm, uhmm, ummm, ugh)
    # This pattern looks for 'u' followed by 'm' or 'h' repeated 1 or more times
    text = re.sub(r'\b[uU][mhMH]{1,}\b', '', text)
    
    # 2. Multi-word phrases
    for phrase in ['you know', 'i mean', 'i guess', 'i suppose', 'and stuff']:
        text = re.sub(r'\b' + re.escape(phrase) + r'\b', '', text, flags=re.IGNORECASE)
    
    doc = nlp(text)
    cleaned_tokens = []
    for token in doc:
        lower_word = token.text.lower()
        
        # Check against remaining simple fillers
        if lower_word in SIMPLE_FILLERS:
            continue
            
        if lower_word in CONTEXTUAL_FILLERS:
            if token.pos_ in CONTEXTUAL_FILLERS[lower_word]:
                continue
                
        cleaned_tokens.append(token.text_with_ws)
        
    return "".join(cleaned_tokens).strip()

def step_d_contradiction_removal(text: str) -> str:
    tokens = text.split()
    cleaned = []
    i = 0
    while i < len(tokens):
        if i + 1 < len(tokens):
            pair = (tokens[i].lower(), tokens[i+1].lower())
            if pair in CONTRADICTION_PAIRS or pair[::-1] in CONTRADICTION_PAIRS:
                # Keep only the second word (the correction)
                cleaned.append(tokens[i+1])
                i += 2
                continue
        cleaned.append(tokens[i])
        i += 1
    return ' '.join(cleaned)

def step_b_phrase_repetition(text: str) -> str:
    tokens = text.split()
    if not tokens: return ""
    
    changed = True
    while changed:
        changed = False
        final_tokens = []
        i = 0
        while i < len(tokens):
            found = False
            for N in range(3, 0, -1): # Check for 3, 2, and 1 word repetitions
                if i + 2 * N <= len(tokens):
                    if [t.lower() for t in tokens[i:i+N]] == [t.lower() for t in tokens[i+N:i+2*N]]:
                        # Found a repetition, skip the first instance and mark as changed
                        i += N 
                        found = True
                        changed = True
                        break
            if not found:
                final_tokens.append(tokens[i])
                i += 1
        tokens = final_tokens
    return ' '.join(tokens)

def step_c_stutter_removal(text: str) -> str:
    tokens = text.split()
    cleaned, i = [], 0
    while i < len(tokens):
        if i + 1 < len(tokens) and tokens[i].lower() == tokens[i + 1].lower():
            cleaned.append(tokens[i])
            i += 2
        else:
            cleaned.append(tokens[i])
            i += 1
    return ' '.join(cleaned)

def run_full_pipeline(raw_text: str) -> str:
    """Combines all stages into a single execution path."""
    if not raw_text: return ""
    
    text = step_a_filler_removal(raw_text)
    text = step_d_contradiction_removal(text)
    text = step_b_phrase_repetition(text)
    text = step_c_stutter_removal(text)
    
    # Final formatting: Capitalize first letter
    return text[0].upper() + text[1:] if text else ""