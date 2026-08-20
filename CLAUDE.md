# CLAUDE.md — VoxLog

> **LEIA PRIMEIRO:** [`AGENTS.md`](./AGENTS.md) — documento principal. Este arquivo é o complemento específico para o Claude.

## Comportamento obrigatório

- **PT-BR** em tudo.
- **Explique cada ação** depois de executar.
- **Termine TODA resposta com tabela resumo** (O que / Status).
- **NUNCA encerre sem resumo.**
- **NUNCA fabrique transcrições** — output real do Whisper.
- **Seja direto, sem bajulação.**

## Contexto do projeto

CLI Python que transcreve entrevistas 100% local (Whisper). Diarização heurística — revisar manualmente.
`audio/` e `output/` são gitignored — nunca commitar áudio.

## Comandos

```bash
python src/transcrever.py audio/ARQUIVO.mp3
python src/transcrever.py audio/ARQUIVO.mp3 --modelo large
python src/transcrever.py audio/ARQUIVO.mp3 --falante1 "Entrevistador" --falante2 "Entrevistado"
```

## Documentação

- `AGENTS.md` — documento principal (obrigatório)
- `README.md` — visão geral