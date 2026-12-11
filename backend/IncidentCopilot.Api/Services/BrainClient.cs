using System.Net.Http.Json;

namespace IncidentCopilot.Api.Services;

public record BrainResponse(
    string Id, string Status, string? Diagnosis, string? Evidence,
    string? Action, string? Result, bool Repaired);

public class BrainClient(HttpClient http)
{
    public async Task<BrainResponse> StartAsync()
    {
        var response = await http.PostAsync("/investigations", null);
        response.EnsureSuccessStatusCode();
        return (await response.Content.ReadFromJsonAsync<BrainResponse>())!;
    }

    public async Task<BrainResponse> DecideAsync(string investigationId, bool approved)
    {
        var response = await http.PostAsJsonAsync(
            $"/investigations/{Uri.EscapeDataString(investigationId)}/decision", new { approved });
        response.EnsureSuccessStatusCode();
        return (await response.Content.ReadFromJsonAsync<BrainResponse>())!;
    }
}