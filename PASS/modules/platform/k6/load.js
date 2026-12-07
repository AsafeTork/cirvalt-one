// CIRVALT MODULE
// ID: CV-P01-PASS-5684673b-d296-4ba8-933b-9f14631dc4fc
// DOMAIN: PASS
// PURPOSE: PASS/modules/platform/k6/load.js
// CIRVALT MODULE: CV-PASS-SECTION-d971c213-5d9c-4d33-9985-0a19fcc83613 | Responsabilidade: PASS/modules/platform/k6/load.js. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
import http from 'k6/http';
import { check } from 'k6';

const base = __ENV.BASE_URL || 'http://127.0.0.1:8766';
const profiles = Number(__ENV.PROFILE_COUNT || 1000);
const peakRate = Number(__ENV.PEAK_RATE || 150);

export const options = {
  scenarios: {
    fire: {
      executor: 'ramping-arrival-rate',
      startRate: Math.max(1, Math.round(peakRate * 0.1)),
      timeUnit: '1s',
      preAllocatedVUs: 60,
      maxVUs: 240,
      stages: [
        { target: Math.round(peakRate * 0.1), duration: '15s' },
        { target: Math.round(peakRate * 0.2), duration: '20s' },
        { target: Math.round(peakRate * 0.4), duration: '20s' },
        { target: Math.round(peakRate * 0.7), duration: '20s' },
        { target: peakRate, duration: '20s' },
        { target: 0, duration: '10s' },
      ],
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],
    checks: ['rate>0.99'],
    'http_req_duration{endpoint:ranking}': ['p(95)<800', 'p(99)<1500'],
    'http_req_duration{endpoint:profile}': ['p(95)<800', 'p(99)<1500'],
  },
  summaryTrendStats: ['avg', 'min', 'med', 'max', 'p(90)', 'p(95)', 'p(99)'],
};

export default function () {
  const ranking = http.get(`${base}/v1/ranking`, { tags: { endpoint: 'ranking' } });
  const rankingOk = check(ranking, {
    'ranking responds 200': (r) => r.status === 200,
    'ranking has synthetic entries': (r) => {
      try { const body = r.json(); return body.count === Math.min(profiles, 100) && body.entries[0].display_name.includes('K6 SINTÉTICO'); }
      catch (_) { return false; }
    },
  });
  // Ranking exposes only the first 100 public IDs; resolve the selected ID from that response.
  if (rankingOk) {
    const entries = ranking.json().entries;
    const entry = entries[Math.floor(Math.random() * entries.length)];
    const profile = http.get(`${base}/v1/profiles/${entry.public_id}`, { tags: { endpoint: 'profile' } });
    check(profile, {
      'public profile responds 200': (r) => r.status === 200,
      'public profile is synthetic': (r) => r.json('display_name').includes('K6 SINTÉTICO'),
    });
  }
  if (__ITER % 10 === 0) {
    const health = http.get(`${base}/healthz`, { tags: { endpoint: 'health' } });
    check(health, { 'health responds 200': (r) => r.status === 200 });
  }
}
