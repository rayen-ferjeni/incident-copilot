export type IncidentStatus = 'Open' | 'AwaitingApproval' | 'Resolved' | 'Rejected' | 'Failed';

export interface Incident {
  id: string;
  title: string;
  status: IncidentStatus;
  createdAt: string;
  diagnosis: string | null;
  evidence: string | null;
  result: string | null;
  investigationId: string | null;
}