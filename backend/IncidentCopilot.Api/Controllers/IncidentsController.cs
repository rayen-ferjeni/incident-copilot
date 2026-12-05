using System.ComponentModel.DataAnnotations;
using IncidentCopilot.Api.Models;
using IncidentCopilot.Api.Services;
using Microsoft.AspNetCore.Mvc;

namespace IncidentCopilot.Api.Controllers;

public record CreateIncidentRequest([Required, StringLength(200, MinimumLength = 3)] string Title);
public record ChangeStatusRequest(IncidentStatus Status);

[ApiController]
[Route("api/incidents")]
public class IncidentsController(IncidentService service) : ControllerBase
{
    [HttpGet]
    public async Task<IActionResult> GetAll() => Ok(await service.GetAllAsync());

    [HttpPost]
    public async Task<IActionResult> Create(CreateIncidentRequest request) =>
        Ok(await service.CreateAsync(request.Title));

    [HttpPut("{id:guid}/status")]
    public async Task<IActionResult> ChangeStatus(Guid id, ChangeStatusRequest request)
    {
        var incident = await service.GetAsync(id);
        if (incident is null) return NotFound();
        return await service.ChangeStatusAsync(incident, request.Status)
            ? Ok(incident)
            : Conflict("Changement d'etat interdit");
    }
}
