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
builder.Services.AddHttpClient<BrainClient>(client =>
{
    client.BaseAddress = new Uri(builder.Configuration["Brain:BaseUrl"] ?? "http://127.0.0.1:8000");
    client.Timeout = TimeSpan.FromSeconds(180);
});

var app = builder.Build();
app.MapControllers();
app.Run();