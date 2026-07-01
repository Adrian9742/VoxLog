"""
VoxLog — Transcritor de Entrevistas
====================================
Transcreve áudio local, identifica falantes e gera relatório formatado
— 100% offline, nenhum dado sai do seu computador.

Uso:
    python src/transcrever.py audio/entrevista.mp3
    python src/transcrever.py audio/entrevista.mp3 --modelo large
    python src/transcrever.py audio/entrevista.mp3 --sem-diarizacao
    python src/transcrever.py audio/entrevista.mp3 --falante1 "Entrevistador" --falante2 "Entrevistado"
"""

import os
import sys
import argparse
import json
import re
from datetime import datetime
from pathlib import Path

# ─────────────────────────────────────────────
# Verificação de dependências com mensagens claras
# ─────────────────────────────────────────────
def verificar_dependencias():
    faltando = []
    try:
        import whisper
    except ImportError:
        faltando.append("openai-whisper")
    try:
        import torch
    except ImportError:
        faltando.append("torch")

    if faltando:
        print("\n❌ Dependências faltando. Rode:")
        print(f"   pip install {' '.join(faltando)}")
        print("\nOu simplesmente: pip install -r requirements.txt\n")
        sys.exit(1)

verificar_dependencias()

import whisper
import torch


# ─────────────────────────────────────────────
# Configurações
# ─────────────────────────────────────────────
MODELOS_DISPONIVEIS = {
    "tiny":   "~75MB  — muito rápido, qualidade básica",
    "base":   "~150MB — rápido, qualidade boa",
    "small":  "~500MB — equilibrado (recomendado para entrevistas curtas)",
    "medium": "~1.5GB — melhor qualidade (recomendado)",
    "large":  "~3GB   — máxima qualidade, mais lento",
}
MODELO_PADRAO = "medium"
PASTA_OUTPUT = Path("output")

FALANTE1_PADRAO = "Falante 1"
FALANTE2_PADRAO = "Falante 2"


# ─────────────────────────────────────────────
# Transcrição com Whisper
# ─────────────────────────────────────────────
def transcrever_audio(caminho_audio: Path, modelo_nome: str) -> dict:
    print(f"\n🔄 Carregando modelo '{modelo_nome}'...")
    print(f"   {MODELOS_DISPONIVEIS.get(modelo_nome, '')}")

    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda":
        print("   ✅ GPU detectada — usando CUDA")
    else:
        print("   💻 Usando CPU (pode demorar alguns minutos)")

    model = whisper.load_model(modelo_nome, device=device)

    print(f"\n🎙️  Transcrevendo: {caminho_audio.name}")
    print("   Aguarde — o áudio está sendo processado localmente...\n")

    resultado = model.transcribe(
        str(caminho_audio),
        language="pt",
        verbose=False,
        word_timestamps=True,
        task="transcribe",
    )

    print(f"✅ Transcrição concluída — {len(resultado['segments'])} segmentos detectados")
    return resultado


# ─────────────────────────────────────────────
# Diarização simples (identificação de falantes)
# ─────────────────────────────────────────────
def detectar_falantes(segmentos: list, falante1: str, falante2: str) -> list:
    """
    Diarização heurística baseada em padrões de pergunta/resposta.

    Lógica:
    - Segmentos que terminam com "?" → provavelmente Falante 1
    - Segmentos curtos após uma pergunta → provavelmente Falante 2
    - Silêncio > 1.5s entre segmentos sugere troca de falante

    Retorna lista de segmentos enriquecidos com campo 'falante'.
    """
    PADROES_PERGUNTA = [
        r'\?$',
        r'como\s+\w+\??',
        r'qual\s+\w+\??',
        r'quando\s+\w+\??',
        r'quanto\s+\w+\??',
        r'você\s+\w+\??',
        r'pode\s+me\s+\w+\??',
        r'me\s+conta\s+',
        r'me\s+fala\s+',
        r'me\s+diz\s+',
    ]

    falante_atual = falante1
    segmentos_com_falante = []
    ultimo_fim = 0

    for i, seg in enumerate(segmentos):
        texto = seg["text"].strip()
        inicio = seg["start"]
        silencio = inicio - ultimo_fim

        eh_pergunta = any(re.search(p, texto, re.IGNORECASE) for p in PADROES_PERGUNTA)
        troca_por_silencio = silencio > 1.5 and i > 0

        if eh_pergunta:
            falante_atual = falante1
        elif troca_por_silencio and falante_atual == falante1:
            falante_atual = falante2
        elif troca_por_silencio and falante_atual == falante2:
            proximo_eh_pergunta = False
            if i + 1 < len(segmentos):
                prox = segmentos[i + 1]["text"].strip()
                proximo_eh_pergunta = any(re.search(p, prox, re.IGNORECASE) for p in PADROES_PERGUNTA)
            if not proximo_eh_pergunta:
                pass
            else:
                falante_atual = falante2

        segmentos_com_falante.append({
            **seg,
            "falante": falante_atual,
            "silencio_antes": round(silencio, 1),
        })

        ultimo_fim = seg["end"]

    return segmentos_com_falante


def agrupar_por_falante(segmentos: list) -> list:
    """Agrupa segmentos consecutivos do mesmo falante em blocos."""
    if not segmentos:
        return []

    blocos = []
    bloco_atual = {
        "falante": segmentos[0]["falante"],
        "inicio": segmentos[0]["start"],
        "fim": segmentos[0]["end"],
        "texto": segmentos[0]["text"].strip(),
    }

    for seg in segmentos[1:]:
        if seg["falante"] == bloco_atual["falante"]:
            bloco_atual["fim"] = seg["end"]
            bloco_atual["texto"] += " " + seg["text"].strip()
        else:
            blocos.append(bloco_atual)
            bloco_atual = {
                "falante": seg["falante"],
                "inicio": seg["start"],
                "fim": seg["end"],
                "texto": seg["text"].strip(),
            }

    blocos.append(bloco_atual)
    return blocos


# ─────────────────────────────────────────────
# Formatação de tempo
# ─────────────────────────────────────────────
def formatar_tempo(segundos: float) -> str:
    m = int(segundos // 60)
    s = int(segundos % 60)
    return f"{m:02d}:{s:02d}"


# ─────────────────────────────────────────────
# Geração de relatórios
# ─────────────────────────────────────────────
def gerar_txt_roteiro(blocos: list, nome_audio: str, modelo: str, falante1: str, falante2: str) -> str:
    linhas = []
    linhas.append("=" * 70)
    linhas.append("VOXLOG — TRANSCRIÇÃO DE ENTREVISTA")
    linhas.append("=" * 70)
    linhas.append(f"Arquivo:  {nome_audio}")
    linhas.append(f"Modelo:   Whisper {modelo}")
    linhas.append(f"Data:     {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    linhas.append(f"Falantes: {falante1} / {falante2}")
    linhas.append("")
    linhas.append("AVISO: Verifique e corrija a identificação de falantes antes de usar.")
    linhas.append("=" * 70)
    linhas.append("")

    for bloco in blocos:
        tempo = formatar_tempo(bloco["inicio"])
        falante = bloco["falante"].upper()
        linhas.append(f"[{tempo}] {falante}")
        linhas.append(bloco["texto"])
        linhas.append("")

    return "\n".join(linhas)


def gerar_txt_simples(segmentos: list, nome_audio: str, modelo: str) -> str:
    linhas = []
    linhas.append("=" * 70)
    linhas.append("VOXLOG — TRANSCRIÇÃO")
    linhas.append("=" * 70)
    linhas.append(f"Arquivo: {nome_audio}")
    linhas.append(f"Modelo:  Whisper {modelo}")
    linhas.append(f"Data:    {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    linhas.append("=" * 70)
    linhas.append("")

    for seg in segmentos:
        tempo = formatar_tempo(seg["start"])
        texto = seg["text"].strip()
        linhas.append(f"[{tempo}] {texto}")

    return "\n".join(linhas)


def gerar_json(resultado: dict, blocos: list, nome_audio: str, modelo: str) -> dict:
    return {
        "meta": {
            "arquivo": nome_audio,
            "modelo": f"whisper-{modelo}",
            "data_transcricao": datetime.now().isoformat(),
            "duracao_segundos": resultado["segments"][-1]["end"] if resultado["segments"] else 0,
            "idioma_detectado": resultado.get("language", "pt"),
        },
        "texto_completo": resultado["text"].strip(),
        "blocos_por_falante": blocos,
        "segmentos_raw": [
            {
                "inicio": round(s["start"], 2),
                "fim": round(s["end"], 2),
                "texto": s["text"].strip(),
            }
            for s in resultado["segments"]
        ],
    }


# ─────────────────────────────────────────────
# Estatísticas da entrevista
# ─────────────────────────────────────────────
def gerar_estatisticas(blocos: list, resultado: dict) -> str:
    total_seg = resultado["segments"][-1]["end"] if resultado["segments"] else 0
    palavras_total = len(resultado["text"].split())

    por_falante = {}
    for bloco in blocos:
        f = bloco["falante"]
        if f not in por_falante:
            por_falante[f] = {"tempo": 0, "palavras": 0, "turnos": 0}
        dur = bloco["fim"] - bloco["inicio"]
        por_falante[f]["tempo"] += dur
        por_falante[f]["palavras"] += len(bloco["texto"].split())
        por_falante[f]["turnos"] += 1

    linhas = ["\n📊 ESTATÍSTICAS"]
    linhas.append(f"   Duração total:    {formatar_tempo(total_seg)}")
    linhas.append(f"   Palavras totais:  {palavras_total}")
    linhas.append(f"   Turnos de fala:   {len(blocos)}")
    linhas.append("")

    for falante, stats in por_falante.items():
        pct = (stats["tempo"] / total_seg * 100) if total_seg > 0 else 0
        linhas.append(f"   {falante}:")
        linhas.append(f"     Tempo de fala: {formatar_tempo(stats['tempo'])} ({pct:.0f}%)")
        linhas.append(f"     Palavras:      {stats['palavras']}")
        linhas.append(f"     Turnos:        {stats['turnos']}")

    return "\n".join(linhas)


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="VoxLog — transcritor de entrevistas 100% local",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  python src/transcrever.py audio/entrevista.mp3
  python src/transcrever.py audio/entrevista.mp3 --modelo large
  python src/transcrever.py audio/entrevista.mp3 --sem-diarizacao
  python src/transcrever.py audio/entrevista.mp3 --falante1 "Entrevistador" --falante2 "Entrevistado"
  python src/transcrever.py audio/reuniao.wav --falante1 "João" --falante2 "Maria"
        """,
    )
    parser.add_argument("audio", help="Caminho do arquivo de áudio (mp3, wav, m4a, ogg...)")
    parser.add_argument(
        "--modelo",
        choices=list(MODELOS_DISPONIVEIS.keys()),
        default=MODELO_PADRAO,
        help=f"Modelo Whisper a usar (padrão: {MODELO_PADRAO})",
    )
    parser.add_argument(
        "--sem-diarizacao",
        action="store_true",
        help="Desativa a identificação de falantes (gera transcrição simples com timestamps)",
    )
    parser.add_argument(
        "--falante1",
        default=FALANTE1_PADRAO,
        help=f'Nome do primeiro falante (padrão: "{FALANTE1_PADRAO}")',
    )
    parser.add_argument(
        "--falante2",
        default=FALANTE2_PADRAO,
        help=f'Nome do segundo falante (padrão: "{FALANTE2_PADRAO}")',
    )

    args = parser.parse_args()
    caminho_audio = Path(args.audio)

    if not caminho_audio.exists():
        print(f"\n❌ Arquivo não encontrado: {caminho_audio}")
        print("   Coloque o arquivo de áudio na pasta audio/ e tente novamente.\n")
        sys.exit(1)

    formatos_suportados = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".mp4", ".webm"}
    if caminho_audio.suffix.lower() not in formatos_suportados:
        print(f"\n⚠️  Formato '{caminho_audio.suffix}' pode não ser suportado.")
        print(f"   Formatos testados: {', '.join(sorted(formatos_suportados))}\n")

    print("\n" + "─" * 60)
    print("🔒 Processamento 100% local — nenhum dado sai do computador.")
    print("─" * 60)

    resultado = transcrever_audio(caminho_audio, args.modelo)

    PASTA_OUTPUT.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_nome = caminho_audio.stem
    prefixo = PASTA_OUTPUT / f"{base_nome}_{timestamp}"

    if args.sem_diarizacao:
        conteudo_txt = gerar_txt_simples(resultado["segments"], caminho_audio.name, args.modelo)
        arquivo_txt = Path(f"{prefixo}_transcricao.txt")
        arquivo_txt.write_text(conteudo_txt, encoding="utf-8")
        print(f"\n📄 Transcrição salva em: {arquivo_txt}")

    else:
        print(f"\n🔍 Identificando falantes ({args.falante1} / {args.falante2})...")
        segmentos_com_falante = detectar_falantes(resultado["segments"], args.falante1, args.falante2)
        blocos = agrupar_por_falante(segmentos_com_falante)

        conteudo_roteiro = gerar_txt_roteiro(blocos, caminho_audio.name, args.modelo, args.falante1, args.falante2)
        arquivo_roteiro = Path(f"{prefixo}_roteiro.txt")
        arquivo_roteiro.write_text(conteudo_roteiro, encoding="utf-8")

        arquivo_texto = Path(f"{prefixo}_texto_corrido.txt")
        arquivo_texto.write_text(resultado["text"].strip(), encoding="utf-8")

        dados_json = gerar_json(resultado, blocos, caminho_audio.name, args.modelo)
        arquivo_json = Path(f"{prefixo}_dados.json")
        arquivo_json.write_text(
            json.dumps(dados_json, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        print(gerar_estatisticas(blocos, resultado))

        print(f"\n📁 Arquivos salvos em output/:")
        print(f"   📄 {arquivo_roteiro.name}    ← roteiro com falantes [REVISAR]")
        print(f"   📄 {arquivo_texto.name}  ← texto corrido")
        print(f"   📊 {arquivo_json.name}       ← dados estruturados (JSON)")

    print("\n⚠️  Revise a identificação de falantes — a diarização automática pode errar.\n")


if __name__ == "__main__":
    main()
