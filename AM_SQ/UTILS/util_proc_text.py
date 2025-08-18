import re
import string
import unicodedata
import torch.nn.functional as F
import numpy as np
import torch
def clean_string(text, allow_unicode_accents=True, rm_ponctuation_bool =False,to_lower=False, normalize_ellipsis=True, rm_newline_bool=True):
    if isinstance(text, str):
        text_list = [text]
    elif isinstance(text, list):
        text_list = text
    else:
        raise TypeError("Input must be a string or a list of strings.")
    
    for idx, text in enumerate(text_list):
        # Normalize unicode (NFKC) to clean special forms (e.g., full-width characters)
        text = unicodedata.normalize('NFKC', text)

        # Optional: convert to lowercase
        if to_lower:
            text = text.lower()

        #' s -> 's
        text = re.sub(r"\b(\w+)\s?'\s?s\b", r"\1's", text)
        
        # Replace various types of whitespace (tabs, newlines) with a space
        if rm_newline_bool:
            text = re.sub(r'[\t\n\r\f\v]+', ' ', text)

        # Normalize ellipsis: three dots or more → single …
        if normalize_ellipsis:
            text = re.sub(r'\.{3,}', '…', text)

        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        # replace all 
        # Remove space before punctuation
        text = re.sub(r'\s+([{}])'.format(re.escape(string.punctuation).replace('#', '').replace('<', '')), r'\1', text)


        # Remove space after opening brackets and before closing ones
        text = re.sub(r'([\(\[\{])\s+', r'\1', text)
        text = re.sub(r'\s+([\)\]\}])', r'\1', text)

        # Strip outer quotes/brackets if applicable
        text = text.strip(" '\"[](){}")

        # Remove any invisible/control characters
        text = ''.join(ch for ch in text if unicodedata.category(ch)[0] != 'C')

        #remove all the ponctuation
        if rm_ponctuation_bool:
            pattern = f"[{re.escape(string.punctuation)}]"
            text = re.sub(pattern, "", text)
            
        # Validate: raise error if invalid characters (emoji, symbols, etc.)
        def is_valid_char(ch):
            cat = unicodedata.category(ch)
            if cat.startswith('C'):  # control characters
                return False
            if cat.startswith('So'):  # symbols, incl. emoji
                return False
            if not allow_unicode_accents and not ch.isascii():
                return False
            return True

        if not all(is_valid_char(c) for c in text):
            raise ValueError("Text contains invalid characters (e.g., emoji or symbols).")

        text_list[idx]= text.strip()
    #end for idx, text in enumerate(text_list):
    if len(text_list) == 1:
        return text_list[0]
    else:
        return text_list



def remove_tags(text, tags_to_remove, back_slash_bool=True, replacement=''):
    if not isinstance(text, str):
        raise TypeError("`text` must be a string.")
    if tags_to_remove != 'all' and (not isinstance(tags_to_remove, (list, tuple)) or not all(isinstance(tag, str) for tag in tags_to_remove)):
        raise TypeError("`tags_to_remove` must be a list or tuple of strings.")
    if not isinstance(replacement, str):
        raise TypeError("`replacement` must be a string.")


    if tags_to_remove == 'all':
        # Remove all tags like <...> or </...>
        pattern = r'</?\s*[^>]+>'
    else:
        # Escape tag names to avoid issues with special characters
        escaped_tags = [re.escape(tag) for tag in tags_to_remove]
        
        if back_slash_bool:
            # Matches opening or closing tags with optional spaces, e.g., < tag > or </ tag attr >
            pattern = r'</?\s*(' + '|'.join(escaped_tags) + r')\b[^>]*>'
        else:
            # Matches only opening tags (no slash)
            pattern = r'<\s*(' + '|'.join(escaped_tags) + r')\b[^>]*>'

    return re.sub(pattern, replacement, text)



def smart_tokenize(text, rm_ponctuation_bool=True, to_lower=True):
    """
    Tokenizes text while keeping punctuation with the preceding word.
    E.g., "Wow, really?" → ["Wow,", "really?"]
    """
    clean_string(text, rm_ponctuation_bool=rm_ponctuation_bool, to_lower=to_lower)
    if rm_ponctuation_bool:
        return re.findall(r'\S+(?:[.,;!?])?', text)
    else:
        return re.findall(r'\S+', text)


def find_best_match(sentence, text, window_flex=3): 
    sentence_words = smart_tokenize(sentence)
    text_words = smart_tokenize(text)
    n = len(sentence_words)
    
    best_match = None
    max_overlap = -1
    
    for window_size in range(n - window_flex, n + window_flex + 1):
        for i in range(len(text_words) - window_size + 1):
            window = text_words[i:i+window_size]
            overlap = len(set(sentence_words) & set(window))
            if overlap > max_overlap:
                max_overlap = overlap
                best_match = window

    missing = len(set(sentence_words) - set(best_match))
    missing_percentage = (missing / len(sentence_words)) * 100

    # {
    #     "best_match_text": ' '.join(best_match),
    #     "missing_words_count": missing,
    #     "missing_percentage": round(missing_percentage, 2)
    # }
    if missing_percentage > 30: #if more than 10% of the words are missing
        raise ValueError(f"Missing more than 30% of the words in the sentence: '{sentence}'. Missing percentage: {missing_percentage:.2f}%") 
    return missing, best_match, missing_percentage

def extract_segments(text, pattern, rm_tags_bool=True):
    """
    Extract segments from the text based on the provided pattern.
    
    Args:
        text (str): The input text containing segments.
        pattern (str): The regex pattern to match segments. Default is r'<para-body>(.*?)</para-body>'.
        remove_tags (bool): If True, removes the tags from the extracted segments. Default is True.
        
    Returns:
        list: A list of extracted segments.
    """
    segments = re.findall(pattern, text, re.DOTALL)
    if rm_tags_bool:
        segments = [remove_tags(segment, ['para-body']) for segment in segments]
    return [segment.strip() for segment in segments if segment.strip()]

def compute_cos_similarity(model_eval_simi,references_list,candidate_sentence):
    with torch.no_grad():
        reference_embedding = model_eval_simi.encode(references_list, batch_size=32, convert_to_tensor=True)
        winner = None
        # Single sentence encoding and similarity
        sentence_embedding = model_eval_simi.encode(candidate_sentence, batch_size=32, convert_to_tensor=True)
        sentence_embedding = sentence_embedding.unsqueeze(0)
        # Compute similarities
        sims = F.cosine_similarity(sentence_embedding, reference_embedding, dim=1).cpu().numpy()
        winner = np.argmax(sims)
        print(sims[winner])
        return winner, sims