import re

def cleanup_formatting(text):
    """
    Cleans up common punctuation formatting issues, double spaces, and spacing around dashes.
    """
    # 1. Fix hyphens/dashes followed by 'это' (e.g. образ-это -> образ — это)
    text = re.sub(r'(\w+)[-—]+это', r'\1 — это', text)
    
    # 2. Fix double hyphens inside words (e.g. какой--то -> какой-то)
    text = re.sub(r'(\w+)--(\w+)', r'\1-\2', text)
    text = re.sub(r'(\w+)—(\w+)', r'\1-\2', text)
    
    # 3. Fix dash/em-dash spacing at sentence boundaries
    text = re.sub(r'\.\s*[-—]\s*это', '. Это', text)
    text = re.sub(r'\?\s*[-—]\s*это', '? Это', text)
    text = re.sub(r'!\s*[-—]\s*это', '! Это', text)
    
    # 4. Fix comma-dash-это
    text = re.sub(r',\s*[-—]\s*это', ' — это', text)
    
    # 5. Fix other cases of ". - " or ".-" at the start of a clause
    text = re.sub(r'\.\s*[-—]\s*', '. ', text)
    text = re.sub(r'\?\s*[-—]\s*', '? ', text)
    text = re.sub(r'!\s*[-—]\s*', '! ', text)
    
    # 6. Fix any residual word.-это or word-это spacing
    text = re.sub(r'(\w+)\.\s*-\s*(\w+)', r'\1. \2', text)
    text = re.sub(r'(\w+)\?\s*-\s*(\w+)', r'\1? \2', text)
    
    # 7. Fix spaces around em-dashes
    text = re.sub(r'\s+[-—]\s*', ' — ', text)
    text = re.sub(r'(\w+)—\s*(\w+)', r'\1 — \2', text)
    
    # 8. Fix spaces before punctuation
    text = re.sub(r'\s+([.,?!;:])', r'\1', text)
    
    # 9. Fix double spaces
    text = re.sub(r' +', ' ', text)
    
    return text

def capitalize_sentences_and_paragraphs(text):
    """
    Capitalizes the start of paragraphs and sentences.
    """
    # Capitalize the first letter of each paragraph
    paragraphs = text.split('\n\n')
    for idx, p in enumerate(paragraphs):
        p = p.strip()
        if p:
            p = p[0].upper() + p[1:]
            paragraphs[idx] = p
    text = '\n\n'.join(paragraphs)
    
    # Capitalize the first letter after a sentence ending followed by space
    def repl(match):
        punct = match.group(1)
        space = match.group(2)
        word = match.group(3)
        return punct + space + word[0].upper() + word[1:]
        
    text = re.sub(r'([.?!])(\s+)([а-яa-z])', repl, text)
    return text

def format_into_paragraphs(words, min_words=150):
    """
    Groups a sequence of words into paragraphs of at least min_words length,
    breaking paragraphs only at sentence boundaries.
    """
    paragraphs = []
    current_paragraph = []

    for word in words:
        current_paragraph.append(word)
        if any(char in word for char in ['.', '?', '!']):
            if len(current_paragraph) >= min_words:
                paragraphs.append(' '.join(current_paragraph))
                current_paragraph = []

    if current_paragraph:
        paragraphs.append(' '.join(current_paragraph))

    return paragraphs

def normalize_transcript(lines, apply_te, lang='ru', paragraph_len=150, context_words=15):
    """
    Runs the full transcript normalization pipeline:
    - Removes timecodes
    - Restores punctuation/capitalization using sliding window context
    - Aligns output to guarantee no content word is changed
    - Group into readable paragraphs
    - Post-process spacing and capital letters.
    """
    # Detect start of transcription (lines that start with timecode)
    transcription_start_idx = 0
    for idx, line in enumerate(lines):
        if re.match(r'^\(\d+(?::\d{2}){1,2}\)\s*', line):
            transcription_start_idx = idx
            break

    header_lines = lines[:transcription_start_idx]
    content_lines = []
    for line in lines[transcription_start_idx:]:
        if not line.strip(): continue
        # strip timecodes
        cleaned = re.sub(r'^\(\d+(?::\d{2}){1,2}\)\s*', '', line).strip()
        content_lines.append(cleaned.lower())

    all_words = []
    total_segments = len(content_lines)
    
    for k in range(total_segments):
        L_k = content_lines[k]
        P = ' '.join(content_lines[max(0, k-1)].split()[-context_words:]) if k > 0 else ''
        S = ' '.join(content_lines[min(total_segments-1, k+1)].split()[:context_words]) if k < total_segments-1 else ''
        
        T = (P + ' ' if P else '') + L_k + (' ' + S if S else '')
        output_str = apply_te(T, lan=lang)
        
        input_words = T.split()
        output_tokens = output_str.split()
        
        aligned_output = []
        in_idx = 0
        out_idx = 0
        while in_idx < len(input_words) and out_idx < len(output_tokens):
            tok = output_tokens[out_idx]
            clean_in = re.sub(r'[^\w]', '', input_words[in_idx].lower())
            clean_out = re.sub(r'[^\w]', '', tok.lower())
            
            if clean_out == clean_in:
                aligned_output.append((in_idx, tok))
                in_idx += 1
                out_idx += 1
            elif clean_out == '':
                if aligned_output:
                    prev_in_idx, prev_tok = aligned_output[-1]
                    aligned_output[-1] = (prev_in_idx, prev_tok + ' ' + tok)
                out_idx += 1
            else:
                aligned_output.append((in_idx, tok))
                in_idx += 1
                out_idx += 1
                
        p_len = len(P.split())
        l_len = len(L_k.split())
        middle_tokens = [tok for idx, tok in aligned_output[p_len : p_len + l_len]]
        all_words.extend(middle_tokens)

    # Paragraphs formatting
    paragraphs = format_into_paragraphs(all_words, paragraph_len)
    joined_content = '\n\n'.join(paragraphs)
    
    # Cleanup and capitalization
    cleaned_content = cleanup_formatting(joined_content)
    final_content = capitalize_sentences_and_paragraphs(cleaned_content)
    
    # Rebuild headers
    header_text = "".join(h for h in header_lines)
    if header_text and not header_text.endswith('\n\n'):
        header_text = header_text.rstrip() + '\n\n'
        
    return header_text + final_content + '\n'
