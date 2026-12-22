import hashlib
import json
import os
import re
import sys
import unicodedata

# 1. Lista das 9 âncoras obrigatórias do seu fluxo
ANCORAS = [
    "Laercio Goes Parejo",
    "5070081687",
    "44.294.512/0001-83",
    "B5690EEEBB952194",
    "SN6969509",
    "0x0000051F",
    "https://github.com",
    "b345917",
    "d272e9f",
]


def normalizar_texto(texto: str) -> str:
  """Remove acentos e padroniza para letras minúsculas."""
  texto = unicodedata.normalize("NFD", texto)
  texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
  return texto.replace("\r\n", "\n").lower()


def preparar_ambiente_teste(caminho_manifesto: str):
  """Cria um arquivo JSON de exemplo caso ele ainda não exista."""
  os.makedirs(os.path.dirname(caminho_manifesto), exist_ok=True)
  if not os.path.exists(caminho_manifesto):
    dados_exemplo = {
        "sistema": "CEABAS Core Hybrid V46",
        "responsavel": "Laercio Goes Parejo",
        "registro_crea": "5070081687",
        "cnpj": "44.294.512/0001-83",
        "repositorio": (
            "https://github.com"
        ),
        "bancada_fisica": {
            "identificador": "BANCADA N02",
            "serial": "SN6969509",
            "offset_hex": "0x0000051F",
            "token_hardware": "B5690EEEBB952194",
        },
        "commits_referencia": {
            "base": "b345917",
            "secundario": "d272e9f",
            "head": "917a872",
        },
    }
    with open(caminho_manifesto, "w", encoding="utf-8") as f:
      json.dump(dados_exemplo, f, indent=2, ensure_ascii=False)
    print(f"[INFO] Arquivo de teste criado em: {caminho_manifesto}\n")


def executar_auditoria(
    caminho_manifesto="dados/manifesto_v46.json", exigir_head=True
):
  preparar_ambiente_teste(caminho_manifesto)

  # Leitura dos bytes brutos do arquivo
  with open(caminho_manifesto, "rb") as f:
    raw_bytes = f.read()

  data = json.loads(raw_bytes.decode("utf-8"))

  # Validação dos campos estruturais obrigatórios
  campos_obrigatorios = (
      data.get("sistema"),
      data.get("bancada_fisica", {}).get("identificador"),
      data.get("bancada_fisica", {}).get("offset_hex"),
  )
  if not all(campos_obrigatorios):
    sys.exit("FALHA: Um ou mais campos obrigatórios estão ausentes no JSON.")

  # Canonicalização do JSON (ordena chaves e remove espaços extras)
  canonico = json.dumps(
      data, sort_keys=True, separators=(",", ":"), ensure_ascii=False
  )
  blob_normalizado = normalizar_texto(canonico)

  # Verificação das 9 âncoras
  faltantes = [
      ancora for ancora in ANCORAS if normalizar_texto(ancora) not in blob_normalizado
  ]
  if faltantes:
    sys.exit(f"FALHA 9/9: Âncoras ausentes -> {', '.join(faltantes)}")

  # Verificação do HEAD 917a872
  if exigir_head:
    if not re.search(r"(^|[^a-z0-9])917a872([^a-z0-9]|$)", blob_normalizado):
      sys.exit("FALHA HEAD: Referência 917a872 ausente.")

  # Cálculo dos hashes criptográficos
  resultado = {
      "status": "VERIFIED_GOLD_LOCK",
      "ancoras_validadas": "9/9",
      "arquivo_origem": caminho_manifesto,
      "sha256_bruto": hashlib.sha256(raw_bytes).hexdigest(),
      "sha256_canonico": hashlib.sha256(canonico.encode("utf-8")).hexdigest(),
      "sha512_canonico": hashlib.sha512(canonico.encode("utf-8")).hexdigest(),
  }

  caminho_saida = "dados/auditoria_v46.json"
  with open(caminho_saida, "w", encoding="utf-8") as out_f:
    json.dump(resultado, out_f, indent=2, ensure_ascii=False)

  print("=== AUDITORIA CONCLUÍDA COM SUCESSO ===")
  print(json.dumps(resultado, indent=2, ensure_ascii=False))
  print(f"\n[OK] Relatório salvo em: {caminho_saida}")


if __name__ == "__main__":
  executar_auditoria()
