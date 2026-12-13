import { HttpErrorResponse } from '@angular/common/http';
import { DatePipe } from '@angular/common';
import { Component, computed, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { interval } from 'rxjs';
import { FIX_PREVIEW } from './fixes';
import { Incident, IncidentStatus } from './incident';
import { IncidentService } from './incident.service';

type Banner = { text: string; kind: 'ok' | 'warn' | 'bad' };
type FilterKey = 'all' | IncidentStatus;

const LABELS: Record<IncidentStatus, string> = {
  Open: 'Ouvert',
  AwaitingApproval: 'À décider',
  Resolved: 'Résolu',
  Rejected: 'Refusé',
  Failed: 'Échec',
};

@Component({
  selector: 'app-root',
  imports: [DatePipe],
  templateUrl: './app.html',
  styleUrl: './app.css',
  host: { '(document:keydown.escape)': 'closeDetail()' },
})

export class App {
  private service = inject(IncidentService);
  private timer?: ReturnType<typeof setTimeout>;

  readonly filters: { key: FilterKey; label: string }[] = [
    { key: 'all', label: 'Tous' },
    { key: 'AwaitingApproval', label: 'À décider' },
    { key: 'Resolved', label: 'Résolus' },
    { key: 'Rejected', label: 'Refusés' },
    { key: 'Failed', label: 'Échecs' },
  ];

  incidents = signal<Incident[]>([]);
  busy = signal<string | null>(null);   // null = libre ; 'investigate' ou l'id de l'incident en cours
  banner = signal<Banner | null>(null);
  offline = signal(false);
  filter = signal<FilterKey>('all');
  now = signal(Date.now());             // fait avancer les « il y a … min »
  lastSync = signal<Date | null>(null);

  pendingList = computed(() => this.incidents().filter(i => i.status === 'AwaitingApproval'));

  counts = computed(() => {
    const c: Record<string, number> = {
      all: this.incidents().length, Open: 0, AwaitingApproval: 0, Resolved: 0, Rejected: 0, Failed: 0,
    };
    for (const i of this.incidents()) c[i.status]++;
    return c;
  });

  visible = computed(() =>
    this.filter() === 'all' ? this.incidents() : this.incidents().filter(i => i.status === this.filter())
  );
    selectedId = signal<string | null>(null);
  // Calculé depuis la liste : le panneau reste à jour quand la liste se rafraîchit.
  selected = computed(() => this.incidents().find(i => i.id === this.selectedId()) ?? null);

  openDetail(incident: Incident) {
    this.selectedId.set(incident.id);
  }

  closeDetail() {
    this.selectedId.set(null);
  }

  commandLabel(status: IncidentStatus): string {
    switch (status) {
      case 'AwaitingApproval': return 'Commande qui sera exécutée si tu approuves';
      case 'Resolved':         return 'Commande exécutée';
      case 'Rejected':         return 'Commande proposée (refusée, non exécutée)';
      default:                 return 'Commande proposée';
    }
  }

  constructor() {
    this.load();
    // Toutes les 5 s : horloge + rafraîchissement silencieux (sauf pendant une action).
    interval(5000)
      .pipe(takeUntilDestroyed())
      .subscribe(() => {
        this.now.set(Date.now());
        if (this.busy() === null) this.load(true);
      });
  }

  label(status: IncidentStatus) {
    return LABELS[status];
  }

  preview(incident: Incident): string | undefined {
    return incident.diagnosis ? FIX_PREVIEW[incident.diagnosis] : undefined;
  }

  ago(iso: string): string {
    const seconds = Math.max(0, Math.round((this.now() - new Date(iso).getTime()) / 1000));
    if (seconds < 60) return 'à l\'instant';
    const minutes = Math.floor(seconds / 60);
    if (minutes < 60) return `il y a ${minutes} min`;
    const hours = Math.floor(minutes / 60);
    if (hours < 24) return `il y a ${hours} h`;
    return `il y a ${Math.floor(hours / 24)} j`;
  }

  // silent = true : rafraîchissement automatique (pas de message d'erreur, on note juste « hors ligne »)
  load(silent = false) {
    this.service.getAll().subscribe({
      next: list => {
        this.offline.set(false);
        this.lastSync.set(new Date());
        this.incidents.set([...list].sort((a, b) => b.createdAt.localeCompare(a.createdAt)));
      },
      error: e => {
        if (silent) this.offline.set(true);
        else this.show(this.explain(e), 'bad');
      },
    });
  }

  investigate() {
    this.start('investigate');
    this.service.investigate().subscribe({
      next: inc => {
        this.busy.set(null);
        if (inc?.id) this.show(`Incident détecté : ${inc.title}. Il attend ta décision.`, 'warn');
        else this.show('Aucune panne détectée. Tous les services répondent.', 'ok');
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
        if (result.status === 'Resolved') this.show('Réparation approuvée et vérifiée : incident résolu.', 'ok');
        else if (result.status === 'Rejected') this.show('Réparation refusée. Rien n\'a été modifié.', 'warn');
        else this.show('L\'incident est passé en échec. Lis la colonne Résultat pour comprendre pourquoi.', 'bad');
        this.load();
      },
      error: e => this.fail(e),
    });
  }

  private start(what: string) {
    this.busy.set(what);
    this.banner.set(null);
  }

  private fail(e: HttpErrorResponse) {
    this.busy.set(null);
    this.show(this.explain(e), 'bad');
    this.load(true);   // l'état réel a peut-être changé : on le relit
  }

  // Vert et orange disparaissent seuls après 8 s ; le rouge reste jusqu'à fermeture.
  private show(text: string, kind: Banner['kind']) {
    clearTimeout(this.timer);
    this.banner.set({ text, kind });
    if (kind !== 'bad') this.timer = setTimeout(() => this.banner.set(null), 8000);
  }

  private explain(e: HttpErrorResponse): string {
    switch (e.status) {
      case 0:   return 'L\'API .NET ne répond pas. Vérifie qu\'elle tourne sur le port 5080.';
      case 409: return 'Cet incident a déjà été traité.';
      case 502: return 'Le cerveau Python a renvoyé une erreur. Regarde sa fenêtre pour le détail.';
      case 504: return 'Le cerveau Python met trop de temps à répondre. Réessaie dans un instant.';
      default:  return `Erreur inattendue (code ${e.status}).`;
    }
  }
}