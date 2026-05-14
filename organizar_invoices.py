import os
import shutil
from pathlib import Path
from datetime import datetime

# ─────────────────────────────────────────────
# CONFIGURAÇÃO
# ─────────────────────────────────────────────
PASTA_ORIGEM = r"G:\Drives compartilhados\Controladoria\Financeiro\Travelex Bank\Invoices"
MODO_SIMULACAO = True  # True = só mostra o que faria, sem mover nada
                       # False = executa de verdade
GERAR_LOG = True       # Salva um .txt com o resumo na pasta raiz
# ─────────────────────────────────────────────

def organizar_pdfs(pasta: str, simular: bool, gerar_log: bool):
    origem = Path(pasta)

    if not origem.exists():
        print(f"❌ Pasta não encontrada: {pasta}")
        return

    # Busca PDFs apenas na raiz (ignora subpastas já existentes)
    pdfs = [f for f in origem.iterdir() if f.is_file() and f.suffix.lower() == ".pdf"]

    if not pdfs:
        print("⚠️  Nenhum PDF encontrado na pasta raiz.")
        return

    print(f"{'[SIMULAÇÃO] ' if simular else ''}Processando {len(pdfs)} arquivo(s)...\n")

    log_linhas = []
    movidos = 0
    erros = 0

    for pdf in sorted(pdfs):
        try:
            timestamp = pdf.stat().st_mtime
            data = datetime.fromtimestamp(timestamp)
            nome_pasta = data.strftime("%Y-%m")
            pasta_destino = origem / nome_pasta
            destino = pasta_destino / pdf.name

            # Evita sobrescrever arquivo com mesmo nome
            if destino.exists() and not simular:
                base = pdf.stem
                ext = pdf.suffix
                contador = 1
                while destino.exists():
                    destino = pasta_destino / f"{base}_{contador}{ext}"
                    contador += 1

            linha = f"{pdf.name}  →  {nome_pasta}/{destino.name}"
            print(f"  {linha}")
            log_linhas.append(linha)

            if not simular:
                pasta_destino.mkdir(exist_ok=True)
                shutil.move(str(pdf), str(destino))

            movidos += 1

        except Exception as e:
            msg = f"❌ Erro em {pdf.name}: {e}"
            print(f"  {msg}")
            log_linhas.append(msg)
            erros += 1

    # Resumo
    print(f"\n{'─'*55}")
    resumo = []
    if simular:
        resumo.append(f"SIMULAÇÃO — {movidos} arquivo(s) seriam movidos.")
        resumo.append("Para executar, altere MODO_SIMULACAO = False")
    else:
        resumo.append(f"Concluído — {movidos} arquivo(s) movidos com sucesso.")
    if erros:
        resumo.append(f"{erros} erro(s) encontrado(s).")

    for r in resumo:
        print(r)

    # Log em arquivo
    if gerar_log and not simular:
        agora = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_path = origem / f"_log_organizacao_{agora}.txt"
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(f"Organização executada em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
            f.write(f"Total movidos: {movidos} | Erros: {erros}\n")
            f.write("─" * 55 + "\n")
            f.write("\n".join(log_linhas))
        print(f"\n📄 Log salvo em: {log_path.name}")

if __name__ == "__main__":
    organizar_pdfs(PASTA_ORIGEM, MODO_SIMULACAO, GERAR_LOG)
    input("\nPressione Enter para fechar...")
