export interface Job {
  id: string;
  filename: string;
  file_type: 'audio' | 'video';
  status: 'pending' | 'processing' | 'completed' | 'failed';
  duration_seconds?: number;
  error_message?: string;
  created_at: string;
  analyzed_at?: string;
  detections?: Detection[];
}

export interface Detection {
  id: number;
  job_id: string;
  category: 'hate_speech' | 'nudity' | 'violence' | 'threat';
  confidence: number;
  timestamp_start: number;
  timestamp_end: number;
  transcript_snippet?: string;
  frame_number?: number;
  bounding_box?: string;
  severity: 'low' | 'medium' | 'high';
  created_at: string;
}

export interface JobListItem {
  id: string;
  filename: string;
  file_type: 'audio' | 'video';
  status: string;
  created_at: string;
  detection_count: number;
  hate_speech_count: number;
  nudity_count: number;
  violence_count: number;
  threat_count: number;
}

export interface UploadResponse {
  job_id: string;
  filename: string;
  status: string;
  created_at: string;
}

export interface WaveformData {
  data: number[];
  sample_rate: number;
}

export interface Settings {
  id: number;
  language: string;
  threshold_hate_speech: number;
  threshold_nudity: number;
  threshold_violence: number;
  threshold_threat: number;
  updated_at: string;
}

export interface Insights {
  total_files: number;
  total_detections: number;
  detections_by_category: {
    hate_speech: number;
    nudity: number;
    violence: number;
    threat: number;
  };
  most_common_category?: string;
  detections_by_severity: {
    low: number;
    medium: number;
    high: number;
  };
  avg_confidence: number;
}

export interface UploadProgress {
  jobId: string;
  filename: string;
  progress: number;
  status: 'queued' | 'uploading' | 'uploaded' | 'failed';
  error?: string;
}
