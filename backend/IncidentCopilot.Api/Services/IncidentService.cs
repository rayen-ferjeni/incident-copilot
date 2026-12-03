using System.Collections.Concurrent;
using IncidentCopilot.Api.Models;

namespace IncidentCopilot.Api.Services;

public class IncidentService
{
    private readonly ConcurrentDictionary<Guid, Incident> _incidents = new();

    public IEnumerable<Incident> GetAll() => _incidents.Values.OrderByDescending(i => i.CreatedAt);

    public Incident? Get(Guid id) => _incidents.GetValueOrDefault(id);

    public Incident Create(string title)
    {
        var incident = new Incident { Title = title };
        _incidents[incident.Id] = incident;
        return incident;
    }

    public bool ChangeStatus(Incident incident, IncidentStatus next)
    {
        lock (incident)
        {
            var allowed = (incident.Status, next) is
                (IncidentStatus.Open, IncidentStatus.AwaitingApproval) or
                (IncidentStatus.AwaitingApproval, IncidentStatus.Resolved) or
                (IncidentStatus.AwaitingApproval, IncidentStatus.Rejected);

            if (allowed) incident.Status = next;
            return allowed;
        }
    }
}