# AGENTS.md — VoxLog

> **Documento principal do repositório.** Qualquer agente de IA DEVE ler este arquivo antes de tocar em qualquer coisa.

## 1. O que é este projeto

**VoxLog** — ferramenta de linha de comando (Python) que transcreve áudios de entrevistas **localmente, sem enviar dados para servidores externos**.
Usa Whisper (OpenAI, open source) para transcrição e diarização heurística para identificar os falantes.

## 2. Stack

- Python 3 + Whisper (open source)
- CLI puro (sem servidor, sem GUI)
- 100% local — nenhum dado sai da máquina

## 3. Estrutura

```
voxlog/
├── src/
│   └── transcrever.py   ← script principal, único ponto de entrada
├── audio/               ← colocar os arquivos de áudio aqui (gitignored)
├── output/              ← transcrições geradas (gitignored)
├── requirements.txt
├── CLAUDE.md
└── README.md
```

## 4. Como rodar

```bash
pip install -r requirements.txt          # só na primeira vez

python src/transcrever.py audio/ARQUIVO.mp3
python src/transcrever.py audio/ARQUIVO.mp3 --modelo large
python src/transcrever.py audio/ARQUIVO.mp3 --sem-diarizacao
python src/transcrever.py audio/ARQUIVO.mp3 --falante1 "Entrevistador" --falante2 "Entrevistado"
```

## 5. Outputs gerados (em output/)

- `*_roteiro.txt`       — transcrição como roteiro (Falante 1 / Falante 2) ← principal
- `*_texto_corrido.txt` — texto limpo sem timestamps
- `*_dados.json`        — estrutura completa com timestamps para análise computacional

## 6. Regras de ouro

- **NUNCA conectar a serviços externos** — processamento 100% local
- `audio/` e `output/` estão no .gitignore — arquivos de áudio nunca vão para o repo
- A diarização (identificação de falantes) é **heurística** — sempre revisar manualmente
- Modelo recomendado: `medium` (qualidade) ou `large` (máxima)
- Falantes configuráveis via `--falante1` e `--falante2` (padrão: "Falante 1" / "Falante 2")
- **PT-BR** em tudo
- **NUNCA fabricar transcrições** — output real do Whisper
- **NUNCA encerrar sem resumo** — explicar o que foi feito + tabela resumo
- **Workflow PR** — branch separada, PR para revisão, nunca push na master

## 7. O que NÃO fazer

- ❌ Enviar áudio para APIs externas (quebra a promessa de privacidade)
- ❌ Commitar arquivos de `audio/` ou `output/`
- ❌ Fabricar transcrições/diarizações
- ❌ Push direto na master

## 8. Documentação relacionada

- `README.md` — visão geral
- `CLAUDE.md` — guia original