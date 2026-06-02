import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { MatTableModule } from '@angular/material/table';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatChipsModule } from '@angular/material/chips';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatDatepickerModule } from '@angular/material/datepicker';
import { MatNativeDateModule } from '@angular/material/core';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../../services/api.service';
import { JobListItem } from '../../models/types';

@Component({
  selector: 'app-incident-reports',
  standalone: true,
  imports: [
    CommonModule,
    RouterModule,
    MatTableModule,
    MatCardModule,
    MatButtonModule,
    MatIconModule,
    MatChipsModule,
    MatProgressSpinnerModule,
    MatDatepickerModule,
    MatNativeDateModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    FormsModule
  ],
  templateUrl: './incident-reports.component.html',
  styleUrls: ['./incident-reports.component.scss']
})
export class IncidentReportsComponent implements OnInit {
  jobs: JobListItem[] = [];
  filteredJobs: JobListItem[] = [];
  isLoading = true;

  displayedColumns: string[] = ['filename', 'type', 'status', 'detections', 'categories', 'created_at', 'actions'];

  // Filters
  selectedCategory = '';
  selectedStatus = '';
  dateFrom: Date | null = null;
  dateTo: Date | null = null;

  categoryOptions = [
    { value: '', label: 'All Categories' },
    { value: 'hate_speech', label: 'Hate Speech' },
    { value: 'nudity', label: 'Nudity' },
    { value: 'violence', label: 'Violence' },
    { value: 'threat', label: 'Threats' }
  ];

  statusOptions = [
    { value: '', label: 'All Status' },
    { value: 'pending', label: 'Pending' },
    { value: 'processing', label: 'Processing' },
    { value: 'completed', label: 'Completed' },
    { value: 'failed', label: 'Failed' }
  ];

  constructor(private apiService: ApiService) {}

  ngOnInit() {
    this.loadJobs();
  }

  loadJobs() {
    this.isLoading = true;
    this.apiService.getJobs().subscribe({
      next: (jobs) => {
        this.jobs = jobs;
        this.applyFilters();
        this.isLoading = false;
      },
      error: (error) => {
        console.error('Error loading jobs:', error);
        this.isLoading = false;
      }
    });
  }

  applyFilters() {
    this.filteredJobs = this.jobs.filter(job => {
      // Status filter
      if (this.selectedStatus && job.status !== this.selectedStatus) {
        return false;
      }

      // Category filter
      if (this.selectedCategory) {
        const hasCategory = job.hate_speech_count > 0 && this.selectedCategory === 'hate_speech' ||
          job.nudity_count > 0 && this.selectedCategory === 'nudity' ||
          job.violence_count > 0 && this.selectedCategory === 'violence' ||
          job.threat_count > 0 && this.selectedCategory === 'threat';
        if (!hasCategory && job.detection_count > 0) {
          return false;
        }
      }

      // Date filter
      const jobDate = new Date(job.created_at);
      if (this.dateFrom && jobDate < this.dateFrom) {
        return false;
      }
      if (this.dateTo) {
        const toDate = new Date(this.dateTo);
        toDate.setHours(23, 59, 59, 999);
        if (jobDate > toDate) {
          return false;
        }
      }

      return true;
    });
  }

  onFilterChange() {
    this.applyFilters();
  }

  exportAllCsv() {
    // Export all filtered jobs as CSV
    const csvContent = this.generateCsvContent();
    this.downloadCsv(csvContent, 'incidents_report.csv');
  }

  private generateCsvContent(): string {
    const headers = ['Filename', 'Type', 'Status', 'Total Detections', 'Hate Speech', 'Nudity', 'Violence', 'Threats', 'Date'];
    const rows = this.filteredJobs.map(job => [
      `"${job.filename}"`,
      job.file_type.toUpperCase(),
      job.status,
      job.detection_count,
      job.hate_speech_count,
      job.nudity_count,
      job.violence_count,
      job.threat_count,
      new Date(job.created_at).toLocaleString()
    ]);

    const csv = [
      headers.join(','),
      ...rows.map(row => row.join(','))
    ].join('\n');

    return csv;
  }

  private downloadCsv(content: string, filename: string) {
    const blob = new Blob([content], { type: 'text/csv' });
    const link = document.createElement('a');
    link.href = window.URL.createObjectURL(blob);
    link.download = filename;
    link.click();
    window.URL.revokeObjectURL(link.href);
  }

  getTotalDetections(): number {
    return this.filteredJobs.reduce((sum, job) => sum + job.detection_count, 0);
  }

  getHighestSeverityCount(): number {
    return this.filteredJobs.reduce((sum, job) => sum + job.hate_speech_count, 0);
  }

  getCategoryCount(category: string): number {
    return this.filteredJobs.reduce((sum, job) => {
      switch (category) {
        case 'hate_speech': return sum + job.hate_speech_count;
        case 'nudity': return sum + job.nudity_count;
        case 'violence': return sum + job.violence_count;
        case 'threat': return sum + job.threat_count;
        default: return sum;
      }
    }, 0);
  }
}
