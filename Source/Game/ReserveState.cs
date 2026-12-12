using System.Collections.Generic;
using SupplyWatch.Core;
using Verse;
namespace SupplyWatch {
    public class ReserveState : IExposable {
        public string ResourceId;
        public int Target;
        public bool Alert=true;
        public List<int> Ticks=new List<int>();
        public List<int> Counts=new List<int>();
        public ReserveState() { }
        public ReserveState(ReserveDef definition) { ResourceId=definition.defName; Target=definition.defaultTarget; }
        public void ExposeData() {
            Scribe_Values.Look(ref ResourceId,"resourceId"); Scribe_Values.Look(ref Target,"target",100);
            Scribe_Values.Look(ref Alert,"alert",true);
            Scribe_Collections.Look(ref Ticks,"ticks",LookMode.Value); Scribe_Collections.Look(ref Counts,"counts",LookMode.Value);
            if(Scribe.mode==LoadSaveMode.PostLoadInit) {
                Target=StockPolicy.ClampTarget(Target);
                if(Ticks==null || Counts==null || Ticks.Count!=Counts.Count) { Ticks=new List<int>(); Counts=new List<int>(); }
                if(Ticks.Count>48) { int remove=Ticks.Count-48; Ticks.RemoveRange(0,remove); Counts.RemoveRange(0,remove); }
            }
        }
    }
    public class ReserveData : IExposable {
        public bool IncludeForbidden;
        public bool AlertsEnabled=true;
        public List<ReserveState> Rows=new List<ReserveState>();
        public void ExposeData() {
            Scribe_Values.Look(ref IncludeForbidden,"includeForbidden",false);
            Scribe_Values.Look(ref AlertsEnabled,"alertsEnabled",true);
            Scribe_Collections.Look(ref Rows,"reserves",LookMode.Deep);
            if(Scribe.mode==LoadSaveMode.PostLoadInit && Rows==null) Rows=new List<ReserveState>();
        }
    }
}
