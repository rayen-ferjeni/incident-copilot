using IncidentCopilot.Api.Models;
using Microsoft.EntityFrameworkCore;

namespace IncidentCopilot.Api.Data;

public class AppDbContext(DbContextOptions<AppDbContext> options) : DbContext(options)
{
    public DbSet<Incident> Incidents => Set<Incident>();

    protected override void OnModelCreating(ModelBuilder model)
    {
        model.Entity<Incident>().Property(i => i.Status).HasConversion<string>();
        model.Entity<Incident>().Property(i => i.Version).IsRowVersion();
    }
}