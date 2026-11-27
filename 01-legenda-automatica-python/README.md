# Legenda automática com Python (Whisper + argostranslate)

Pipeline para baixar um vídeo, transcrever o áudio com o Whisper e traduzir
a legenda gerada para português — tudo rodando localmente, sem depender de
serviços pagos de tradução.

## Comandos usados (em ordem)

```bash
sudo apt update && sudo apt install -y ffmpeg

yt-dlp -F "URL_do_video"

yt-dlp -f 136+140 --merge-output-format mp4 "URL_do_video"

# Criar ambiente virtual
python3 -m venv /home/seu_usuario/whisper-env

# Ativar ambiente virtual
source /home/sey_usuario/whisper-env/bin/activate

# Instalar o Whisper para gerar a legenda
python -m pip install openai-whisper

# Gerar legenda
whisper "/caminho/do/diretorio/Nome_do_video.mp4" \
  --model small \
  --language en \
  --task transcribe \
  --output_format srt \
  --output_dir "/caminho/da/saida"

# Instalar o tradutor offline
pip install argostranslate

# Traduzir a legenda gerada
python traduzir_srt.py "Nome_da_legenda_gerada.srt" "Nome_da_legenda_gerada.pt.srt"
```

## Script

- [`traduzir_srt.py`](./traduzir_srt.py) — traduz um `.srt` gerado pelo Whisper
  para português, mantendo os números dos blocos e os timestamps intactos.
  Tradução 100% offline via [argostranslate](https://github.com/argosopentech/argos-translate).

### Uso

```bash
python traduzir_srt.py entrada.srt saida.srt
python traduzir_srt.py entrada.srt saida.srt --origem en --destino pt
```
