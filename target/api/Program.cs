using Npgsql;

var app = WebApplication.CreateBuilder(args).Build();
var cs = Environment.GetEnvironmentVariable("DB_CONNECTION")!;

app.MapGet("/health", async () =>
{
    try
    {
        await using var conn = new NpgsqlConnection(cs);
        await conn.OpenAsync();
        await using var cmd = new NpgsqlCommand("SELECT 1", conn);
        await cmd.ExecuteScalarAsync();
        return Results.Ok(new { status = "ok" });
    }
    catch (Exception ex)
    {
        app.Logger.LogError(ex, "Base de données inaccessible");
        return Results.Json(new { status = "down" }, statusCode: 503);
    }
});

app.Run();