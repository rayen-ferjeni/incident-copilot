using System.Text.Json.Serialization;
using IncidentCopilot.Api.Services;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddControllers().AddJsonOptions(o =>
    o.JsonSerializerOptions.Converters.Add(new JsonStringEnumConverter()));
builder.Services.AddSingleton<IncidentService>();

var app = builder.Build();
app.MapControllers();
app.Run();