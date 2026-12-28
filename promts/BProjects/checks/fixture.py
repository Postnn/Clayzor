"""Из корня Clayzor. Создаёт отдельный тестовый хост, не меняет исходники или схему."""
from pathlib import Path as P
import os, tempfile, shutil
b=P("src/Kesco.App.Web.BProjects")
t=P("tests/Clayzor.Lib.Web.Controls.Tests")
def put(path,text):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(text,encoding="utf-8")
def sub(path,a,z):
    s=path.read_text()
    assert a in s
    put(path,s.replace(a,z))

root=P(tempfile.mkdtemp(prefix='bprojects-'))
host=root/b.name
for f in b.rglob('*'):
 if f.is_file() and not {'.git','bin','obj'}.intersection(f.parts) and f.name!='.git':
  p=host/f.relative_to(b)
  p.parent.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(f,p)
p=host/(b.name+'.csproj')
put(p,p.read_text().replace('Include="..\\Clayzor.', 'Include="'+str(P('src').resolve())+'\\Clayzor.'))
p=host/'web.config'
put(p,p.read_text().replace('../Kesco.App.Web.Inventory/web.config',str(P('src/Kesco.App.Web.Inventory/web.config').resolve())))
put(host/'BProjectFixture.cs',(t/'BProjectFixture.cs').read_text())
p=host/'Program.cs'
sub(p,'var app = builder.Build();','''builder.Services.AddSingleton<Clayzor.Lib.Entities.BProjects.ProjectDirectory>(new Clayzor.Lib.Web.Controls.Tests.BProjectFixture());
var app = builder.Build();''')
sub(host/'Components/Pages/Home.razor','persistent ? await Data.State','false && persistent ? await Data.State')

put(host/'Components/Pages/Receiver.razor',P('promts/BProjects/checks/Receiver.razor.txt').read_text())
sub(host/'Program.cs','builder.Services.AddMemoryCache();','builder.Services.AddScoped<ClaySelectAdvancedSearchService>();\nbuilder.Services.AddMemoryCache();')
sub(host/'Program.cs','var app = builder.Build();','builder.Configuration["BProjects:ReadOnlySettings"]="true";\nvar app = builder.Build();')
print(host.resolve())
