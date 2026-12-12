using System.Net;
using IncidentCopilot.Api.Models;
using IncidentCopilot.Api.Services;
using Microsoft.AspNetCore.Mvc;

namespace IncidentCopilot.Api.Controllers;

public record DecisionRequest(bool Approved);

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

    [HttpPost("/api/incidents/{id:guid}/decision")]
    public async Task<IActionResult> Decide(Guid id, DecisionRequest request)
    {
        var incident = await incidents.GetAsync(id);
        if (incident is null) return NotFound();
        if (incident.Status != IncidentStatus.AwaitingApproval || incident.InvestigationId is null)
            return Conflict("Aucune approbation en attente pour cet incident");

        BrainResponse result;
        try { result = await brain.DecideAsync(incident.InvestigationId, request.Approved); }
                catch (HttpRequestException ex) when (ex.StatusCode is HttpStatusCode.Conflict or HttpStatusCode.NotFound)
        {
            // Le cerveau ne connaît plus cette enquête : l'incident ne pourra jamais être décidé.
            // On le règle ici au lieu de le laisser « en attente » pour toujours.
            await incidents.ChangeStatusAsync(incident, IncidentStatus.Failed,
                "Enquête introuvable ou déjà traitée côté cerveau (redémarrage probable). Aucune réparation n'a été faite par ce clic.");
            return Ok(incident);
        }
        catch (HttpRequestException) { return StatusCode(502, "Le cerveau est injoignable"); }
        catch (TaskCanceledException) { return StatusCode(504, "Le cerveau met trop de temps à répondre"); }

        var next = !request.Approved ? IncidentStatus.Rejected
                 : result.Repaired ? IncidentStatus.Resolved
                 : IncidentStatus.Failed;
        await incidents.ChangeStatusAsync(incident, next, result.Result);
        return Ok(incident);
    }
}