#!/usr/bin/env bash
# Günlük çalışmadan önce bir kez: bağımlılıkları ve modelleri kurar (taze oturumda ~8-10 dk).
set -e
M=${MODELS:-$HOME/models}; mkdir -p "$M"
pip install --break-system-packages -q chatterbox-tts "sherpa-onnx==2.0.3" soundfile librosa num2words pycairo fonttools 2>&1 | grep -vE "WARN|warning|requires" || true
cd "$M"
if [ ! -d sherpa-onnx-whisper-small ]; then
  curl -sSLf -o w.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2 && tar xjf w.tar.bz2 && rm w.tar.bz2
fi
[ -f spk.onnx ] || curl -sSLf -o spk.onnx https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/3dspeaker_speech_eres2net_base_sv_zh-cn_3dspeaker_16k.onnx
python3 -c "from chatterbox.mtl_tts import ChatterboxMultilingualTTS as T; T.from_pretrained(device='cpu'); print('chatterbox hazır')"
echo "kurulum tamam: $M"
