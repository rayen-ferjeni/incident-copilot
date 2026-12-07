using IncidentCopilot.Api.Models;
using IncidentCopilot.Api.Services;
using Microsoft.AspNetCore.Mvc;

namespace IncidentCopilot.Api.Controllers;

[ApiController]
[Route("api/investigations")]
public class InvestigationsController(BrainClient brain, IncidentService incidents) : ControllerBase
{
    [HttpPost]
    public async Task<IActionResult> Start()
    {
        BrainResponse result;
        try { result = await brain.StartAsync(); }
        catch (HttpRequestException) { return StatusCode(502, "Le cerveau est injoignable"); }
        catch (TaskCanceledException) { return StatusCode(504, "Le cerveau met trop de temps à répondre"); }

        if (result.Status != "awaiting_approval" || result.Diagnosis is null)
            return Ok(new { result.Status, result.Diagnosis, result.Evidence, result.Result });

        var incident = await incidents.CreateAsync(
            $"Incident {result.Diagnosis}", result.Diagnosis, result.Evidence, result.Id);
        await incidents.ChangeStatusAsync(incident, IncidentStatus.AwaitingApproval);
        return Ok(incident);
    }
}