#!/usr/bin/env bash
# Downloads all data and tokenizers to datasets/raw. Nothing here is redistributed in this repository.
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p datasets/raw; cd datasets/raw
get(){ [ -d "$3" ] || { git clone -q "https://github.com/$1" "$3"; git -C "$3" checkout -q "$2"; }; }
get elmurod1202/uzbek-sentiment-analysis 5c45615b4cad079b2408d4020d6e0912e528a752 uzbek-sentiment-analysis
get UlugbekSalaev/UzTransliterator be22c6e7a18047251c094ef9f055f337defb0b62 UzTransliterator
get turkic-interlingua/til-mt 7d988cc47dba889d02262d893bf9a46e43a6bb36 til-mt
get BilolbekYoldoshxojayev/uzbek-alphabet-llm 2b58ba8e69f02d0d202449da7105ffbcabc5d37a yold
get UniversalDependencies/UD_Uzbek-UT 298d2854bedf843f558d1e6f2f43692921b345d3 UD_Uzbek-UT
get UniversalDependencies/UD_Uzbek-UzUDT 5fd96b5e89d79c64f46658f62300a46481428c17 UD_Uzbek-UzUDT
get UniversalDependencies/UD_Uzbek-TueCL 543c990d680cae390298a6997316cebcd8c1efe5 UD_Uzbek-TueCL
get UniversalDependencies/UD_Turkish-PUD 48492f6c7234c8b6bf31e10549b048cd5909a151 UD_Turkish-PUD
get UniversalDependencies/UD_Turkish-Kenet 16a29ae04b35c6e0719c2c54b679d0fffc4abdc8 UD_Turkish-Kenet
get UniversalDependencies/UD_Turkish-BOUN 09521f40c90904df85524b8e0b43afba6e4c7823 UD_Turkish-BOUN
get UniversalDependencies/UD_Azerbaijani-TueCL 5193dbc39e3d549900cf6dbf827892a6d6c6d592 UD_Azerbaijani-TueCL
[ -d til-mt/xwmt/t ] || unzip -qo til-mt/xwmt/test.zip -d til-mt/xwmt/t
[ -d udhr2 ] || { curl -fsSL -o udhr2.zip https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/udhr2.zip; unzip -qo udhr2.zip -d udhr2; }
[ -d node/node_modules/cld3-asm ] || { mkdir -p node; (cd node && npm init -y >/dev/null && npm i --silent cld3-asm@4.0.0); }
mkdir -p tok/x && cd tok
for t in gpt2 gpt4 gpt4o gptoss llama2 llama3 gemma gemma3 gemini qwen3 mistral_nemo deepseek_v3 deepseek_v4 claude; do
  [ -d x/$t ] || { npm pack --silent @lenml/tokenizer-$t@3.7.2 >/dev/null; mkdir -p x/$t; tar xzf lenml-tokenizer-$t-3.7.2.tgz -C x/$t package/models; }
done
echo done
