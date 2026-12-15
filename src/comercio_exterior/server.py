"""Servidor local do ARA 571 — só 127.0.0.1:5710, só stdlib."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA

PORTA = 5710


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, obj):
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            try:
                if self.path == "/":
                    self._enviar(200, PAGINA, "text/html; charset=utf-8")
                elif self.path == "/api/health":
                    self._json(200, {"ok": True, "agente": "ara571",
                                     "porta": PORTA})
                elif self.path == "/api/demo":
                    self._json(200, core.demo())
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except core.ErroComercio as e:
                self._json(400, {"erro": str(e)})

        def do_POST(self):
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
                if tamanho > 1_000_000:
                    raise core.ErroComercio("corpo grande demais")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                if self.path == "/api/analisar":
                    self._json(200, core.analisar(
                        corpo.get("embarques") or corpo,
                        corpo.get("hoje") if isinstance(corpo, dict) else None))
                elif self.path == "/api/converter":
                    if corpo.get("inverso"):
                        valor = core.converter_inverso(
                            corpo["valor"], corpo["cambio"])
                    else:
                        valor = core.converter(corpo["valor"], corpo["cambio"])
                    self._json(200, {"valor_convertido": valor,
                                     "cambio": corpo["cambio"],
                                     "ressalva": core.RESSALVA})
                elif self.path == "/api/avancar":
                    self._json(200, core.avancar_etapa(
                        corpo["embarque"], corpo.get("data")))
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except (core.ErroComercio, KeyError, TypeError, ValueError) as e:
                self._json(400, {"erro": str(e)})

    return Handler


def servir(porta=PORTA):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 571 Comércio Exterior em http://127.0.0.1:{porta} "
          "(Ctrl+C para parar)")
    print(core.RESSALVA)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
