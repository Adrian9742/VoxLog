# VoxLog

Transcritor de entrevistas 100% local. Transcreve áudio, identifica os falantes
e gera relatórios prontos para análise — **nenhum dado sai do seu computador**.

---

## Por que local?

Enviar gravações para serviços de nuvem (Otter.ai, etc.) coloca os dados fora do
seu controle. Aqui, o processamento acontece inteiramente na sua máquina usando
o [Whisper](https://github.com/openai/whisper) (OpenAI, open source).

---

## Instalação

### 1. Instalar o ffmpeg (leitura de áudio)

**Windows:**
```bash
winget install ffmpeg
```

**Mac:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt install ffmpeg
```

### 2. Instalar as dependências Python

```bash
pip install -r requirements.txt
```

> Na primeira execução, o Whisper baixa o modelo escolhido (~150MB a ~3GB).
> Esse download acontece só uma vez.

---

## Como usar

Coloque o arquivo de áudio na pasta `audio/` e rode:

```bash
# Uso básico — identifica Falante 1 e Falante 2
python src/transcrever.py audio/entrevista.mp3

# Com nomes personalizados para os falantes
python src/transcrever.py audio/entrevista.mp3 --falante1 "Entrevistador" --falante2 "Entrevistado"
python src/transcrever.py audio/reuniao.wav --falante1 "João" --falante2 "Maria"

# Escolher modelo diferente
python src/transcrever.py audio/entrevista.mp3 --modelo large

# Sem identificação de falantes (só timestamps)
python src/transcrever.py audio/entrevista.mp3 --sem-diarizacao
```

---

## Modelos disponíveis

| Modelo | Tamanho | Qualidade | Quando usar |
|--------|---------|-----------|-------------|
| tiny   | ~75MB   | Básica    | Rascunho rápido |
| base   | ~150MB  | Boa       | Triagem |
| small  | ~500MB  | Boa       | Entrevistas curtas |
| **medium** | **~1.5GB** | **Muito boa** | **✅ Recomendado** |
| large  | ~3GB    | Máxima    | Quando precisa do melhor resultado |

---

## Arquivos gerados

Tudo salvo em `output/` com timestamp no nome:

| Arquivo | Uso |
|---------|-----|
| `*_roteiro.txt` | Transcrição como roteiro — falante + fala. **Principal para revisão.** |
| `*_texto_corrido.txt` | Texto limpo, sem timestamps. Ideal para análise qualitativa. |
| `*_dados.json` | Dados completos com timestamps por segmento. Para análise computacional. |

### Exemplo de roteiro gerado

```
======================================================================
VOXLOG — TRANSCRIÇÃO DE ENTREVISTA
======================================================================
Arquivo:  entrevista_01.mp3
Modelo:   Whisper medium
Data:     14/06/2026 09:32
Falantes: Entrevistador / Entrevistado
======================================================================

[00:00] ENTREVISTADOR
Pode me contar um pouco sobre sua experiência?

[00:06] ENTREVISTADO
Claro, foi uma experiência muito interessante...

[00:12] ENTREVISTADOR
E como você se sentiu naquele momento?
```

---

## Importante: revisar sempre

A identificação de falantes usa heurísticas (padrões de pergunta, pausas, turnos).
Ela **pode errar** — especialmente quando ambos os falantes fazem perguntas ou
têm ritmos parecidos.

**Sempre revise o `_roteiro.txt` antes de usar o resultado.**

---

## Privacidade

- Processamento 100% local (sem internet após baixar o modelo)
- `audio/` e `output/` estão no `.gitignore` — nunca vão para o GitHub

---

Desenvolvido por Adrian Souza — 2026
