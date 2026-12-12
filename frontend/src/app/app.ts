import { HttpErrorResponse } from '@angular/common/http';
import { DatePipe } from '@angular/common';
import { Component, computed, inject, signal } from '@angular/core';
import { Incident } from './incident';
import { IncidentService } from './incident.service';

@Component({
  selector: 'app-root',
  imports: [DatePipe],
  template: `
    <header>
      <h1>Incident Copilot</h1>
      <div class="actions">
        <button (click)="load()" [disabled]="busy() !== null">Actualiser</button>
        <button class="primary" (click)="investigate()" [disabled]="busy() !== null">
          {{ busy() === 'investigate' ? 'Enquête en cours…' : 'Lancer une enquête' }}
        </button>
      </div>
    </header>

    @if (busy() === 'investigate') {
      <p class="info">Le copilote observe les services et réfléchit (jusqu'à 1 minute)…</p>
    }
    @if (info()) { <p class="info">{{ info() }}</p> }
    @if (error()) { <p class="error">{{ error() }}</p> }
    @if (pending() > 0) {
      <p class="warn">{{ pending() }} incident(s) attendent ta décision.</p>
    }

    <table>
      <thead>
        <tr>
          <th>Date</th><th>Incident</th><th>Statut</th><th>Preuves</th><th>Résultat</th><th>Décision</th>
        </tr>
      </thead>
      <tbody>
        @for (i of incidents(); track i.id) {
          <tr>
            <td>{{ i.createdAt | date: 'dd/MM HH:mm' }}</td>
            <td>{{ i.title }}</td>
            <td><span [class]="'badge ' + i.status">{{ i.status }}</span></td>
            <td>{{ i.evidence }}</td>
            <td>{{ i.result }}</td>
            <td>
              @if (i.status === 'AwaitingApproval') {
                @if (busy() === i.id) {
                  <span>Réparation en cours…</span>
                } @else {
                  <button class="ok" (click)="decide(i, true)" [disabled]="busy() !== null">Approuver</button>
                  <button class="no" (click)="decide(i, false)" [disabled]="busy() !== null">Refuser</button>
                }
              }
            </td>
          </tr>
        } @empty {
          <tr><td colspan="6">Aucun incident</td></tr>
        }
      </tbody>
    </table>
  `,
  styles: `
    :host { display: block; max-width: 1100px; margin: 2rem auto; padding: 0 1rem; font-family: system-ui, sans-serif; }
    header { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: .5rem; }
    .actions { display: flex; gap: .5rem; }
    button { padding: .4rem .8rem; border: 1px solid #bbb; border-radius: 6px; background: #fff; cursor: pointer; }
    button:disabled { opacity: .5; cursor: not-allowed; }
    .primary { background: #0f766e; color: #fff; border-color: #0f766e; }
    .ok { background: #c8f0cf; border-color: #7bc98a; }
    .no { background: #f6d0d0; border-color: #d98b8b; }
    table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
    th, td { text-align: left; padding: .5rem .6rem; border-bottom: 1px solid #ddd; vertical-align: top; }
    .info { color: #0f5132; } .warn { color: #8a5a00; font-weight: 600; } .error { color: #b00020; }
    .badge { padding: .15rem .5rem; border-radius: 999px; font-size: .8rem; background: #eee; }
    .AwaitingApproval { background: #ffe9a8; } .Resolved { background: #c8f0cf; }
    .Rejected { background: #ddd; } .Failed { background: #f6b8b8; }
  `,
})
export class App {
  private service = inject(IncidentService);

  incidents = signal<Incident[]>([]);
  busy = signal<string | null>(null);   // null = libre ; 'investigate' ou l'id de l'incident en cours
  info = signal('');
  error = signal('');
  pending = computed(() => this.incidents().filter(i => i.status === 'AwaitingApproval').length);

  constructor() {
    this.load();
  }

  load() {
    this.error.set('');
    this.service.getAll().subscribe({
      next: list => this.incidents.set(
        [...list].sort((a, b) => b.createdAt.localeCompare(a.createdAt))   // les plus récents d'abord
      ),
      error: e => this.error.set(this.explain(e)),
    });
  }

  investigate() {
    this.start('investigate');
    this.service.investigate().subscribe({
      next: inc => {
        this.busy.set(null);
        this.info.set(inc?.id ? `Incident créé : ${inc.title}` : 'Aucune panne détectée : tout va bien.');
        this.load();
      },
      error: e => this.fail(e),
    });
  }

  decide(incident: Incident, approved: boolean) {
    this.start(incident.id);
    this.service.decide(incident.id, approved).subscribe({
      next: result => {
        this.busy.set(null);
        this.info.set(`Incident « ${result.title} » : ${result.status}`);
        this.load();
      },
      error: e => this.fail(e),
    });
  }

  private start(what: string) {
    this.busy.set(what);
    this.info.set('');
    this.error.set('');
  }

  private fail(e: HttpErrorResponse) {
    this.busy.set(null);
    this.error.set(this.explain(e));
    this.load();   // l'état réel a peut-être changé : on le relit
  }

  private explain(e: HttpErrorResponse): string {
    switch (e.status) {
      case 0:   return 'API .NET inaccessible : vérifie qu\'elle tourne sur le port 5080.';
      case 409: return 'Action impossible : incident déjà traité, ou enquête perdue (cerveau redémarré).';
      case 502: return 'Le cerveau Python a renvoyé une erreur.';
      case 504: return 'Le cerveau Python a mis trop de temps à répondre.';
      default:  return `Erreur ${e.status}.`;
    }
  }
}