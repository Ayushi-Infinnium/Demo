import { Routes } from '@angular/router';
import { UploadDashboardComponent } from './components/upload-dashboard/upload-dashboard.component';
import { AnalysisResultsComponent } from './components/analysis-results/analysis-results.component';
import { IncidentReportsComponent } from './components/incident-reports/incident-reports.component';
import { InsightsDashboardComponent } from './components/insights/insights.component';
import { SettingsComponent } from './components/settings/settings.component';

export const routes: Routes = [
  { path: '', component: UploadDashboardComponent },
  { path: 'results/:id', component: AnalysisResultsComponent },
  { path: 'reports', component: IncidentReportsComponent },
  { path: 'insights', component: InsightsDashboardComponent },
  { path: 'settings', component: SettingsComponent },
  { path: '**', redirectTo: '' }
];
