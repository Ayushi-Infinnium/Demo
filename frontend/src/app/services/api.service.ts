import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';
import { Job, JobListItem, Detection, Settings, Insights, WaveformData, UploadResponse } from '../models/types';

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private apiUrl = 'http://192.168.1.100:8000/api';

  constructor(private http: HttpClient) { }

  // Upload endpoints
  uploadFiles(files: File[]): Observable<UploadResponse[]> {
    const formData = new FormData();
    files.forEach(file => formData.append('files', file));

    return this.http.post<UploadResponse[]>(`${this.apiUrl}/upload`, formData);
  }

  // Jobs endpoints
  getJobs(): Observable<JobListItem[]> {
    return this.http.get<JobListItem[]>(`${this.apiUrl}/jobs`);
  }

  getJob(jobId: string): Observable<Job> {
    return this.http.get<Job>(`${this.apiUrl}/jobs/${jobId}`);
  }

  getWaveform(jobId: string): Observable<WaveformData> {
    return this.http.get<WaveformData>(`${this.apiUrl}/jobs/${jobId}/waveform`);
  }

  // Analysis endpoints
  analyzeJob(jobId: string): Observable<any> {
    return this.http.post(`${this.apiUrl}/analyze/${jobId}`, {});
  }

  // Export endpoints
  exportCsv(jobId: string): Observable<Blob> {
    return this.http.get(`${this.apiUrl}/export/csv/${jobId}`, { responseType: 'blob' });
  }

  exportPdf(jobId: string): Observable<Blob> {
    return this.http.get(`${this.apiUrl}/export/pdf/${jobId}`, { responseType: 'blob' });
  }

  // Insights endpoints
  getInsights(): Observable<Insights> {
    return this.http.get<Insights>(`${this.apiUrl}/insights`);
  }

  // Settings endpoints
  getSettings(): Observable<Settings> {
    return this.http.get<Settings>(`${this.apiUrl}/settings`);
  }

  updateSettings(settings: Partial<Settings>): Observable<Settings> {
    return this.http.put<Settings>(`${this.apiUrl}/settings`, settings);
  }
}
