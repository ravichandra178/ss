import http from "k6/http";
import { check, sleep } from "k6";
import { Trend } from "k6/metrics";

// Custom metrics
export const error_count = new Trend("error_count");
export const request_duration = new Trend("request_duration");

// Default test function that runs all checks
export default function () {
  // Run all the test functions sequentially
  health_check();
  brand_endpoint();
  list_videos();
  otp_send();
  otp_verify();
  create_plan();
  check_entitlement();
  create_video();
}

// --- Health Check Test ---
export function health_check() {
  const res = http.get(`${BASE_URL}/api/v1/health`);
  const ok = check(res, {
    "status is 200": (r) => r.status === 200,
  });
  error_count.add(ok ? 0 : 1);
  request_duration.add(res.timers.duration);
  sleep(1);
}

// --- Brand Endpoint Test ---
export function brand_endpoint() {
  const res = http.get(`${BASE_URL}/api/v1/brand`);
  const ok = check(res, {
    "status is 200": (r) => r.status === 200,
  });
  error_count.add(ok ? 0 : 1);
  request_duration.add(res.timers.duration);
  sleep(1);
}

// --- Catalog: List videos test ---
export function list_videos() {
  const res = http.get(`${BASE_URL}/api/v1/catalog`);
  const ok = check(res, {
    "status is 200": (r) => r.status === 200,
  });
  error_count.add(ok ? 0 : 1);
  request_duration.add(res.timers.duration);
  sleep(1);
}

// --- Auth: OTP send test ---
export function otp_send() {
  const res = http.post(
    `${BASE_URL}/api/v1/auth/send-otp`,
    JSON.stringify({ contact: "test@example.com" })
  );
  const ok = check(res, {
    "status is 202": (r) => r.status === 202,
  });
  error_count.add(ok ? 0 : 1);
  request_duration.add(res.timers.duration);
  sleep(1);
}

// --- Auth: OTP verify test ---
export function otp_verify() {
  const res = http.post(
    `${BASE_URL}/api/v1/auth/verify-otp`,
    JSON.stringify({ contact: "test@example.com", code: "123456" })
  );
  const ok = check(res, {
    "status is 200": (r) => r.status === 200,
  });
  error_count.add(ok ? 0 : 1);
  request_duration.add(res.timers.duration);
  sleep(1);
}

// --- Billing: Create plan test ---
export function create_plan() {
  const res = http.post(
    `${BASE_URL}/api/v1/billing/plans`,
    JSON.stringify({ name: "Load Test Plan", price_cents: 999, features: ["hd"] })
  );
  const ok = check(res, {
    "status is 201": (r) => r.status === 201,
  });
  error_count.add(ok ? 0 : 1);
  request_duration.add(res.timers.duration);
  sleep(1);
}

// --- Billing: Entitlement check test ---
export function check_entitlement() {
  const res = http.post(
    `${BASE_URL}/api/v1/billing/entitlement/check`,
    JSON.stringify({ user_id: "user_123", video_id: "video_456" })
  );
  const ok = check(res, {
    "status is 200": (r) => r.status === 200,
  });
  error_count.add(ok ? 0 : 1);
  request_duration.add(res.timers.duration);
  sleep(1);
}

// --- Catalog: Create video test ---
export function create_video() {
  const payload = JSON.stringify({
    title: "Load Test Video",
    release_year: 2024,
  });
  const res = http.post(
    `${BASE_URL}/api/v1/catalog`,
    payload,
    {
      headers: { "Content-Type": "application/json" },
    }
  );
  const ok = check(res, {
    "status is 201": (r) => r.status === 201,
  });
  error_count.add(ok ? 0 : 1);
  request_duration.add(res.timers.duration);
  sleep(1);
}

// --- Main test scenario ---
export const options = {
  // Test duration and load
  stages: [
    // Ramp up to 50 VUs over 2 minutes
    { duration: "2m", target: 50 },
    // sustain at 50 VUs for 5 minutes
    { duration: "5m", target: 50 },
    // ramp down over 2 minutes
    { duration: "2m", target: 0 },
  ],
  // thresholds for SLA - use avg for error_count trend, p(95) for request_duration
  thresholds: {
    // avg error count per check must be < 0.1 (i.e., 90% success)
    "error_count": ["avg<0.1"],
    // 95th percentile request duration < 500ms
    "request_duration": ["p(95)<500"],
    // successful health checks must be < 2s
    "http_req_duration": ["p(95)<2000"],
  },
};