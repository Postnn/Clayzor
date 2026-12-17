// .NET Framework 4.8. No legacy code is executed. Reflect only the verified ASMX signatures.
using System;
using System.IO;
using System.Net;
using System.Reflection;
using System.CodeDom;
using System.CodeDom.Compiler;
using System.Web.Services.Description;
using System.Web.Services.Protocols;
using System.Text.RegularExpressions;
using System.Xml;
using Microsoft.CSharp;

internal static class ResourceAsmxReference
{
    const string Address = "http://localhost:5023/srv.asmx";
    static readonly string[] Signatures = {
        "GetFullInfo(int id)", "GetCaption(int id)", "SearchUnit(string searchText, string searchParams)",
        "Search(string searchText, string searchParams)", "GetCurrencyList()"
    };
    static Assembly Compile(string source)
    {
        var parameters = new CompilerParameters(new[] { "System.dll", "System.Web.dll", "System.Web.Services.dll", "System.Xml.dll", "System.Data.dll" });
        parameters.GenerateInMemory = true;
        using (var provider = new CSharpCodeProvider())
        {
            var result = provider.CompileAssemblyFromSource(parameters, source);
            if (result.Errors.HasErrors) throw new Exception(result.Errors[0].ToString());
            return result.CompiledAssembly;
        }
    }

    static void Main(string[] args)
    {
        var source = File.ReadAllText(args[0]);
        var methods = Regex.Matches(source, @"(?s)\[WebMethod\(Description=@""[^""]*""\)\]\s*public string (\w+\([^)]*\))\s*\{");
        if (methods.Count != Signatures.Length || Regex.IsMatch(source, @"\[(WebService|SoapDocument)"))
            throw new Exception("Legacy annotations changed");
        string code = "using System.Web.Services;namespace Resources { public class srv: WebService {";
        for (int i = 0; i < methods.Count; i++)
        {
            if (methods[i].Groups[1].Value != Signatures[i]) throw new Exception("Legacy signature changed");
            code += "[WebMethod]public string " + Signatures[i] + "{throw new System.NotSupportedException();}";
        }
        var reflector = new ServiceDescriptionReflector();
        reflector.Reflect(Compile(code+"}}").GetType("Resources.srv"),Address);
        var contract = reflector.ServiceDescriptions[0];
        contract.Write(Path.Combine(Path.GetTempPath(), "ClayResource-from-source.wsdl"));
        Console.WriteLine("Reflected from source: " + contract.TargetNamespace);
        foreach (Binding binding in contract.Bindings)
            Console.WriteLine(binding.Name + " operations=" + binding.Operations.Count);

        var importer = new ServiceDescriptionImporter {ProtocolName="Soap"};
        importer.AddServiceDescription(contract,null,null);
        var ns = new CodeNamespace("LegacyClient");
        var cu = new CodeCompileUnit();
        cu.Namespaces.Add(ns);
        Console.WriteLine("Proxy warnings: " + importer.Import(ns,cu));
        var writer = new StringWriter();
        using (var provider = new CSharpCodeProvider())
            provider.GenerateCodeFromCompileUnit(cu,writer,new CodeGeneratorOptions());
        var client = (SoapHttpClientProtocol)Compile(writer.ToString()).CreateInstance("LegacyClient.srv");
        client.Url = Address;
        client.UseDefaultCredentials = true;
        client.Timeout = 15000;
        foreach (string sig in Signatures)
        {
            var method = client.GetType().GetMethod(sig.Split('(')[0]);
            var attr = (SoapDocumentMethodAttribute)Attribute.GetCustomAttribute(method,typeof(SoapDocumentMethodAttribute));
            if (method.ReturnType != typeof(string)) throw new Exception("Unexpected return type");
            Console.WriteLine(attr.Action);
        }
        if (args.Length == 1) return;
        foreach (SoapProtocolVersion version in new[] { SoapProtocolVersion.Soap11, SoapProtocolVersion.Soap12 })
        {
            client.SoapVersion = version;
            Console.WriteLine(version);
            Check(client);
        }
    }

    static void Check(SoapHttpClientProtocol client)
    {
        var caption = Invoke(client,"GetCaption",220);
        if (String.IsNullOrEmpty(caption) || caption == "#220") throw new Exception("Missing resource");
        if (Invoke(client,"GetCaption",Int32.MaxValue) != "#2147483647") throw new Exception("Missing ID contract");
        if (Parse(Invoke(client,"GetFullInfo",220),"Resource").GetAttribute("Name") != caption) throw new Exception("Name mismatch");
        var rows = Parse(Invoke(client,"Search",caption,"ids=220:2;3"),"SearchResult");
        if (rows.SelectSingleNode("Row[@ID='220']") == null) throw new Exception("Search mismatch");
        var units = Parse(Invoke(client,"SearchUnit","","resource=207"),"SearchResult");
        if (units.SelectSingleNode("Row") == null) throw new Exception("Main unit missing");
        var empty = Parse(Invoke(client,"SearchUnit","","resource=220:2;11"),"SearchResult");
        if (empty.GetAttribute("count") != "0") throw new Exception("Resource without units expanded");
        var limited = Parse(Invoke(client,"Search","220","root=1:16;3"),"SearchResult");
        if (limited.SelectSingleNode("Row[@ID='220']") != null) throw new Exception("Code outside scope");
        string encoded = "a%20b & \"x\"";
        var echo = Parse(Invoke(client,"SearchUnit",encoded,"resource=207"),"SearchResult");
        if (echo.GetAttribute("searchText") != encoded) throw new Exception("Unwanted decoding or escaping");
        Parse(Invoke(client,"GetCurrencyList"),"CurrencyList");
    }
    static string Invoke(SoapHttpClientProtocol client,string method,params object[] args)
    {
        return (string)client.GetType().GetMethod(method).Invoke(client,args);
    }
    static XmlElement Parse(string value,string root)
    {
        var doc = new XmlDocument { XmlResolver=null };
        doc.LoadXml(value);
        if (doc.DocumentElement.Name != root) throw new Exception("Unexpected XML root");
        Console.WriteLine(root + " children=" + doc.DocumentElement.ChildNodes.Count);
        return doc.DocumentElement;
    }
}
