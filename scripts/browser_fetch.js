var UNIVERSE = {
    US: "AAPL MSFT NVDA AMZN GOOGL META AVGO TSLA BRK-B LLY JPM V UNH XOM MA JNJ PG HD COST ABBV MRK ORCL CVX WMT BAC KO PEP NFLX ADBE CRM AMD TMO LIN MCD CSCO ACN ABT WFC DHR DIS INTU TXN QCOM CAT VZ AMGN IBM PM NEE GE UNP SPGI LOW HON AMAT ISRG RTX GS BKNG PFE NOW T COP ELV BLK SYK PLD MDT TJX LMT MS DE ADP VRTX CB MMC GILD REGN ADI LRCX MU SCHW C BMY PANW SBUX MO SO KLAC DUK UPS NKE INTC CVS CI ZTS BA PYPL MDLZ ICE CME SHW ANET CMG FDX GD TGT EOG PGR MCK APD EMR ORLY UBER ABNB PLTR CRWD",
    EU: "ASML.AS SAP.DE NOVO-B.CO MC.PA NESN.SW ROG.SW NOVN.SW AZN.L SHEL.L OR.PA TTE.PA SIE.DE HSBA.L RMS.PA ULVR.L SAN.PA ALV.DE AIR.PA SU.PA DTE.DE BP.L GSK.L RIO.L UBSG.SW ZURN.SW ABBN.SW CFR.SW SAN.MC IBE.MC ITX.MC BBVA.MC ENEL.MI ISP.MI UCG.MI RACE.MI ENI.MI BNP.PA CS.PA AI.PA EL.PA KER.PA DG.PA SAF.PA BN.PA MBG.DE BMW.DE VOW3.DE BAS.DE BAYN.DE MUV2.DE DB1.DE IFX.DE ADS.DE RWE.DE EOAN.DE DHL.DE MRK.DE HEN3.DE DBK.DE INGA.AS PRX.AS AD.AS HEIA.AS PHIA.AS ADYEN.AS NOKIA.HE NDA-FI.HE ERIC-B.ST VOLV-B.ST ATCO-A.ST INVE-B.ST EQNR.OL DSV.CO VOD.L LSEG.L BATS.L DGE.L REL.L BARC.L LLOY.L GLEN.L NG.L RR.L CPG.L PRU.L",
    JP: "7203.T 6758.T 8306.T 6861.T 9984.T 9983.T 8035.T 6501.T 9432.T 8316.T 4063.T 6098.T 7974.T 8058.T 8001.T 6367.T 4502.T 7267.T 6902.T 6954.T 8766.T 4568.T 6273.T 7741.T 6981.T 8031.T 9433.T 4519.T 6702.T 7011.T 8411.T 2914.T 6594.T 4661.T",
    CA_AU: "RY.TO TD.TO SHOP.TO ENB.TO CNR.TO CP.TO BMO.TO BNS.TO CNQ.TO TRI.TO ATD.TO BHP.AX CBA.AX CSL.AX NAB.AX WBC.AX ANZ.AX WES.AX MQG.AX RIO.AX",
};

// Läuft im Browser auf https://query1.finance.yahoo.com (gleiche Herkunft, öffentliche Endpunkte).
// Ergebnis: window.__D im Format von data.json. Danach in Stücken exportieren.
var TYPES = 'trailingTotalRevenue,trailingNetIncome,trailingFreeCashFlow,trailingOperatingIncome,annualTotalRevenue,annualTotalDebt,annualStockholdersEquity';
var D = { meta: {}, reg: {}, F: {}, P: {} }, syms = [];
for (var k in UNIVERSE) UNIVERSE[k].split(' ').forEach(function (s) { syms.push(s); D.reg[s] = k; });
for (var b = 0; b < syms.length; b += 20) {
  var j = await fetch('/v7/finance/spark?symbols=' + encodeURIComponent(syms.slice(b, b + 20).join(',')) + '&range=1y&interval=1d').then(function (r) { return r.json(); });
  (j.spark.result || []).forEach(function (x) {
    var R = x.response && x.response[0]; if (!R || !R.timestamp) return;
    var cl = R.indicators.quote[0].close, ts = R.timestamp, c = [], t = [];
    for (var i = 0; i < cl.length; i++) if (cl[i] != null) { c.push(Number(cl[i].toPrecision(5))); t.push(ts[i]); }
    if (c.length < 150) return;
    D.meta[x.symbol] = { n: R.meta.shortName || R.meta.longName || x.symbol, cur: R.meta.currency, time: R.meta.regularMarketTime };
    var dd = t.map(function (v, i) { return i ? Math.round((v - t[i - 1]) / 86400) : 0; });
    D.P[x.symbol] = { c: c, t0: t[0], t1: t[t.length - 1], d: dd };
  });
}
function L(a) { return a && a.length ? a[a.length - 1] : null; }
function r3(x) { return (x == null || !isFinite(x)) ? null : Math.round(x * 1000) / 1000; }
async function one(s) {
  try {
    var j = await fetch('/ws/fundamentals-timeseries/v1/finance/timeseries/' + encodeURIComponent(s) + '?type=' + TYPES + '&period1=1577836800&period2=' + (Math.floor(Date.now() / 1000) + 86400 * 400)).then(function (r) { return r.json(); });
    var o = {};
    (j.timeseries.result || []).forEach(function (x) {
      var t = x.meta.type[0], arr = (x[t] || []).filter(function (v) { return v && v.reportedValue; });
      arr.sort(function (a, b) { return a.asOfDate < b.asOfDate ? -1 : 1; });
      o[t] = arr.map(function (v) { return [v.asOfDate, v.reportedValue.raw]; });
    });
    var rev = L(o.trailingTotalRevenue), ni = L(o.trailingNetIncome), fcf = L(o.trailingFreeCashFlow), opi = L(o.trailingOperatingIncome);
    var ar = o.annualTotalRevenue || [], eq = L(o.annualStockholdersEquity), debt = L(o.annualTotalDebt), R = rev ? rev[1] : null;
    D.F[s] = {
      nm: R && ni ? r3(ni[1] / R) : null, om: R && opi ? r3(opi[1] / R) : null, fm: R && fcf ? r3(fcf[1] / R) : null,
      roe: eq && ni && eq[1] > 0 ? r3(ni[1] / eq[1]) : (eq && eq[1] <= 0 ? -9 : null),
      de: eq && eq[1] > 0 ? r3((debt ? debt[1] : 0) / eq[1]) : (eq ? 99 : null),
      g: ar.length >= 2 && ar[ar.length - 2][1] > 0 ? r3(ar[ar.length - 1][1] / ar[ar.length - 2][1] - 1) : null,
      d: rev ? rev[0] : (eq ? eq[0] : null)
    };
  } catch (e) {}
}
var list = Object.keys(D.P);
for (var i = 0; i < list.length; i += 8) await Promise.all(list.slice(i, i + 8).map(one));
Object.keys(D.reg).forEach(function (s) { if (!D.P[s]) delete D.reg[s]; });
D.asof = new Date().toISOString().replace(/\.\d+Z$/, 'Z');
window.__D = D; window.__K = Object.keys(D.P);
({ prices: list.length, fundamentals: Object.keys(D.F).length, of: syms.length, asof: D.asof })
