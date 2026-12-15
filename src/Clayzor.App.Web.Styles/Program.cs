using Clayzor.Lib.Web.Settings;
using Microsoft.Extensions.FileProviders;

ClayCorporateCulture.Apply();

var builder = WebApplication.CreateBuilder(args);
var stylesPath = builder.Configuration["Styles:PhysicalPath"] ?? @"C:\CLAYZOR-KIMI\Styles";
if (!Directory.Exists(stylesPath))
    throw new DirectoryNotFoundException($"Каталог стилей не найден: {stylesPath}");

builder.Services.AddCors();
var app = builder.Build();
app.UseCors(policy => policy.WithOrigins("http://localhost:5020", "http://localhost:5021", "http://localhost:5022")
    .WithMethods("GET", "HEAD"));
app.UseStaticFiles(new StaticFileOptions
{
    FileProvider = new PhysicalFileProvider(stylesPath),
    RequestPath = "/styles",
});
app.MapGet("/", () => Results.Text("Clayzor Styles"));
app.Run("http://localhost:5040");
