import argparse
import json
import os
import random
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

BASE = Path(__file__).parent
FRASES = BASE / "frases.json"
POSTADAS = BASE / "postadas.json"
LIMITE = 280


def carregar(caminho, padrao):
    if caminho.exists():
        return json.loads(caminho.read_text(encoding="utf-8"))
    return padrao


def elegiveis(frases, postadas_ids):
    hoje = date.today()
    ok = [
        f for f in frases
        if not f.get("revisar")
        and len(f["texto"]) <= LIMITE
        and f["id"] not in postadas_ids
    ]
    do_dia = [
        f for f in ok
        if hoje.month in f.get("meses", [])
        or hoje.strftime("%m-%d") in f.get("datas", [])
    ]
    return do_dia or ok


def escolher(frases, postadas):
    ids = {p["id"] for p in postadas["postadas"]}
    candidatas = elegiveis(frases, ids)
    if not candidatas and ids:
        print("banco esgotado, começando ciclo novo")
        postadas["postadas"] = []
        candidatas = elegiveis(frases, set())
    if not candidatas:
        return None
    return random.choice(candidatas)


def postar(texto):
    import tweepy

    faltando = [
        nome for nome in (
            "X_API_KEY", "X_API_KEY_SECRET",
            "X_ACCESS_TOKEN", "X_ACCESS_TOKEN_SECRET",
        ) if not os.environ.get(nome)
    ]
    if faltando:
        sys.exit(f"faltam variáveis de ambiente: {', '.join(faltando)}")

    cliente = tweepy.Client(
        bearer_token=os.environ.get("X_BEARER_TOKEN") or None,
        consumer_key=os.environ["X_API_KEY"],
        consumer_secret=os.environ["X_API_KEY_SECRET"],
        access_token=os.environ["X_ACCESS_TOKEN"],
        access_token_secret=os.environ["X_ACCESS_TOKEN_SECRET"],
    )
    resposta = cliente.create_tweet(text=texto)
    return str(resposta.data["id"])


def main():
    parser = argparse.ArgumentParser(description="posta 1 frase no x, às vezes")
    parser.add_argument("--post", action="store_true",
                        help="posta de verdade (sem isso é dry-run)")
    parser.add_argument("--chance", type=float,
                        default=float(os.environ.get("POST_CHANCE", "0.4")),
                        help="probabilidade de postar nesta execução, 0 a 1")
    parser.add_argument("--ignore-chance", action="store_true",
                        help="ignora a chance (pra testar)")
    args = parser.parse_args()

    if not args.ignore_chance and random.random() > args.chance:
        print(f"pulando desta vez (chance {args.chance:.0%}), até a próxima")
        return

    frases = carregar(FRASES, [])
    postadas = carregar(POSTADAS, {"postadas": []})
    frase = escolher(frases, postadas)
    if frase is None:
        print("nenhuma frase elegível, nada a postar")
        return

    texto = frase["texto"].lower()

    if not args.post:
        print(f"[dry-run] postaria: {texto}")
        print(f"[dry-run] id {frase['id']}, {len(texto)} caracteres, "
              f"{len(postadas['postadas'])} já postadas de {len(frases)}")
        return

    atraso = random.uniform(0, float(os.environ.get("MAX_DELAY_MINUTES", "0")))
    if atraso:
        print(f"esperando {atraso:.0f} min pra variar o horário")
        time.sleep(atraso * 60)

    tweet_id = postar(texto)
    postadas["postadas"].append({
        "id": frase["id"],
        "tweet_id": tweet_id,
        "postado_em": datetime.now(timezone.utc).isoformat(),
    })
    POSTADAS.write_text(
        json.dumps(postadas, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"postado: {texto} (tweet {tweet_id})")


if __name__ == "__main__":
    main()
