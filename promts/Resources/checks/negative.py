"""Produce isolated negative fixtures for E01. No edits to application or real tests."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

base = Path(__file__).resolve().parents[3] / 'tests/Clayzor.Lib.Web.Controls.Tests'
dest = Path(sys.argv[1]).resolve()
dest.mkdir(parents=True, exist_ok=True)
project = ET.Element("Project")
group = ET.SubElement(project, "ItemGroup", Condition="'$(MSBuildProjectName)'=='Clayzor.Lib.Web.Controls.Tests'")
# Change only data, simulated callbacks or results returned to assertions.
changes = {
    'Migration': [
        ('resourceRoot=2,3&&Parent=1', 'resourceRoot=2&&Parent=1'),
        ('ResourcePersons.Parse("17,21-0-1")', 'ResourcePersons.Parse("17,21-0-1") with { All = false }'),
        ('Row(999, null, 1, 204, text: false)', 'Row(999, null, 1, 204, text: true)')],
    'Page': [
        ('await old.RefreshFromChildAsync();', 'await new Home.RefreshTarget(page.Instance, 184, ResourceAction.Open).RefreshFromChildAsync();'),
        ('var other = old with { Id = 17, Scale = 3 };', 'var other = old with { Id = 13, Scale = 3 };'),
        ('stillExists ? Script.Rows(row) : Script.Rows()', 'Script.Rows()'),
        ('Input("доллар США");', 'Input("доллар СШ");')],
    'CardWorkflow': [
        ('var single = state.Changes(220, 101);', 'var single = state.Changes(220, 102);'),
        ('ResourceId = 7, EmployeeId = 10001 }, new() { ResourceId = 8, EmployeeId = 1', 'ResourceId = 7, EmployeeId = 10001, Admin = true }, new() { ResourceId = 8, EmployeeId = 1'),
        ('new([Types(false), Script.Rows', 'new([Types(true), Script.Rows')],
    'DocumentUnits': [
        ('[Pack, Pack with { Id = 902, Coefficient = coefficient }]', '[Pack with { Id = 902, Coefficient = coefficient }]')],
    'Service': [
        ('var limit = unit ? 50 : 12;', 'if (!unit && count == 16) root.SetAttributeValue("count",16);\n        var limit = unit ? 50 : 12;')]
}
for key, pairs in changes.items():
    path = base / ('Resource' + key + 'Tests.cs')
    code = path.read_text(encoding="utf-8-sig")
    for before, after in pairs:
        if before not in code:
            raise ValueError(before)
        code = code.replace(before, after, 1)
    copy = dest / path.name
    copy.write_text(code, encoding="utf-8")
    ET.SubElement(group, 'Compile', Remove=path.name)
    ET.SubElement(group, 'Compile', Include=str(copy))
ET.ElementTree(project).write(dest / "negative.targets", encoding='utf-8')
