using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace IncidentCopilot.Api.Migrations
{
    /// <inheritdoc />
    public partial class AddIncidentDetails : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddColumn<string>(
                name: "Diagnosis",
                table: "Incidents",
                type: "text",
                nullable: true);

            migrationBuilder.AddColumn<string>(
                name: "Evidence",
                table: "Incidents",
                type: "text",
                nullable: true);

            migrationBuilder.AddColumn<string>(
                name: "Result",
                table: "Incidents",
                type: "text",
                nullable: true);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropColumn(
                name: "Diagnosis",
                table: "Incidents");

            migrationBuilder.DropColumn(
                name: "Evidence",
                table: "Incidents");

            migrationBuilder.DropColumn(
                name: "Result",
                table: "Incidents");
        }
    }
}
