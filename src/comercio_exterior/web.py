"""Página do ARA 571: um contêiner de carga com selo aduaneiro e mapa-múndi.

Chapa ondulada verde-petróleo com nervuras, barras de travamento das
portas, número de série estampado, selo aduaneiro redondo girado sobre a
junta das portas e, dentro, o manifesto em papel e o mapa-múndi com as
rotas. Sem CDN, sem fonte externa: tudo inline, só 127.0.0.1.
"""

# Continentes simplificados (polígonos grosseiros, só para situar as rotas).
_MAPA = """
<svg viewBox="0 0 640 320" role="img" aria-label="Mapa-múndi com rotas">
  <rect width="640" height="320" fill="#173f3d"/>
  <g fill="#e8dcc0" stroke="#0f2c2a" stroke-width="1.5">
    <path d="M40 70 L150 45 L205 70 L185 120 L150 135 L140 175 L115 150 L80 145 L55 115 Z"/>
    <path d="M150 180 L195 175 L215 215 L195 285 L170 300 L155 240 L140 205 Z"/>
    <path d="M300 60 L360 45 L380 75 L350 95 L315 90 L295 80 Z"/>
    <path d="M305 110 L370 105 L395 150 L375 225 L340 245 L315 190 L300 145 Z"/>
    <path d="M385 50 L540 35 L585 75 L545 120 L490 115 L470 155 L435 120 L400 105 L380 80 Z"/>
    <path d="M505 205 L575 195 L590 240 L545 265 L510 245 Z"/>
  </g>
  <g fill="none" stroke="#f2b04a" stroke-width="2.5" stroke-dasharray="7 6">
    <path id="rota1" d="M520 105 Q 380 30 205 235"/>
    <path id="rota2" d="M205 235 Q 300 120 330 78"/>
    <path id="rota3" d="M500 118 Q 360 60 215 252"/>
  </g>
  <g font-family="monospace" font-size="12" fill="#f4ead8">
    <circle cx="520" cy="105" r="5" fill="#f2b04a"/><text x="492" y="95">Shenzhen</text>
    <circle cx="205" cy="235" r="5" fill="#e4572e"/><text x="168" y="258">Santos</text>
    <circle cx="330" cy="78" r="5" fill="#f2b04a"/><text x="305" y="68">Hamburgo</text>
    <circle cx="500" cy="118" r="5" fill="#f2b04a"/><text x="478" y="140">Xangai</text>
    <circle cx="215" cy="252" r="5" fill="#e4572e"/><text x="222" y="272">Paranaguá</text>
  </g>
  <circle r="6" fill="#fff3d6"><animateMotion dur="7s" repeatCount="indefinite"
    path="M520 105 Q 380 30 205 235"/></circle>
</svg>
"""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 571 · Comércio Exterior</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: Georgia, 'Times New Roman', serif;
         background:#2b2f2e; color:#26343a; padding:28px 14px 44px; }
  /* o contêiner: chapa ondulada com nervuras verticais */
  .conteiner { max-width:1060px; margin:0 auto; position:relative;
    background:
      repeating-linear-gradient(90deg, #1f6f6b 0 26px, #185653 26px 34px,
        #237a75 34px 60px, #14504c 60px 68px);
    border:10px solid #0f3d3a; border-radius:6px;
    box-shadow:0 24px 50px rgba(0,0,0,.55), inset 0 0 0 3px #2c8a84;
    padding:26px 30px 34px; }
  .conteiner::before, .conteiner::after { /* barras de travamento */
    content:""; position:absolute; top:0; bottom:0; width:14px;
    background:linear-gradient(90deg,#8b9499,#d7dde0 45%,#798287);
    border-left:2px solid #0f3d3a; border-right:2px solid #0f3d3a; }
  .conteiner::before { left:46%; } .conteiner::after { left:52%; }
  .serie { font-family:'Courier New',monospace; color:#f4ead8;
    letter-spacing:3px; font-size:14px; text-shadow:1px 1px 0 #0f3d3a; }
  h1 { margin:6px 0 2px; color:#fff8e7; font-size:38px; letter-spacing:1px;
    text-transform:uppercase; text-shadow:2px 2px 0 #0f3d3a; max-width:78%; }
  .slogan { color:#ffe1a8; font-style:italic; margin:0 0 18px; max-width:70%; }
  /* selo aduaneiro sobre a junta das portas */
  .selo { position:absolute; top:34px; right:44px; width:148px; height:148px;
    border:4px double #b33a1e; border-radius:50%; color:#b33a1e;
    transform:rotate(-13deg); display:flex; flex-direction:column;
    align-items:center; justify-content:center; text-align:center;
    font-family:'Courier New',monospace; font-weight:bold; z-index:3;
    background:rgba(244,234,216,.88); box-shadow:0 3px 8px rgba(0,0,0,.35); }
  .selo b { font-size:17px; letter-spacing:2px; }
  .selo span { font-size:11px; letter-spacing:1px; padding:0 14px; }
  .selo i { font-style:normal; font-size:22px; }
  .dentro { position:relative; z-index:2; display:grid; gap:18px;
    grid-template-columns:1.05fr .95fr; }
  @media (max-width:820px){ .dentro{grid-template-columns:1fr}
    .selo{width:112px;height:112px;top:18px;right:18px} h1{max-width:62%} }
  .papel { background:#f7efdb; border:1px solid #cbbd97; padding:18px 20px;
    box-shadow:3px 4px 0 rgba(15,61,58,.45);
    background-image:repeating-linear-gradient(#f7efdb 0 27px,#eadfc4 27px 28px); }
  .papel h2, .mapa h2 { margin:0 0 10px; font-size:19px;
    text-transform:uppercase; letter-spacing:1px; }
  .mapa { background:#173f3d; border:4px solid #0f2c2a; color:#f4ead8;
    padding:14px; box-shadow:3px 4px 0 rgba(15,61,58,.45); }
  .mapa svg { width:100%; height:auto; display:block; }
  .embarque { border-top:2px dashed #a68d5b; padding:10px 0 4px; }
  .embarque:first-of-type { border-top:none; }
  .embarque b.id { font-family:'Courier New',monospace; background:#26343a;
    color:#ffe1a8; padding:2px 8px; letter-spacing:1px; }
  .rota { font-family:'Courier New',monospace; font-size:14px; }
  .trilha { display:flex; gap:3px; margin:8px 0 4px; }
  .trilha i { flex:1; height:12px; background:#d8c9a3; border:1px solid #a68d5b; }
  .trilha i.feita { background:#1f6f6b; }
  .trilha i.atual { background:#e4572e; }
  .nums { font-family:'Courier New',monospace; font-size:14px; line-height:1.55; }
  .atrasado { color:#b33a1e; font-weight:bold; }
  label { display:block; font-size:14px; margin:8px 0 2px; }
  input { width:100%; padding:7px 9px; font-family:'Courier New',monospace;
    border:1px solid #a68d5b; background:#fffdf4; font-size:15px; }
  .grade { display:grid; grid-template-columns:1fr 1fr; gap:0 14px; }
  button { margin-top:14px; background:#b33a1e; color:#fff8e7; border:none;
    padding:11px 20px; font-family:'Courier New',monospace; font-size:15px;
    letter-spacing:1px; cursor:pointer; box-shadow:3px 3px 0 #0f3d3a; }
  button:active { transform:translate(2px,2px); box-shadow:1px 1px 0 #0f3d3a; }
  #resultado { white-space:pre-wrap; }
  .ressalva { position:relative; z-index:2; margin-top:18px;
    background:#fff3d6; border:2px dashed #b33a1e; color:#7c2712;
    padding:12px 16px; font-size:15px; }
  footer { max-width:1060px; margin:16px auto 0; color:#c9cfcb;
    font-family:'Courier New',monospace; font-size:13px; text-align:center; }
</style>
</head>
<body>
<div class="conteiner">
  <div class="serie">ARA571 · 45G1 · MAX GROSS 30.480 KG · TARA 3.800 KG</div>
  <h1>Comércio Exterior</h1>
  <p class="slogan">Importação, exportação, câmbio e alfândega — o manifesto
     dos seus embarques, lacrado na sua máquina.</p>
  <div class="selo"><span>SELO</span><b>ADUANEIRO</b><i>⚓</i>
    <span>ARA 571 · LOCAL</span></div>

  <div class="dentro">
    <section class="papel">
      <h2>Manifesto de embarques</h2>
      <div id="lista">Carregando o manifesto…</div>
    </section>
    <div>
      <section class="mapa"><h2>Mapa-múndi · rotas</h2>__MAPA__</section>
      <section class="papel" style="margin-top:18px">
        <h2>Custo landed registrado</h2>
        <p class="nums">Some o que você registrou — produto, frete, seguro e
           taxas informadas — e converta pelo câmbio que você informar.</p>
        <div class="grade">
          <div><label>Produto (moeda)</label>
            <input id="produto" type="number" step="any" value="10000"></div>
          <div><label>Quantidade</label>
            <input id="quantidade" type="number" step="any" value="500"></div>
          <div><label>Frete (moeda)</label>
            <input id="frete" type="number" step="any" value="1800"></div>
          <div><label>Seguro (moeda)</label>
            <input id="seguro" type="number" step="any" value="200"></div>
          <div><label>Taxas informadas (moeda)</label>
            <input id="taxas" type="number" step="any" value="1000"></div>
          <div><label>Câmbio informado (BRL/moeda)</label>
            <input id="cambio" type="number" step="any" value="5.20"></div>
        </div>
        <button id="calcular">LACRAR E CALCULAR</button>
        <p class="nums" id="resultado"></p>
      </section>
    </div>
  </div>
  <p class="ressalva"><b>Ressalva:</b> não substitui despachante aduaneiro,
     não classifica mercadoria nem calcula tributos de importação. Câmbio e
     taxas são valores informados por você; nada é buscado na rede.</p>
</div>
<footer>ARA 571 · roda só em 127.0.0.1:5710 · sem rede externa, sem telemetria</footer>
<script>
const brl = v => v.toLocaleString('pt-BR',{style:'currency',currency:'BRL'});
const ETAPAS = ["cotacao","pedido","producao","embarque","transito",
                "chegada","desembaraco","entregue"];
async function carregar() {
  const d = await (await fetch('/api/demo')).json();
  document.getElementById('lista').innerHTML = d.embarques.map(({status:s, landed:l}) => {
    const idx = ETAPAS.indexOf(s.etapa);
    const blocos = ETAPAS.map((e,i) =>
      `<i class="${i<idx?'feita':i===idx?'atual':''}" title="${e}"></i>`).join('');
    return `<div class="embarque">
      <b class="id">${s.id}</b> <span class="rota">${s.rota}</span><br>
      ${s.produto}<br>
      <div class="trilha">${blocos}</div>
      <span class="nums">etapa: <b>${s.etapa_rotulo}</b> (${s.progresso_pct}%)
      ${s.previsao_chegada ? '· previsão ' + s.previsao_chegada : ''}
      ${s.atrasado ? '<span class="atrasado">· ATRASADO</span>' : ''}<br>
      landed: ${l.total_moeda.toLocaleString('pt-BR')} ${l.moeda}
      → <b>${brl(l.total_brl)}</b> · unitário ${brl(l.custo_unitario_brl)}
      (câmbio informado ${l.cambio})</span></div>`;
  }).join('') + `<p class="nums"><b>Total landed registrado:
    ${brl(d.resumo.total_landed_brl)}</b> em ${d.resumo.total_embarques}
    embarques (${d.resumo.importacoes} importações,
    ${d.resumo.exportacoes} exportações)</p>`;
}
document.getElementById('calcular').onclick = async () => {
  const n = id => parseFloat(document.getElementById(id).value) || 0;
  const embarque = {id:'MANUAL', tipo:'importacao', produto:'informado na tela',
    origem:'—', destino:'—', moeda:'USD', quantidade:n('quantidade'),
    valor_produto:n('produto'), frete:n('frete'), seguro:n('seguro'),
    taxas:[{nome:'informadas na tela', valor:n('taxas')}],
    cambio:n('cambio'), etapa:'cotacao'};
  const r = await fetch('/api/analisar', {method:'POST',
    headers:{'Content-Type':'application/json'},
    body:JSON.stringify({embarques:[embarque]})});
  const d = await r.json();
  const out = document.getElementById('resultado');
  if (!r.ok) { out.textContent = 'Erro: ' + d.erro; return; }
  const l = d.embarques[0].landed;
  out.textContent = l.componentes.map(c =>
      `${c.nome}: ${c.valor_moeda} ${l.moeda} = ${brl(c.valor_brl)} (${c.participacao_pct}%)`)
    .join('\\n') + `\\nTOTAL landed: ${brl(l.total_brl)}\\n` +
    `Custo unitário: ${brl(l.custo_unitario_brl)}`;
};
carregar();
</script>
</body>
</html>
""".replace("__MAPA__", _MAPA)
