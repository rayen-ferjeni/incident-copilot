using System.ComponentModel.DataAnnotations;
using IncidentCopilot.Api.Models;
using IncidentCopilot.Api.Services;
using Microsoft.AspNetCore.Mvc;

namespace IncidentCopilot.Api.Controllers;

public record CreateIncidentRequest(
    [Required, StringLength(200, MinimumLength = 3)] string Title,
    [StringLength(50)] string? Diagnosis = null,
    [StringLength(1000)] string? Evidence = null);

public record ChangeStatusRequest(
    IncidentStatus Status,
    [StringLength(1000)] string? Result = null);

[ApiController]
[Route("api/incidents")]
public class IncidentsController(IncidentService service) : ControllerBase
{
    [HttpGet]
    public async Task<IActionResult> GetAll() => Ok(await service.GetAllAsync());

    [HttpPost]
    public async Task<IActionResult> Create(CreateIncidentRequest request) =>
        Ok(await service.CreateAsync(request.Title, request.Diagnosis, request.Evidence));

    [HttpPut("{id:guid}/status")]
    public async Task<IActionResult> ChangeStatus(Guid id, ChangeStatusRequest request)
    {
        var incident = await service.GetAsync(id);
        if (incident is null) return NotFound();
        return await service.ChangeStatusAsync(incident, request.Status, request.Result)
            ? Ok(incident)
            : Conflict("Changement d'etat interdit");
    }
}