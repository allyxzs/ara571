"""Núcleo do ARA 571 Comércio Exterior.

Organiza embarques de importação e exportação: etapas/status, conversão
de valores com câmbio INFORMADO pelo usuário e custo landed a partir de
valores REGISTRADOS pelo usuário (produto + frete + seguro + taxas
informadas), com custo unitário.

Ressalva: não substitui despachante aduaneiro, não classifica mercadoria
nem calcula tributos de importação. Nenhuma taxa, alíquota ou cotação é
buscada ou presumida — tudo o que entra é digitado por quem usa.
"""
import json
from copy import deepcopy
from datetime import date

VERSAO = "1.0.0"
HOJE_DEMO = date(2026, 12, 15)
RESSALVA = ("Não substitui despachante aduaneiro, não classifica "
            "mercadoria nem calcula tributos de importação. Câmbio e "
            "taxas são valores informados por você.")

ETAPAS = ["cotacao", "pedido", "producao", "embarque",
          "transito", "chegada", "desembaraco", "entregue"]
ROTULOS_ETAPA = {
    "cotacao": "Cotação", "pedido": "Pedido", "producao": "Produção",
    "embarque": "Embarque", "transito": "Em trânsito",
    "chegada": "Chegada", "desembaraco": "Desembaraço",
    "entregue": "Entregue",
}
TIPOS = ("importacao", "exportacao")


class ErroComercio(ValueError):
    pass


def _num(valor, campo, minimo=0.0, estrito=False):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ErroComercio(f"{campo} deve ser número")
    if estrito and not valor > minimo:
        raise ErroComercio(f"{campo} deve ser maior que {minimo}")
    if not estrito and valor < minimo:
        raise ErroComercio(f"{campo} não pode ser negativo")
    return float(valor)


def _data(valor, campo):
    try:
        return date.fromisoformat(str(valor))
    except ValueError:
        raise ErroComercio(f"{campo} deve ser data AAAA-MM-DD: {valor!r}")


def validar_embarque(e):
    if not isinstance(e, dict):
        raise ErroComercio("embarque deve ser um objeto JSON")
    for campo in ("id", "tipo", "produto", "origem", "destino", "moeda",
                  "quantidade", "valor_produto", "cambio", "etapa"):
        if campo not in e:
            raise ErroComercio(f"embarque sem campo obrigatório: {campo}")
    if e["tipo"] not in TIPOS:
        raise ErroComercio(f"tipo deve ser um de {TIPOS}: {e['tipo']!r}")
    moeda = str(e["moeda"]).upper()
    if len(moeda) != 3 or not moeda.isalpha():
        raise ErroComercio(f"moeda deve ter 3 letras (ex.: USD): {e['moeda']!r}")
    if e["etapa"] not in ETAPAS:
        raise ErroComercio(f"etapa desconhecida: {e['etapa']!r} "
                           f"(válidas: {', '.join(ETAPAS)})")
    _num(e["quantidade"], "quantidade", 0, estrito=True)
    _num(e["valor_produto"], "valor_produto")
    _num(e["cambio"], "cambio (BRL por unidade da moeda)", 0, estrito=True)
    for campo in ("frete", "seguro"):
        _num(e.get(campo, 0), campo)
    for taxa in e.get("taxas", []):
        if not isinstance(taxa, dict) or "nome" not in taxa or "valor" not in taxa:
            raise ErroComercio("cada taxa precisa de nome e valor informados")
        _num(taxa["valor"], f"taxa {taxa['nome']!r}")
    if e.get("previsao_chegada"):
        _data(e["previsao_chegada"], "previsao_chegada")
    for item in e.get("historico", []):
        if item.get("etapa") not in ETAPAS:
            raise ErroComercio(f"histórico com etapa desconhecida: {item!r}")
        if item.get("data"):
            _data(item["data"], "data do histórico")
    return e


def converter(valor, cambio):
    """Converte valor na moeda do embarque para BRL pelo câmbio informado."""
    _num(valor, "valor")
    _num(cambio, "cambio", 0, estrito=True)
    return round(float(valor) * float(cambio), 2)


def converter_inverso(valor_brl, cambio):
    """Converte BRL de volta para a moeda, pelo mesmo câmbio informado."""
    _num(valor_brl, "valor_brl")
    _num(cambio, "cambio", 0, estrito=True)
    return round(float(valor_brl) / float(cambio), 2)


def custo_landed(e):
    """Custo landed registrado: produto+frete+seguro+taxas informadas.

    Todos os componentes estão na moeda do embarque; a conversão usa só o
    câmbio informado. Taxas aqui são as que o usuário registrou — o ARA 571
    não calcula tributo nenhum.
    """
    validar_embarque(e)
    cambio = float(e["cambio"])
    componentes = [
        ("produto", float(e["valor_produto"])),
        ("frete", float(e.get("frete", 0))),
        ("seguro", float(e.get("seguro", 0))),
    ] + [(f"taxa: {t['nome']}", float(t["valor"])) for t in e.get("taxas", [])]
    total_moeda = round(sum(v for _, v in componentes), 2)
    total_brl = converter(total_moeda, cambio)
    qtd = float(e["quantidade"])
    return {
        "id": e["id"], "moeda": str(e["moeda"]).upper(), "cambio": cambio,
        "quantidade": e["quantidade"],
        "componentes": [
            {"nome": nome, "valor_moeda": round(v, 2),
             "valor_brl": converter(v, cambio),
             "participacao_pct": round(100 * v / total_moeda, 1)
             if total_moeda else 0.0}
            for nome, v in componentes],
        "total_moeda": total_moeda,
        "total_brl": total_brl,
        "custo_unitario_moeda": round(total_moeda / qtd, 4),
        "custo_unitario_brl": round(total_brl / qtd, 4),
    }


def status_embarque(e, hoje=None):
    validar_embarque(e)
    hoje = _data(hoje, "hoje") if hoje else HOJE_DEMO
    idx = ETAPAS.index(e["etapa"])
    previsao = e.get("previsao_chegada")
    dias = (_data(previsao, "previsao_chegada") - hoje).days if previsao else None
    return {
        "id": e["id"], "tipo": e["tipo"], "produto": e["produto"],
        "rota": f"{e['origem']} → {e['destino']}",
        "etapa": e["etapa"], "etapa_rotulo": ROTULOS_ETAPA[e["etapa"]],
        "progresso_pct": round(100 * idx / (len(ETAPAS) - 1)),
        "etapas_concluidas": ETAPAS[:idx],
        "etapas_pendentes": ETAPAS[idx + 1:],
        "proxima_etapa": ETAPAS[idx + 1] if idx + 1 < len(ETAPAS) else None,
        "previsao_chegada": previsao,
        "dias_para_previsao": dias,
        "atrasado": bool(dias is not None and dias < 0
                         and e["etapa"] != "entregue"),
        "historico": e.get("historico", []),
    }


def avancar_etapa(e, data=None):
    """Devolve cópia do embarque na próxima etapa, com histórico registrado."""
    validar_embarque(e)
    idx = ETAPAS.index(e["etapa"])
    if idx + 1 >= len(ETAPAS):
        raise ErroComercio(f"embarque {e['id']} já está entregue")
    novo = deepcopy(e)
    nova = ETAPAS[idx + 1]
    quando = _data(data, "data").isoformat() if data else HOJE_DEMO.isoformat()
    novo["etapa"] = nova
    novo.setdefault("historico", []).append({"etapa": nova, "data": quando})
    return novo


def analisar(dados, hoje=None):
    embarques = dados["embarques"] if isinstance(dados, dict) else dados
    if not isinstance(embarques, list) or not embarques:
        raise ErroComercio("informe uma lista de embarques não vazia")
    ids = [e.get("id") for e in embarques if isinstance(e, dict)]
    if len(set(ids)) != len(ids):
        raise ErroComercio("ids de embarque duplicados")
    itens = [{"status": status_embarque(e, hoje), "landed": custo_landed(e)}
             for e in embarques]
    por_etapa = {}
    for item in itens:
        por_etapa[item["status"]["etapa"]] = \
            por_etapa.get(item["status"]["etapa"], 0) + 1
    return {
        "hoje": (_data(hoje, "hoje") if hoje else HOJE_DEMO).isoformat(),
        "ressalva": RESSALVA,
        "embarques": itens,
        "resumo": {
            "total_embarques": len(itens),
            "importacoes": sum(1 for i in itens
                               if i["status"]["tipo"] == "importacao"),
            "exportacoes": sum(1 for i in itens
                               if i["status"]["tipo"] == "exportacao"),
            "por_etapa": por_etapa,
            "atrasados": [i["status"]["id"] for i in itens
                          if i["status"]["atrasado"]],
            "total_landed_brl": round(
                sum(i["landed"]["total_brl"] for i in itens), 2),
        },
    }


def dados_demo():
    return {"embarques": [
        {"id": "IMP-001", "tipo": "importacao",
         "produto": "Teclados mecânicos (fictício)",
         "origem": "Shenzhen, CN", "destino": "Santos, BR",
         "moeda": "USD", "quantidade": 500, "valor_produto": 10000,
         "frete": 1800, "seguro": 200,
         "taxas": [{"nome": "despesa registrada A", "valor": 600},
                   {"nome": "despesa registrada B", "valor": 400}],
         "cambio": 5.20, "etapa": "transito",
         "previsao_chegada": "2026-12-28",
         "historico": [{"etapa": "pedido", "data": "2026-11-20"},
                       {"etapa": "embarque", "data": "2026-12-05"},
                       {"etapa": "transito", "data": "2026-12-06"}]},
        {"id": "EXP-002", "tipo": "exportacao",
         "produto": "Café torrado em grãos (fictício)",
         "origem": "Santos, BR", "destino": "Hamburgo, DE",
         "moeda": "EUR", "quantidade": 2000, "valor_produto": 24000,
         "frete": 2600, "seguro": 300,
         "taxas": [{"nome": "despesa registrada C", "valor": 500}],
         "cambio": 5.60, "etapa": "embarque",
         "previsao_chegada": "2027-01-12",
         "historico": [{"etapa": "pedido", "data": "2026-12-01"},
                       {"etapa": "embarque", "data": "2026-12-14"}]},
        {"id": "IMP-003", "tipo": "importacao",
         "produto": "Sensores industriais (fictício)",
         "origem": "Xangai, CN", "destino": "Paranaguá, BR",
         "moeda": "USD", "quantidade": 100, "valor_produto": 7500,
         "frete": 900, "seguro": 150,
         "taxas": [{"nome": "despesa registrada D", "valor": 450}],
         "cambio": 5.20, "etapa": "chegada",
         "previsao_chegada": "2026-12-10",
         "historico": [{"etapa": "transito", "data": "2026-11-25"},
                       {"etapa": "chegada", "data": "2026-12-11"}]},
    ]}


def demo():
    saida = analisar(dados_demo())
    saida["agente"] = "ARA 571 Comércio Exterior"
    saida["versao"] = VERSAO
    return saida


def _esc(texto):
    return (str(texto).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def grafico_svg():
    """Barras do custo landed (BRL) por embarque da demo — determinístico."""
    itens = analisar(dados_demo())["embarques"]
    largura, altura = 720, 380
    maior = max(i["landed"]["total_brl"] for i in itens) or 1
    cores = ["#c8552e", "#1f6f6b", "#d9a441"]
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        '<rect width="720" height="380" fill="#f4ead8"/>',
        '<text x="36" y="42" font-family="monospace" font-size="20" '
        'font-weight="bold" fill="#26343a">ARA 571 · custo landed registrado '
        '(BRL)</text>',
        '<text x="36" y="66" font-family="monospace" font-size="12" '
        'fill="#5b6a70">produto + frete + seguro + taxas informadas, '
        'câmbio informado</text>',
    ]
    for n, item in enumerate(itens):
        y = 100 + n * 82
        total = item["landed"]["total_brl"]
        w = round(430 * total / maior)
        rotulo = f'{item["status"]["id"]} · {item["status"]["rota"]}'
        partes.append(
            f'<text x="36" y="{y}" font-family="monospace" font-size="13" '
            f'fill="#26343a">{_esc(rotulo)}</text>')
        partes.append(
            f'<rect x="36" y="{y + 10}" width="{w}" height="30" '
            f'fill="{cores[n % len(cores)]}"/>')
        # nervuras de contêiner sobre a barra
        for x in range(48, 36 + w, 24):
            partes.append(
                f'<rect x="{x}" y="{y + 10}" width="4" height="30" '
                'fill="#00000022"/>')
        partes.append(
            f'<text x="{44 + w}" y="{y + 31}" font-family="monospace" '
            f'font-size="13" fill="#26343a">R$ {total:,.2f}</text>'
            .replace(",", "X").replace(".", ",").replace("X", "."))
    partes.append(
        '<text x="36" y="362" font-family="monospace" font-size="11" '
        'fill="#5b6a70">não calcula tributos de importação</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


def carregar_json(caminho):
    with open(caminho, encoding="utf-8") as arq:
        return json.load(arq)
