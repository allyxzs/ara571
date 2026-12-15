# ARA 571 · Comércio Exterior

![Demo do ARA 571](assets/demo.gif)

<img src="assets/logo.svg" width="120" align="right" alt="Logo do ARA 571: contêiner com selo aduaneiro">

**ARA 571 · Comércio Exterior — importação, exportação, câmbio e alfândega (família ARA 5xx)**

> O manifesto dos seus embarques, lacrado na sua máquina: etapas, câmbio
> informado e custo landed registrado, sem mandar nada para a nuvem.

A interface é um **contêiner de carga** de chapa ondulada verde-petróleo,
com barras de travamento das portas, número de série estampado, um **selo
aduaneiro** redondo sobre a junta das portas e, dentro, o manifesto em
papel ao lado do **mapa-múndi** com as rotas tracejadas.

> ⚠️ **Ressalva:** o ARA 571 **não substitui despachante aduaneiro, não
> classifica mercadoria nem calcula tributos de importação**. Câmbio e
> taxas são valores **informados por você** — nenhuma cotação, alíquota ou
> classificação é buscada ou presumida pelo programa.

## O que faz

- **Embarques e etapas/status** — importações e exportações acompanhadas
  pelas etapas cotação → pedido → produção → embarque → em trânsito →
  chegada → desembaraço → entregue, com progresso, próxima etapa,
  histórico datado, previsão de chegada e sinalização de atraso.
- **Câmbio informado pelo usuário** — conversão moeda → BRL (e o caminho
  inverso) usando só a cotação que você digitar.
- **Custo landed registrado** — produto + frete + seguro + **taxas
  informadas**, com participação percentual de cada componente, total em
  BRL e **custo unitário** (total ÷ quantidade).
- **Resumo da carteira** — total de embarques, importações × exportações,
  contagem por etapa, atrasados e total landed registrado em BRL.

Tudo local e privado: servidor só em `127.0.0.1:5710`, só biblioteca
padrão do Python, zero dependências, sem CDN e sem telemetria.

![Print da interface](assets/print.png)

## Demo (saída real, determinística)

```console
$ ./bin/ara571 demo
```

Dados fictícios fixos, data de referência 2026-12-15:

| Embarque | Rota | Etapa | Landed registrado | Unitário |
|---|---|---|---|---|
| IMP-001 | Shenzhen, CN → Santos, BR | Em trânsito (57%) | US$ 13.000 → R$ 67.600,00 | R$ 135,20 |
| EXP-002 | Santos, BR → Hamburgo, DE | Embarque (43%) | € 27.400 → R$ 153.440,00 | R$ 76,72 |
| IMP-003 | Xangai, CN → Paranaguá, BR | Chegada (71%), **atrasado** | US$ 9.000 → R$ 46.800,00 | R$ 468,00 |

Resumo da demo: 3 embarques (2 importações, 1 exportação),
**total landed registrado de R$ 267.840,00**, atrasados: `IMP-003`.
O IMP-001, por exemplo, soma produto US$ 10.000 + frete US$ 1.800 +
seguro US$ 200 + taxas informadas US$ 1.000 = US$ 13.000, convertidos
pelo câmbio informado de 5,20.

![Gráfico do custo landed](assets/grafico.svg)

O gráfico acima é gerado pelo próprio código (`./bin/ara571 grafico`),
byte a byte determinístico — o `make check` confere com `diff`.

## Como rodar

Requer Python 3.10+ (só biblioteca padrão).

```console
./bin/ara571 serve                                  # http://127.0.0.1:5710
./bin/ara571 demo                                   # demonstração offline
./bin/ara571 analisar exemplo/embarques.json --hoje 2026-12-15
./bin/ara571 converter --valor 100 --cambio 5.20    # → 520.0
./bin/ara571 converter --valor 520 --cambio 5.20 --inverso
./bin/ara571 avancar exemplo/embarques.json --id IMP-001 --data 2026-12-20
./bin/ara571 grafico assets/grafico.svg
./bin/ara571 --version
```

### Formato do arquivo de embarques

```json
{"embarques": [{
  "id": "IMP-001", "tipo": "importacao",
  "produto": "Teclados mecânicos (fictício)",
  "origem": "Shenzhen, CN", "destino": "Santos, BR",
  "moeda": "USD", "quantidade": 500, "valor_produto": 10000,
  "frete": 1800, "seguro": 200,
  "taxas": [{"nome": "despesa registrada A", "valor": 600}],
  "cambio": 5.20, "etapa": "transito",
  "previsao_chegada": "2026-12-28",
  "historico": [{"etapa": "embarque", "data": "2026-12-05"}]
}]}
```

`tipo` é `importacao` ou `exportacao`; `etapa` é uma de `cotacao`,
`pedido`, `producao`, `embarque`, `transito`, `chegada`, `desembaraco`,
`entregue`. Todos os valores monetários estão na moeda do embarque e o
`cambio` é BRL por unidade da moeda, informado por você.

## API local

| Método | Rota | Descrição |
|---|---|---|
| GET | `/` | Interface do contêiner com selo e mapa-múndi |
| GET | `/api/health` | `{"ok": true, "agente": "ara571", "porta": 5710}` |
| GET | `/api/demo` | Análise completa da demo determinística |
| POST | `/api/analisar` | `{"embarques": [...], "hoje": "AAAA-MM-DD"}` |
| POST | `/api/converter` | `{"valor": 100, "cambio": 5.20, "inverso": false}` |
| POST | `/api/avancar` | `{"embarque": {...}, "data": "AAAA-MM-DD"}` |

## Testes

```console
make check   # unittest + demo + analisar no exemplo + diff do gráfico
```

19 testes cobrindo conversão de câmbio (ida e volta), custo landed e
unitário, participação dos componentes, etapas/progresso/atraso, avanço
com histórico, validações, demo e gráfico determinísticos, a página
(contêiner, selo, mapa, ressalva) e o servidor (health, demo e os POSTs).

## Privacidade

Nada sai da sua máquina: sem rede externa, sem contas, sem telemetria.
Seus embarques, valores e câmbio ficam nos seus arquivos e no servidor
local em `127.0.0.1:5710`.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
