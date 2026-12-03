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
    public IActionResult GetAll() => Ok(service.GetAll());

    [HttpPost]
    public IActionResult Create(CreateIncidentRequest request) => Ok(service.Create(request.Title));

    [HttpPut("{id:guid}/status")]
    public IActionResult ChangeStatus(Guid id, ChangeStatusRequest request)
    {
        var incident = service.Get(id);
        if (incident is null) return NotFound();
        return service.ChangeStatus(incident, request.Status)
            ? Ok(incident)
            : Conflict("Changement d'état interdit");
    }
}