using IncidentCopilot.Api.Data;
using IncidentCopilot.Api.Models;
using Microsoft.EntityFrameworkCore;

namespace IncidentCopilot.Api.Services;

public class IncidentService(AppDbContext db)
{
    public Task<List<Incident>> GetAllAsync() =>
        db.Incidents.OrderByDescending(i => i.CreatedAt).ToListAsync();

    public ValueTask<Incident?> GetAsync(Guid id) => db.Incidents.FindAsync(id);

    public async Task<Incident> CreateAsync(
        string title, string? diagnosis, string? evidence, string? investigationId = null)
    {
        var incident = new Incident
        {
            Title = title, Diagnosis = diagnosis, Evidence = evidence,
            InvestigationId = investigationId
        };
        db.Incidents.Add(incident);
        await db.SaveChangesAsync();
        return incident;
    }

    public async Task<bool> ChangeStatusAsync(Incident incident, IncidentStatus next, string? result = null)
    {
        var allowed = (incident.Status, next) is
            (IncidentStatus.Open, IncidentStatus.AwaitingApproval) or
            (IncidentStatus.AwaitingApproval, IncidentStatus.Resolved) or
            (IncidentStatus.AwaitingApproval, IncidentStatus.Rejected) or
            (IncidentStatus.AwaitingApproval, IncidentStatus.Failed);
        if (!allowed) return false;

        incident.Status = next;
        if (result is not null) incident.Result = result;
        try { await db.SaveChangesAsync(); return true; }
        catch (DbUpdateConcurrencyException) { return false; }
    }
}