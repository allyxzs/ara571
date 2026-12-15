import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from comercio_exterior import core, server  # noqa: E402
from comercio_exterior.web import PAGINA  # noqa: E402


def embarque(**kw):
    base = {"id": "IMP-001", "tipo": "importacao", "produto": "Teclados",
            "origem": "Shenzhen, CN", "destino": "Santos, BR",
            "moeda": "USD", "quantidade": 500, "valor_produto": 10000,
            "frete": 1800, "seguro": 200,
            "taxas": [{"nome": "registrada A", "valor": 600},
                      {"nome": "registrada B", "valor": 400}],
            "cambio": 5.20, "etapa": "transito",
            "previsao_chegada": "2026-12-28"}
    base.update(kw)
    return base


class TestCambio(unittest.TestCase):
    def test_converter(self):
        self.assertEqual(core.converter(100, 5.20), 520.0)

    def test_converter_inverso(self):
        self.assertEqual(core.converter_inverso(520, 5.20), 100.0)

    def test_cambio_invalido(self):
        with self.assertRaises(core.ErroComercio):
            core.converter(100, 0)
        with self.assertRaises(core.ErroComercio):
            core.converter(-1, 5.2)


class TestLanded(unittest.TestCase):
    def test_total_e_unitario(self):
        landed = core.custo_landed(embarque())
        self.assertEqual(landed["total_moeda"], 13000.0)
        self.assertEqual(landed["total_brl"], 67600.0)
        self.assertEqual(landed["custo_unitario_brl"], 135.2)
        self.assertEqual(landed["custo_unitario_moeda"], 26.0)

    def test_componentes_e_participacao(self):
        landed = core.custo_landed(embarque())
        nomes = [c["nome"] for c in landed["componentes"]]
        self.assertEqual(nomes, ["produto", "frete", "seguro",
                                 "taxa: registrada A", "taxa: registrada B"])
        self.assertAlmostEqual(
            sum(c["participacao_pct"] for c in landed["componentes"]),
            100.0, delta=0.3)
        self.assertEqual(landed["componentes"][0]["valor_brl"], 52000.0)

    def test_sem_frete_seguro_taxas(self):
        e = embarque()
        for campo in ("frete", "seguro", "taxas"):
            del e[campo]
        self.assertEqual(core.custo_landed(e)["total_moeda"], 10000.0)


class TestEtapas(unittest.TestCase):
    def test_status_progresso(self):
        s = core.status_embarque(embarque(), "2026-12-15")
        self.assertEqual(s["progresso_pct"], 57)
        self.assertEqual(s["proxima_etapa"], "chegada")
        self.assertEqual(s["dias_para_previsao"], 13)
        self.assertFalse(s["atrasado"])

    def test_atrasado(self):
        s = core.status_embarque(
            embarque(etapa="chegada", previsao_chegada="2026-12-10"),
            "2026-12-15")
        self.assertTrue(s["atrasado"])

    def test_entregue_nao_atrasa(self):
        s = core.status_embarque(
            embarque(etapa="entregue", previsao_chegada="2026-12-10"),
            "2026-12-15")
        self.assertFalse(s["atrasado"])
        self.assertEqual(s["progresso_pct"], 100)
        self.assertIsNone(s["proxima_etapa"])

    def test_avancar_registra_historico_sem_mutar(self):
        e = embarque()
        novo = core.avancar_etapa(e, "2026-12-20")
        self.assertEqual(novo["etapa"], "chegada")
        self.assertEqual(novo["historico"][-1],
                         {"etapa": "chegada", "data": "2026-12-20"})
        self.assertEqual(e["etapa"], "transito")

    def test_avancar_entregue_erro(self):
        with self.assertRaises(core.ErroComercio):
            core.avancar_etapa(embarque(etapa="entregue"))


class TestValidacao(unittest.TestCase):
    def test_erros(self):
        casos = [embarque(tipo="interno"), embarque(moeda="US"),
                 embarque(etapa="voando"), embarque(quantidade=0),
                 embarque(cambio=0), embarque(valor_produto=-5),
                 embarque(taxas=[{"nome": "x"}]),
                 embarque(previsao_chegada="28/12/2026")]
        for caso in casos:
            with self.assertRaises(core.ErroComercio):
                core.validar_embarque(caso)
        e = embarque()
        del e["produto"]
        with self.assertRaises(core.ErroComercio):
            core.validar_embarque(e)

    def test_ids_duplicados_e_lista_vazia(self):
        with self.assertRaises(core.ErroComercio):
            core.analisar({"embarques": [embarque(), embarque()]})
        with self.assertRaises(core.ErroComercio):
            core.analisar({"embarques": []})


class TestDemoGrafico(unittest.TestCase):
    def test_demo_deterministica_e_ressalva(self):
        self.assertEqual(core.demo(), core.demo())
        d = core.demo()
        self.assertIn("não classifica mercadoria", d["ressalva"])
        self.assertIn("despachante aduaneiro", d["ressalva"])
        self.assertEqual(d["resumo"]["total_embarques"], 3)
        self.assertEqual(d["resumo"]["atrasados"], ["IMP-003"])
        # 67600 + 27400*5.6=153440 + 9000*5.2=46800
        self.assertEqual(d["resumo"]["total_landed_brl"], 267840.0)

    def test_grafico_deterministico(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertIn("custo landed", svg)
        self.assertIn("IMP-001", svg)
        caminho = os.path.join(os.path.dirname(__file__), "..",
                               "assets", "grafico.svg")
        with open(caminho, encoding="utf-8") as arq:
            self.assertEqual(arq.read(), svg)

    def test_pagina_conteiner_selo_mapa_ressalva(self):
        for trecho in ("SELO", "ADUANEIRO", "Mapa-múndi", "conteiner",
                       "não substitui despachante aduaneiro",
                       "não classifica mercadoria",
                       "nem calcula tributos de importação", "5710"):
            self.assertIn(trecho, PAGINA)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0),
                                           server.fazer_handler())
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode("utf-8")

    def _post(self, caminho, corpo):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}{caminho}",
            data=json.dumps(corpo).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read().decode("utf-8"))

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara571", "porta": 5710})

    def test_pagina_e_demo(self):
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Comércio Exterior", corpo)
        status, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["resumo"]["total_embarques"], 3)

    def test_post_analisar_converter_avancar(self):
        status, d = self._post("/api/analisar", {"embarques": [embarque()]})
        self.assertEqual(status, 200)
        self.assertEqual(d["embarques"][0]["landed"]["total_brl"], 67600.0)
        _, d = self._post("/api/converter", {"valor": 100, "cambio": 5.2})
        self.assertEqual(d["valor_convertido"], 520.0)
        _, d = self._post("/api/avancar",
                          {"embarque": embarque(), "data": "2026-12-20"})
        self.assertEqual(d["etapa"], "chegada")


if __name__ == "__main__":
    unittest.main()
