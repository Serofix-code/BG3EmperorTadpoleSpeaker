// StoryDump: small helper on top of LSLib for the tadpole research.
//
//   StoryDump <StorySave.bin> <DB prefix> [<DB prefix> ...]
//       Prints every fact of the Osiris databases whose name starts with a prefix.
//       StorySave.bin comes out of a save with:
//       Divine.exe -g bg3 -a extract-package -s <save.lsv> -d <out> -x "StorySave.bin"
//
//   StoryDump names <folder>
//       Prints uuid<TAB>name<TAB>kind for every Flags/Tags .lsf file under the folder.
//       The uuid is taken from the file name, which is the form story scripts and dialogs use.
//
// Build: dotnet build -c Release [-p:LSLibPath=<path to LSLib.dll>]
// Run from a folder that also has LSLib.dll and its other dlls next to it.
using System;
using System.IO;
using System.Linq;
using LSLib.LS.Story;

class StoryDump
{
    static string NameOf(Node n)
    {
        if (n == null) return null;
        var f = n.GetType().GetField("Name");
        if (f != null) return f.GetValue(n) as string;
        var p = n.GetType().GetProperty("Name");
        return p?.GetValue(n) as string;
    }

    static void Names(string dir)
    {
        var lp = LSLib.LS.ResourceLoadParameters.FromGameVersion(LSLib.LS.Enums.Game.BaldursGate3);
        foreach (var f in Directory.EnumerateFiles(dir, "*.lsf", SearchOption.AllDirectories))
        {
            try
            {
                var res = LSLib.LS.ResourceUtils.LoadResource(f, lp);
                foreach (var reg in res.Regions.Values)
                {
                    reg.Attributes.TryGetValue("Name", out var n);
                    if (reg.Attributes.ContainsKey("UUID"))
                        Console.WriteLine(Path.GetFileNameWithoutExtension(f) + "\t" + n?.Value + "\t" + reg.Name);
                }
            }
            catch (Exception e) { Console.Error.WriteLine(f + " " + e.Message); }
        }
    }

    static void Main(string[] a)
    {
        if (a.Length < 2) { Console.Error.WriteLine("usage: StoryDump <StorySave.bin> <prefix>... | StoryDump names <folder>"); return; }
        if (a[0] == "names") { Names(a[1]); return; }

        Story story;
        using (var fs = File.OpenRead(a[0])) story = new StoryReader().Read(fs);
        var prefixes = a.Skip(1).ToArray();
        foreach (var db in story.Databases.Values)
        {
            var name = NameOf(db.OwnerNode);
            if (name == null || !prefixes.Any(p => name.StartsWith(p))) continue;
            if (db.Facts.Count == 0) { Console.WriteLine(name + " <empty>"); continue; }
            foreach (var fact in db.Facts)
            {
                var sw = new StringWriter();
                fact.DebugDump(sw, story);
                Console.WriteLine(name + " " + sw.ToString().Trim());
            }
        }
    }
}
