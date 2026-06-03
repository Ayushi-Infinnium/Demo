import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatDividerModule } from '@angular/material/divider';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { NgChartsModule } from 'ng2-charts';
import { ChartConfiguration } from 'chart.js';
import { ApiService } from '../../services/api.service';
import { Insights } from '../../models/types';

@Component({
  selector: 'app-insights',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatIconModule,
    MatDividerModule,
    MatProgressSpinnerModule,
    NgChartsModule
  ],
  templateUrl: './insights.component.html',
  styleUrls: ['./insights.component.scss']
})
export class InsightsDashboardComponent implements OnInit {
  insights: Insights | null = null;
  isLoading = true;

  // Chart configurations
  categoryChartConfig: ChartConfiguration<'bar'> = {
    type: 'bar',
    data: {
      labels: [],
      datasets: [
        {
          label: 'Detections by Category',
          data: [],
          backgroundColor: [
            '#D32F2F',  // Red for hate_speech
            '#7B1FA2',  // Purple for nudity
            '#F57C00',  // Orange for violence
            '#1565C0'   // Blue for threat
          ]
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      indexAxis: 'y',
      plugins: {
        legend: {
          display: false
        }
      }
    }
  };

  severityChartConfig: ChartConfiguration<'doughnut'> = {
    type: 'doughnut',
    data: {
      labels: ['High', 'Medium', 'Low'],
      datasets: [
        {
          data: [],
          backgroundColor: ['#D32F2F', '#F57C00', '#FBC02D'],
          borderColor: '#FFFFFF',
          borderWidth: 2
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          position: 'bottom'
        }
      }
    }
  };

  constructor(private apiService: ApiService) {}

  ngOnInit() {
    this.loadInsights();
  }

  loadInsights() {
    this.isLoading = true;
    this.apiService.getInsights().subscribe({
      next: (data) => {
        this.insights = data;
        this.updateCharts();
        this.isLoading = false;
      },
      error: (error) => {
        console.error('Error loading insights:', error);
        this.isLoading = false;
      }
    });
  }

  updateCharts() {
    if (!this.insights) return;

    // Update category chart
    const categories = this.insights.detections_by_category;
    this.categoryChartConfig.data.labels = [
      'Hate Speech',
      'Nudity',
      'Violence',
      'Threats'
    ];
    this.categoryChartConfig.data.datasets[0].data = [
      categories.hate_speech,
      categories.nudity,
      categories.violence,
      categories.threat
    ];

    // Update severity chart
    const severity = this.insights.detections_by_severity;
    this.severityChartConfig.data.datasets[0].data = [
      severity.high,
      severity.medium,
      severity.low
    ];
  }

  getMostCommonText(): string {
    if (!this.insights?.most_common_category) {
      return 'No data';
    }

    const categoryMap: { [key: string]: string } = {
      'hate_speech': 'Hate Speech',
      'nudity': 'Nudity',
      'violence': 'Violence',
      'threat': 'Threats'
    };

    return categoryMap[this.insights.most_common_category] || this.insights.most_common_category;
  }
}
