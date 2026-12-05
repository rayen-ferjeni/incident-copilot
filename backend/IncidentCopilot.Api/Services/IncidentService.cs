using IncidentCopilot.Api.Data;
using IncidentCopilot.Api.Models;
using Microsoft.EntityFrameworkCore;

namespace IncidentCopilot.Api.Services;

public class IncidentService(AppDbContext db)
{
    public Task<List<Incident>> GetAllAsync() =>
        db.Incidents.OrderByDescending(i => i.CreatedAt).ToListAsync();

    public ValueTask<Incident?> GetAsync(Guid id) => db.Incidents.FindAsync(id);

    public async Task<Incident> CreateAsync(string title)
    {
        var incident = new Incident { Title = title };
        db.Incidents.Add(incident);
        await db.SaveChangesAsync();
        return incident;
    }

    public async Task<bool> ChangeStatusAsync(Incident incident, IncidentStatus next)
    {
        var allowed = (incident.Status, next) is
            (IncidentStatus.Open, IncidentStatus.AwaitingApproval) or
            (IncidentStatus.AwaitingApproval, IncidentStatus.Resolved) or
            (IncidentStatus.AwaitingApproval, IncidentStatus.Rejected);
        if (!allowed) return false;

        incident.Status = next;
        try { await db.SaveChangesAsync(); return true; }
        catch (DbUpdateConcurrencyException) { return false; }
    }
}
