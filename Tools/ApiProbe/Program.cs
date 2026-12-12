using System;
using System.IO;
using System.Linq;
using System.Reflection;
class Program {
    static void Main(string[] args) {
        string directory=args[0];
        AppDomain.CurrentDomain.AssemblyResolve+=(sender,e)=>{
            string path=Path.Combine(directory,new AssemblyName(e.Name).Name+".dll");
            return File.Exists(path) ? Assembly.LoadFrom(path) : null;
        };
        Assembly game=Assembly.LoadFrom(Path.Combine(directory,"Assembly-CSharp.dll"));
        foreach(string name in args.Skip(1)) {
            Type type=game.GetType(name); Console.WriteLine("TYPE "+name+" "+(type==null ? "missing" : ""));
            if(type==null) continue;
            foreach(var constructor in type.GetConstructors()) Console.WriteLine(constructor);
            foreach(var method in type.GetMethods(BindingFlags.Public|BindingFlags.Instance|BindingFlags.Static|BindingFlags.DeclaredOnly)) Console.WriteLine(method);
            foreach(var field in type.GetFields(BindingFlags.Public|BindingFlags.Instance|BindingFlags.Static|BindingFlags.DeclaredOnly)) Console.WriteLine("FIELD "+field.FieldType+" "+field.Name);
        }
    }
}
