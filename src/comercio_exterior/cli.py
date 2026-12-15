"""CLI do ARA 571 Comércio Exterior."""
import argparse
import json
import sys

from . import core, server


def _imprimir(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara571",
        description="ARA 571 Comércio Exterior — importação, exportação, "
                    "câmbio informado e custo landed registrado, 100% local. "
                    + core.RESSALVA)
    p.add_argument("--version", action="version",
                   version=f"ara571 {core.VERSAO}")
    sub = p.add_subparsers(dest="comando")

    sub.add_parser("demo", help="demonstração determinística offline")
    g = sub.add_parser("grafico", help="gera o SVG do custo landed da demo")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="sobe a interface web local (5710)")
    s.add_argument("--porta", type=int, default=server.PORTA)

    a = sub.add_parser("analisar",
                       help="analisa embarques de um arquivo JSON")
    a.add_argument("arquivo", help="JSON {embarques: [...]} ou lista")
    a.add_argument("--hoje", default=None, help="AAAA-MM-DD (padrão: demo)")

    c = sub.add_parser("converter",
                       help="converte valor pelo câmbio informado")
    c.add_argument("--valor", type=float, required=True)
    c.add_argument("--cambio", type=float, required=True,
                   help="BRL por unidade da moeda, informado por você")
    c.add_argument("--inverso", action="store_true",
                   help="converte de BRL para a moeda")

    v = sub.add_parser("avancar", help="avança a etapa de um embarque")
    v.add_argument("arquivo", help="JSON {embarques: [...]}")
    v.add_argument("--id", required=True, help="id do embarque")
    v.add_argument("--data", default=None, help="AAAA-MM-DD")

    args = p.parse_args(argv)
    try:
        if args.comando in (None, "demo"):
            _imprimir(core.demo())
        elif args.comando == "grafico":
            with open(args.arquivo, "w", encoding="utf-8") as arq:
                arq.write(core.grafico_svg())
            print(f"gráfico gravado em {args.arquivo}")
        elif args.comando == "serve":
            server.servir(args.porta)
        elif args.comando == "analisar":
            _imprimir(core.analisar(core.carregar_json(args.arquivo),
                                    args.hoje))
        elif args.comando == "converter":
            valor = (core.converter_inverso(args.valor, args.cambio)
                     if args.inverso
                     else core.converter(args.valor, args.cambio))
            _imprimir({"valor": args.valor, "cambio": args.cambio,
                       "inverso": args.inverso,
                       "valor_convertido": valor,
                       "ressalva": core.RESSALVA})
        elif args.comando == "avancar":
            dados = core.carregar_json(args.arquivo)
            embarques = dados["embarques"] if isinstance(dados, dict) else dados
            alvo = next((e for e in embarques if e.get("id") == args.id), None)
            if alvo is None:
                raise core.ErroComercio(f"embarque não encontrado: {args.id}")
            _imprimir(core.avancar_etapa(alvo, args.data))
    except (core.ErroComercio, OSError, KeyError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
