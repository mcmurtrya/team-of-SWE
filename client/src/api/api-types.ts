/**
 * Named aliases for `openapi-schema.ts` (FastAPI is the contract source of truth).
 * Express serves `/api/*` as a proxy; paths in the schema are the Python routes (no `/api` prefix).
 */
export type { components, operations, paths } from "./openapi-schema";

import type { components } from "./openapi-schema";

export type ThreadSummary = components["schemas"]["ThreadSummaryOut"];
export type MessageRow = components["schemas"]["MessageRowOut"];
export type ThreadMessagesResponse = components["schemas"]["ThreadMessagesResponse"];
export type ThreadsListResponse = components["schemas"]["ThreadsListResponse"];
export type FeaturesResponse = components["schemas"]["FeaturesResponse"];
export type ChatRequestBody = components["schemas"]["ChatRequest"];
export type PmReportRequestBody = components["schemas"]["PmReportRequest"];
export type PmReportResponseBody = components["schemas"]["PmReportResponse"];
