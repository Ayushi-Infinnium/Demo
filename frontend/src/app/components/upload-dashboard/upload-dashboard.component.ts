import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatChipsModule } from '@angular/material/chips';
import { MatDividerModule } from '@angular/material/divider';
import { ApiService } from '../../services/api.service';
import { UploadProgress, JobListItem } from '../../models/types';
import { Subject, interval, Subscription } from 'rxjs';
import { takeUntil } from 'rxjs/operators';

@Component({
  selector: 'app-upload-dashboard',
  standalone: true,
  imports: [
    CommonModule,
    RouterModule,
    MatButtonModule,
    MatProgressBarModule,
    MatCardModule,
    MatIconModule,
    MatChipsModule,
    MatProgressSpinnerModule,
    MatDividerModule
  ],
  templateUrl: './upload-dashboard.component.html',
  styleUrls: ['./upload-dashboard.component.scss']
})
export class UploadDashboardComponent implements OnInit, OnDestroy {
  uploadQueue: UploadProgress[] = [];
  jobs: JobListItem[] = [];
  isDragOver = false;
  isLoadingJobs = false;
  pollingSubscription: Subscription | null = null;
  private destroy$ = new Subject<void>();

  constructor(private apiService: ApiService) {}

  ngOnInit() {
    this.loadJobs();
    this.startPolling();
  }

  ngOnDestroy() {
    this.destroy$.next();
    this.destroy$.complete();
    if (this.pollingSubscription) {
      this.pollingSubscription.unsubscribe();
    }
  }

  onDragOver(event: DragEvent) {
    event.preventDefault();
    event.stopPropagation();
    this.isDragOver = true;
  }

  onDragLeave() {
    this.isDragOver = false;
  }

  onDrop(event: DragEvent) {
    event.preventDefault();
    event.stopPropagation();
    this.isDragOver = false;

    const files = event.dataTransfer?.files;
    if (files) {
      this.handleFiles(Array.from(files));
    }
  }

  onFileSelected(event: Event) {
    const input = event.target as HTMLInputElement;
    if (input.files) {
      this.handleFiles(Array.from(input.files));
    }
  }

  handleFiles(files: File[]) {
    const allowedExtensions = ['mp3', 'wav', 'm4a', 'flac', 'mp4', 'avi', 'mov', 'mkv'];

    for (const file of files) {
      const ext = file.name.split('.').pop()?.toLowerCase();
      if (!ext || !allowedExtensions.includes(ext)) {
        alert(`File ${file.name} not supported. Allowed: audio (MP3, WAV, M4A, FLAC) and video (MP4, AVI, MOV, MKV)`);
        continue;
      }

      const uploadItem: UploadProgress = {
        jobId: '',
        filename: file.name,
        progress: 0,
        status: 'queued'
      };

      this.uploadQueue.push(uploadItem);
      this.uploadFile(file, uploadItem);
    }
  }

  uploadFile(file: File, uploadItem: UploadProgress) {
    uploadItem.status = 'uploading';

    this.apiService.uploadFiles([file])
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          if (response && response.length > 0) {
            uploadItem.jobId = response[0].job_id;
            uploadItem.status = 'uploaded';
            uploadItem.progress = 100;
            this.loadJobs();
          }
        },
        error: (error) => {
          uploadItem.status = 'failed';
          uploadItem.error = error.error?.detail || 'Upload failed';
          console.error('Upload error:', error);
        }
      });
  }

  analyzeJob(jobId: string) {
    const job = this.jobs.find(j => j.id === jobId);
    if (!job) return;

    this.apiService.analyzeJob(jobId)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: () => {
          this.loadJobs();
        },
        error: (error) => {
          alert('Analysis failed: ' + (error.error?.detail || 'Unknown error'));
          console.error('Analysis error:', error);
        }
      });
  }

  loadJobs() {
    this.isLoadingJobs = true;
    this.apiService.getJobs()
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (jobs) => {
          this.jobs = jobs;
          this.isLoadingJobs = false;
        },
        error: (error) => {
          console.error('Error loading jobs:', error);
          this.isLoadingJobs = false;
        }
      });
  }

  startPolling() {
    this.pollingSubscription = interval(3000)
      .pipe(takeUntil(this.destroy$))
      .subscribe(() => {
        const hasProcessing = this.jobs.some(j => j.status === 'processing');
        if (hasProcessing) {
          this.loadJobs();
        }
      });
  }

  getSeverityBadge(count: number): string {
    if (count === 0) return 'none';
    if (count === 1) return 'low';
    if (count <= 5) return 'medium';
    return 'high';
  }

  getStatusColor(status: string): string {
    switch (status) {
      case 'completed':
        return 'success';
      case 'processing':
        return 'processing';
      case 'pending':
        return 'pending';
      case 'failed':
        return 'error';
      default:
        return 'default';
    }
  }

  clearCompleted() {
    this.uploadQueue = this.uploadQueue.filter(item => item.status !== 'uploaded' && item.status !== 'failed');
  }
}
