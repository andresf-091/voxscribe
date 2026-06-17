import torch

def patch_enhance_tokens(model):
    """
    Monkeypatches the internal enhance_tokens function of the Silero model
    to prevent IndexError when processing short non-alphanumeric tokens.
    """
    def patched_enhance_tokens(tokens, punct, capital, index2punct):
        output = []
        if torch.is_tensor(punct): punct = punct.cpu().numpy()
        if torch.is_tensor(capital): capital = capital.cpu().numpy()
        sentence_end = False
        for token, p, c in zip(tokens, punct, capital):
            if sentence_end:
                if c == 0: c = 1
                sentence_end = False
            if c == 1:
                if token[0].isalnum(): token = token[0].upper() + token[1:]
                else:
                    if len(token) >= 3: token = '##' + token[2].upper() + token[3:]
                    elif len(token) > 0: token = token.upper()
            elif c == 2: token = token.upper()
            output.append(token)
            if p:
                symbol = index2punct[p]
                output.append(symbol)
                if symbol in '.!?': sentence_end = True
        return output

    model.enhance_textblock.__globals__['enhance_tokens'] = patched_enhance_tokens

def load_model():
    """
    Downloads, loads and patches the Silero punctuation/capitalization model.
    """
    model, example_texts, languages, punct, apply_te = torch.hub.load(
        repo_or_dir='snakers4/silero-models',
        model='silero_te',
        trust_repo=True
    )
    patch_enhance_tokens(model)
    return model, apply_te
