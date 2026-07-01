# CLAUDE.md — VoxLog

## O que é
Ferramenta de linha de comando (Python) que transcreve áudios de entrevistas
localmente, sem enviar dados para servidores externos.
Usa Whisper (OpenAI, open source) para transcrição e diarização heurística
para identificar os falantes.

## Estrutura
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

## Como rodar
```bash
pip install -r requirements.txt          # só na primeira vez

python src/transcrever.py audio/ARQUIVO.mp3
python src/transcrever.py audio/ARQUIVO.mp3 --modelo large
python src/transcrever.py audio/ARQUIVO.mp3 --sem-diarizacao
python src/transcrever.py audio/ARQUIVO.mp3 --falante1 "Entrevistador" --falante2 "Entrevistado"
```

## Outputs gerados (em output/)
- `*_roteiro.txt`       — transcrição como roteiro (Falante 1 / Falante 2) ← principal
- `*_texto_corrido.txt` — texto limpo sem timestamps
- `*_dados.json`        — estrutura completa com timestamps para análise computacional

## Regras de ouro
- NUNCA conectar a serviços externos — processamento 100% local
- audio/ e output/ estão no .gitignore — arquivos de áudio nunca vão para o repo
- A diarização (identificação de falantes) é heurística — sempre revisar manualmente
- Modelo recomendado: `medium` (qualidade) ou `large` (máxima)
- Falantes são configuráveis via --falante1 e --falante2 (padrão: "Falante 1" / "Falante 2")

## Desenvolvido por
Adrian Souza — 2026
