using System.Net.Http.Json;

namespace IncidentCopilot.Api.Services;

public record BrainResponse(
    string Id, string Status, string? Diagnosis, string? Evidence, string? Action, string? Result);

public class BrainClient(HttpClient http)
{
    public async Task<BrainResponse> StartAsync()
    {
        var response = await http.PostAsync("/investigations", null);
        response.EnsureSuccessStatusCode();
        return (await response.Content.ReadFromJsonAsync<BrainResponse>())!;
    }
}