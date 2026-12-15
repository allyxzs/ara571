# Changelog

## 1.0.0 — 2026-12-15

- Primeira versão do ARA 571 Comércio Exterior: embarques de importação e
  exportação com etapas/status (cotação → entregue), histórico e atraso;
  conversão de valores pelo câmbio informado pelo usuário; custo landed
  registrado (produto + frete + seguro + taxas informadas) com custo
  unitário e participação de cada componente.
- Interface-objeto de contêiner de carga com selo aduaneiro e mapa-múndi
  em 127.0.0.1:5710; CLI completa; demo 100% offline e determinística.
- Ressalva explícita: não substitui despachante aduaneiro, não classifica
  mercadoria nem calcula tributos de importação.
