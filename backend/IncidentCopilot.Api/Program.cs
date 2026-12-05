using System.Text.Json.Serialization;
using IncidentCopilot.Api.Data;
using IncidentCopilot.Api.Services;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddControllers().AddJsonOptions(o =>
    o.JsonSerializerOptions.Converters.Add(new JsonStringEnumConverter()));
builder.Services.AddDbContext<AppDbContext>(o =>
    o.UseNpgsql(builder.Configuration.GetConnectionString("Copilot")));
builder.Services.AddScoped<IncidentService>();

var app = builder.Build();
app.MapControllers();
app.Run();
