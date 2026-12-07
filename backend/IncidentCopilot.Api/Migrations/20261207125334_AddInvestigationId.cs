using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace IncidentCopilot.Api.Migrations
{
    /// <inheritdoc />
    public partial class AddInvestigationId : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddColumn<string>(
                name: "InvestigationId",
                table: "Incidents",
                type: "text",
                nullable: true);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropColumn(
                name: "InvestigationId",
                table: "Incidents");
        }
    }
}
