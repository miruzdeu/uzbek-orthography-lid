"""Production tokenizers taken from npm mirror packages (@lenml/tokenizer-*, v3.7.2)."""
import glob, hashlib, json, os
from tokenizers import Tokenizer
from data import RAW
LABEL = {"gpt2": "GPT-2", "gpt4": "GPT-4 (cl100k)", "gpt4o": "GPT-4o (o200k)", "gptoss": "gpt-oss",
         "llama2": "Llama 2", "llama3": "Llama 3", "gemma": "Gemma 1", "gemma3": "Gemma 3", "gemini": "Gemini (mirror)",
         "qwen3": "Qwen 3", "mistral_nemo": "Mistral Nemo", "deepseek_v3": "DeepSeek V3",
         "deepseek_v4": "DeepSeek V4", "claude": "Claude (legacy mirror)"}

def load():
    """-> {name: Tokenizer}, dropping tokenizers whose vocab+merges duplicate an earlier one."""
    out, seen, dup = {}, {}, {}
    for n in LABEL:
        p = f"{RAW}/tok/x/{n}/package/models/tokenizer.json"
        m = json.load(open(p, encoding="utf8"))["model"]
        merges = [" ".join(x) if isinstance(x, list) else x for x in m.get("merges", [])]
        h = hashlib.sha256("\n".join(merges).encode()).hexdigest()
        if h in seen: dup[n] = seen[h]; continue
        seen[h] = n; out[n] = Tokenizer.from_file(p)
    return out, dup

def count(tok, texts):
    return [len(e.ids) for e in tok.encode_batch(list(texts), add_special_tokens=False)]
