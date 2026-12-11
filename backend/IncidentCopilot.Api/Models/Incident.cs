using System.Text.Json.Serialization;

namespace IncidentCopilot.Api.Models;

public enum IncidentStatus { Open, AwaitingApproval, Resolved, Rejected, Failed }

public class Incident
{
    public Guid Id { get; init; } = Guid.NewGuid();
    public required string Title { get; init; }
    public IncidentStatus Status { get; set; } = IncidentStatus.Open;
    public DateTime CreatedAt { get; init; } = DateTime.UtcNow;
    public string? Diagnosis { get; init; }
    public string? Evidence { get; init; }
    public string? Result { get; set; }
    public string? InvestigationId { get; init; }

    [JsonIgnore]
    public uint Version { get; set; }
}