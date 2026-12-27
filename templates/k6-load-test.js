// Template k6 para testes de performance proporcionais ao Tier (T2–T4).
// REGRA: aponte BASE_URL para um ambiente com STUB determinístico de LLM
// (nunca rode teste de carga contra APIs pagas!).
//
// Exemplos de execução:
//   k6 run -e BASE_URL=http://127.0.0.1:8000 -e PROFILE=smoke templates/k6-load-test.js
//   k6 run -e BASE_URL=http://127.0.0.1:8000 -e PROFILE=load  templates/k6-load-test.js
//   k6 run -e BASE_URL=http://127.0.0.1:8000 -e PROFILE=spike templates/k6-load-test.js
//   k6 run -e BASE_URL=http://127.0.0.1:8000 -e PROFILE=soak  templates/k6-load-test.js

import http from "k6/http";
import { check, sleep } from "k6";

const BASE_URL = __ENV.BASE_URL || "http://127.0.0.1:8000";
const ENDPOINT = __ENV.ENDPOINT || "/health/ready";
const PROFILE = __ENV.PROFILE || "smoke";

const profiles = {
  // T2: validação rápida de estabilidade e latência básica
  smoke: {
    stages: [{ duration: "30s", target: 10 }],
  },
  // T3: carga realista sustentada
  load: {
    stages: [
      { duration: "30s", target: 25 },
      { duration: "2m", target: 50 },
      { duration: "30s", target: 0 },
    ],
  },
  // T3+: pico súbito (3–5x) testando rate limit, pools e timeouts
  spike: {
    stages: [
      { duration: "20s", target: 15 },
      { duration: "30s", target: 120 },
      { duration: "30s", target: 15 },
      { duration: "20s", target: 0 },
    ],
  },
  // T4: resistência para pegar memory leak / vazamento de conexões
  soak: {
    stages: [
      { duration: "1m", target: 30 },
      { duration: "15m", target: 30 },
      { duration: "1m", target: 0 },
    ],
  },
};

export const options = {
  ...(profiles[PROFILE] || profiles.smoke),
  thresholds: {
    http_req_failed: ["rate<0.01"], // < 1% de falha
    http_req_duration: ["p(95)<250", "p(99)<600"], // ajuste para seu orçamento de latência
  },
};

http.setResponseCallback(
  PROFILE === "spike"
    ? http.expectedStatuses(200, 429)
    : http.expectedStatuses(200),
);

export default function () {
  const res = http.get(`${BASE_URL}${ENDPOINT}`, { timeout: "5s" });
  check(res, {
    "status 200 (ou 429 esperado sob spike)": (r) =>
      r.status === 200 || (PROFILE === "spike" && r.status === 429),
  });
  sleep(0.3);
}
