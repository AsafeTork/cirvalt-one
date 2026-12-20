const L = .40, b = .04, h = .02, F = 25 * 9.80665;
const mats = [
  ["S320", 7850, 210e9],
  ["304L", 7900, 200e9],
  ["316L", 8000, 200e9],
  ["6060-T6", 2700, 69e9]
];

const I = (b,h) => b*h**3/12;
const ref = (E,h) => F*L**3/(3*E*I(b,h));

function quad(E,h,n) {
  let sum = 0;
  for (let i=0; i<n; i++) {
    const x = (i+.5)*L/n;
    sum += F*(L-x)**2/(E*I(b,h))*L/n;
  }
  return sum;
}

const report = mats.map(([id,rho,E]) => {
  const d = ref(E,h);
  const err = n => 100*Math.abs(quad(E,h,n)/d-1);
  return {
    id,
    massKg: +(rho*L*b*h).toFixed(4),
    refCm: +(100*d).toFixed(6),
    num40Cm: +(100*quad(E,h,40)).toFixed(6),
    errorPct: [10,20,40].map(n=>+err(n).toFixed(6)),
    minCm: +(100*ref(E*1.05,h*1.05)).toFixed(6),
    maxCm: +(100*ref(E*.95,h*.95)).toFixed(6)
  };
});
console.log(JSON.stringify({
  F, I:I(b,h),
  maxBendingMPa:F*L*h/2/I(b,h)/1e6,
  report,
  criteria:report.every(m=>
    m.errorPct[2]<.1 &&
    m.errorPct[2]<m.errorPct[1] &&
    m.errorPct[1]<m.errorPct[0])
}, null, 2));
