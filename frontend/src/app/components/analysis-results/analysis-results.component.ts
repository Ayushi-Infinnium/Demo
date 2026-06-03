import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterModule } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatDividerModule } from '@angular/material/divider';
import { MatChipsModule } from '@angular/material/chips';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { MatTabsModule } from '@angular/material/tabs';
import { MatListModule } from '@angular/material/list';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { BaseChartDirective, NgChartsModule } from 'ng2-charts';
import { ChartConfiguration, ChartType } from 'chart.js';
import { ApiService } from '../../services/api.service';
import { Job, Detection } from '../../models/types';

@Component({
  selector: 'app-analysis-results',
  standalone: true,
  imports: [
    CommonModule,
    RouterModule,
    MatCardModule,
    MatButtonModule,
    MatIconModule,
    MatDividerModule,
    MatChipsModule,
    MatProgressBarModule,
    MatProgressSpinnerModule,
    MatTabsModule,
    MatListModule,
    NgChartsModule
  ],
  templateUrl: './analysis-results.component.html',
  styleUrls: ['./analysis-results.component.scss']
})
export class AnalysisResultsComponent implements OnInit {
  jobId: string = '';
  job: Job | null = null;
  waveformData: number[] = [];
  isLoading = true;
  isExporting = false;

  waveformChartConfig: ChartConfiguration<'line'> = {
    type: 'line',
    data: {
      labels: [],
      datasets: [
        {
          label: 'Audio Waveform',
          data: [],
          borderColor: '#1565C0',
          backgroundColor: 'rgba(21, 101, 192, 0.1)',
          fill: true,
          pointRadius: 0,
          borderWidth: 1,
          tension: 0
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          display: true
        }
      },
      scales: {
        y: {
          min: -1,
          max: 1
        }
      }
    }
  };

  constructor(
    private route: ActivatedRoute,
    private apiService: ApiService
  ) {}

  ngOnInit() {
    this.jobId = this.route.snapshot.paramMap.get('id') || '';
    this.loadJobDetails();
  }

  loadJobDetails() {
    this.isLoading = true;

    this.apiService.getJob(this.jobId).subscribe({
      next: (job) => {
        this.job = job;
        if (job.file_type === 'audio') {
          this.loadWaveform();
        }
        this.isLoading = false;
      },
      error: (error) => {
        console.error('Error loading job:', error);
        this.isLoading = false;
      }
    });
  }

  loadWaveform() {
    this.apiService.getWaveform(this.jobId).subscribe({
      next: (data) => {
        this.waveformData = data.data;
        this.updateWaveformChart();
      },
      error: (error) => {
        console.error('Error loading waveform:', error);
      }
    });
  }

  updateWaveformChart() {
    const numPoints = this.waveformData.length;
    const labels = Array.from({ length: numPoints }, (_, i) =>
      ((i / numPoints) * (this.job?.duration_seconds || 1)).toFixed(1)
    );

    this.waveformChartConfig.data.labels = labels;
    this.waveformChartConfig.data.datasets[0].data = this.waveformData;

    // Add red lines for detections
    if (this.job?.detections && this.job.detections.length > 0) {
      const duration = this.job.duration_seconds || 1;
      // Lines would be added via annotation plugin in Chart.js
    }
  }

  getSeverityColor(severity: string): string {
    switch (severity) {
      case 'high':
        return 'high';
      case 'medium':
        return 'medium';
      case 'low':
        return 'low';
      default:
        return 'low';
    }
  }

  getCategoryLabel(category: string): string {
    switch (category) {
      case 'hate_speech':
        return 'Hate Speech';
      case 'nudity':
        return 'Nudity';
      case 'violence':
        return 'Violence';
      case 'threat':
        return 'Threat';
      default:
        return category;
    }
  }

  getDetectionIcon(category: string): string {
    switch (category) {
      case 'hate_speech':
        return 'warning';
      case 'nudity':
        return 'visibility_off';
      case 'violence':
        return 'pan_tool';
      case 'threat':
        return 'gavel';
      default:
        return 'warning';
    }
  }

  exportPdf() {
    this.isExporting = true;
    this.apiService.exportPdf(this.jobId).subscribe({
      next: (blob) => {
        this.downloadFile(blob, `report_${this.job?.filename}_pdf`);
        this.isExporting = false;
      },
      error: (error) => {
        console.error('Error exporting PDF:', error);
        this.isExporting = false;
      }
    });
  }

  exportCsv() {
    this.isExporting = true;
    this.apiService.exportCsv(this.jobId).subscribe({
      next: (blob) => {
        this.downloadFile(blob, `report_${this.job?.filename}_csv`);
        this.isExporting = false;
      },
      error: (error) => {
        console.error('Error exporting CSV:', error);
        this.isExporting = false;
      }
    });
  }

  private downloadFile(blob: Blob, filename: string) {
    const link = document.createElement('a');
    link.href = window.URL.createObjectURL(blob);
    link.download = filename;
    link.click();
    window.URL.revokeObjectURL(link.href);
  }

  formatTime(seconds: number): string {
    const mins = Math.floor(seconds / 60);
    const secs = (seconds % 60).toFixed(2);
    return `${mins}:${secs.padStart(5, '0')}`;
  }
}
