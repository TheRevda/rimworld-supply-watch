using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using RimWorld;
using SupplyWatch.Core;
using Verse;

namespace SupplyWatch {
    // Opt-in development fixture. Never runs without both the explicit flag and
    // a marker in the selected, separate save-data profile.
    public class ValidationHarness : GameComponent {
        private readonly bool enabled;
        private static bool ran;
        private int readyFrames;
        private readonly List<string> results=new List<string>();
        private int failures;
        public ValidationHarness(Game game) {
            enabled=(GenCommandLine.CommandLineArgPassed("SupplyWatchValidate") || GenCommandLine.CommandLineArgPassed("-SupplyWatchValidate"))
                && File.Exists(Path.Combine(GenFilePaths.SaveDataFolderPath,"supplywatch-test-profile"));
        }
        public override void GameComponentUpdate() {
            if(!enabled || ran || Current.ProgramState!=ProgramState.Playing || Scribe.mode!=LoadSaveMode.Inactive || Find.CurrentMap==null) return;
            if(++readyFrames<100) return;
            ran=true;
            try { Run(Find.CurrentMap); }
            catch(Exception error) { failures++; results.Add("FAIL integration exception: "+error.GetType().Name+": "+error.Message); Log.Error("[SupplyWatch] Integration fixture failed: "+error); Scribe.ForceStop(); }
            results.Add("RESULT failures="+failures);
            File.WriteAllLines(Path.Combine(GenFilePaths.SaveDataFolderPath,"supplywatch-validation.txt"),results);
            foreach(string line in results) Log.Message("[SupplyWatch] "+line);
            Find.TickManager.CurTimeSpeed=TimeSpeed.Paused;
            Find.MainTabsRoot.SetCurrentTab(DefDatabase<MainButtonDef>.GetNamed("SW_Supplies"),false);
        }
        private void Check(bool value,string message) { results.Add((value ? "PASS " : "FAIL ")+message); if(!value) failures++; }
        private static Thing SpawnSteel(Map map,int amount,bool forbidden,HashSet<IntVec3> occupied) {
            IntVec3 cell=GenRadial.RadialCellsAround(map.Center,18,true).First(c=>c.InBounds(map) && c.Standable(map) && !occupied.Contains(c) && c.GetThingList(map).Count==0);
            occupied.Add(cell); map.fogGrid.Unfog(cell);
            Thing thing=ThingMaker.MakeThing(ThingDefOf.Steel); thing.stackCount=amount;
            GenSpawn.Spawn(thing,cell,map); thing.SetForbidden(forbidden,false); return thing;
        }
        private void Run(Map map) {
            results.Add("Supply Watch / isolated integration-test colony / "+VersionControl.CurrentVersionStringWithRev);
            var component=map.GetComponent<ReserveMapComponent>();
            var steel=DefDatabase<ReserveDef>.GetNamed("SW_Steel");
            Check(ReserveMapComponent.Definitions.Count==6,"six XML resource definitions loaded");
            Check(DefDatabase<MainButtonDef>.GetNamed("SW_Supplies").TabWindow is MainTabWindow_SupplyWatch,"main tab resolves custom dashboard class");
            component.Data.IncludeForbidden=false; component.Refresh(false); int beforeAllowed=component.Count(steel);
            component.Data.IncludeForbidden=true; component.Refresh(false); int beforeAll=component.Count(steel);
            var occupied=new HashSet<IntVec3>();
            Thing allowed=SpawnSteel(map,25,false,occupied),forbidden=SpawnSteel(map,11,true,occupied);
            component.Data.IncludeForbidden=false; component.Refresh(false);
            Check(component.Count(steel)==beforeAllowed+25,"visible allowed stock includes new stack");
            Check(component.Example(steel)!=null,"stock row supplies an inspectable stack");
            component.Data.IncludeForbidden=true; component.Refresh(false);
            Check(component.Count(steel)==beforeAll+36,"include-forbidden policy counts both stacks");
            forbidden.Destroy(); component.Refresh(false);
            Check(component.Count(steel)==beforeAll+25,"destroyed stack disappears from fresh scan");
            allowed.DeSpawn(); component.Refresh(false);
            Check(component.Count(steel)==beforeAll,"despawned or carried stock is excluded");
            GenSpawn.Spawn(allowed,occupied.First(),map); component.Refresh(false);
            Check(component.Count(steel)==beforeAll+25,"respawned stack returns to stock");

            foreach(var def in ReserveMapComponent.Definitions) { component.State(def).Target=0; component.State(def).Alert=true; }
            component.Data.AlertsEnabled=true;
            component.State(steel).Target=component.Count(steel)+5;
            Check(component.Shortages.Single()==steel,"only configured shortage is selected");
            Check(StockPolicy.Deficit(component.Count(steel),component.State(steel).Target)==5,"shortfall matches actual scanned stock");
            var alert=new Alert_SupplyWatch();
            Check(!map.IsPlayerHome || alert.GetReport().active,"home-map alert activates for shortage");
            component.Data.AlertsEnabled=false;
            Check(!map.IsPlayerHome || !alert.GetReport().active,"map alert mute suppresses notification");
            component.Data.AlertsEnabled=true; component.State(steel).Alert=false;
            Check(!component.Shortages.Any(),"row alert mute suppresses shortage notification");
            component.State(steel).Alert=true; component.State(steel).Target=0;
            Check(!component.Shortages.Any(),"zero target disables shortage");

            var fixture=new ReserveData {IncludeForbidden=true,AlertsEnabled=false};
            var fixtureRow=new ReserveState(steel) {Target=987,Alert=false}; fixture.Rows.Add(fixtureRow);
            StockPolicy.AddSample(fixtureRow.Ticks,fixtureRow.Counts,1000,20); StockPolicy.AddSample(fixtureRow.Ticks,fixtureRow.Counts,3500,17);
            string path=Path.Combine(GenFilePaths.SaveDataFolderPath,"reserve-roundtrip.xml");
            Scribe.saver.InitSaving(path,"SupplyWatchValidation"); Scribe_Deep.Look(ref fixture,"state"); Scribe.saver.FinalizeSaving();
            ReserveData loaded=null;
            Scribe.loader.InitLoading(path); Scribe_Deep.Look(ref loaded,"state"); Scribe.loader.FinalizeLoading();
            Check(loaded!=null && loaded.IncludeForbidden && !loaded.AlertsEnabled,"RimWorld Scribe restores map policy flags");
            Check(loaded.Rows.Count==1 && loaded.Rows[0].ResourceId==steel.defName && loaded.Rows[0].Target==987 && !loaded.Rows[0].Alert,"RimWorld Scribe restores resource identity, target and alert flag");
            Check(loaded.Rows[0].Ticks.SequenceEqual(new[]{1000,3500}) && loaded.Rows[0].Counts.SequenceEqual(new[]{20,17}),"RimWorld Scribe restores chronological history");
            int samples=component.State(steel).Counts.Count; component.Refresh(false);
            Check(component.State(steel).Counts.Count==samples,"manual refresh does not manufacture history samples");

            component.Data.IncludeForbidden=false; component.Data.AlertsEnabled=true;
            foreach(var def in ReserveMapComponent.Definitions) { component.State(def).Target=def.defaultTarget; component.State(def).Alert=true; }
            component.Refresh(false); component.State(steel).Target=component.Count(steel)+50;
            GameDataSaveLoader.SaveGame("SupplyWatch_Validation");
            Check(File.Exists(GenFilePaths.FilePathForSavedGame("SupplyWatch_Validation")),"complete test colony saved through native game saver");
        }
    }
}
