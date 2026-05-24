export interface HealthResponse {
  status: string;
  environment: string;
  project_id: string;
  bigquery_table: string;
  gemini_model: string;
  services: Record<string, string>;
}

export interface QueryResponse {
  question: string;
  intent: string;
  sql: string;
  answer: string;
  columns: string[];
  rows: Record<string, unknown>[];
  row_count: number;
  validation_notes: string[];
  error: string | null;
}

export interface VoiceQueryResponse extends QueryResponse {
  transcript: string;
  audio_base64: string;
  audio_content_type: string;
}

export interface SchemaResponse {
  tables: {
    full_name: string;
    row_count: number | null;
    columns: {
      name: string;
      type: string;
      mode: string;
      sample_values: string[];
    }[];
  }[];
}
