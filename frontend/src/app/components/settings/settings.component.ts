import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatDividerModule } from '@angular/material/divider';
import { MatSelectModule } from '@angular/material/select';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatSliderModule } from '@angular/material/slider';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { ApiService } from '../../services/api.service';
import { Settings } from '../../models/types';

@Component({
  selector: 'app-settings',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    MatCardModule,
    MatButtonModule,
    MatIconModule,
    MatDividerModule,
    MatSelectModule,
    MatFormFieldModule,
    MatSliderModule,
    MatProgressBarModule,
    MatProgressSpinnerModule,
    MatSnackBarModule
  ],
  templateUrl: './settings.component.html',
  styleUrls: ['./settings.component.scss']
})
export class SettingsComponent implements OnInit {
  settings: Settings | null = null;
  isLoading = true;
  isSaving = false;

  // Form data
  language = 'en';
  thresholds = {
    hate_speech: 0.7,
    nudity: 0.6,
    violence: 0.65,
    threat: 0.7
  };

  languageOptions = [
    { value: 'en', label: 'English' },
    { value: 'es', label: 'Spanish' },
    { value: 'fr', label: 'French' },
    { value: 'de', label: 'German' }
  ];

  thresholdLabels = {
    hate_speech: 'Hate Speech & Profanity',
    nudity: 'Nudity & Explicit Content',
    violence: 'Violence & Weapons',
    threat: 'Threatening Language'
  };

  constructor(
    private apiService: ApiService,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit() {
    this.loadSettings();
  }

  loadSettings() {
    this.isLoading = true;
    this.apiService.getSettings().subscribe({
      next: (data) => {
        this.settings = data;
        this.language = data.language;
        this.thresholds = {
          hate_speech: data.threshold_hate_speech,
          nudity: data.threshold_nudity,
          violence: data.threshold_violence,
          threat: data.threshold_threat
        };
        this.isLoading = false;
      },
      error: (error) => {
        console.error('Error loading settings:', error);
        this.isLoading = false;
      }
    });
  }

  saveSettings() {
    this.isSaving = true;
    const updatedSettings = {
      language: this.language,
      threshold_hate_speech: this.thresholds.hate_speech,
      threshold_nudity: this.thresholds.nudity,
      threshold_violence: this.thresholds.violence,
      threshold_threat: this.thresholds.threat
    };

    this.apiService.updateSettings(updatedSettings).subscribe({
      next: (data) => {
        this.settings = data;
        this.isSaving = false;
        this.snackBar.open('Settings saved successfully!', 'Close', {
          duration: 3000,
          horizontalPosition: 'end',
          verticalPosition: 'top'
        });
      },
      error: (error) => {
        console.error('Error saving settings:', error);
        this.isSaving = false;
        this.snackBar.open('Failed to save settings', 'Close', {
          duration: 3000,
          horizontalPosition: 'end',
          verticalPosition: 'top'
        });
      }
    });
  }

  resetToDefaults() {
    this.language = 'en';
    this.thresholds = {
      hate_speech: 0.7,
      nudity: 0.6,
      violence: 0.65,
      threat: 0.7
    };
  }

  getThresholdDescription(threshold: number): string {
    if (threshold < 0.4) return 'Very Sensitive';
    if (threshold < 0.6) return 'Sensitive';
    if (threshold < 0.8) return 'Moderate';
    return 'Lenient';
  }
}
