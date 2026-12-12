import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Incident } from './incident';

@Injectable({ providedIn: 'root' })
export class IncidentService {
  private http = inject(HttpClient);

  getAll() {
    return this.http.get<Incident[]>('/api/incidents');
  }

  // Lance une enquête. Peut durer jusqu'à ~1 minute (le modèle réfléchit).
  investigate() {
    return this.http.post<Incident | null>('/api/investigations', {});
  }

  // Envoie la décision humaine : approved = true (réparer) ou false (refuser).
  decide(id: string, approved: boolean) {
    return this.http.post<Incident>(`/api/incidents/${id}/decision`, { approved });
  }
}