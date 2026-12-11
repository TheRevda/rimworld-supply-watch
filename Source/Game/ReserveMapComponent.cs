using System;
using System.Collections.Generic;
using System.Linq;
using RimWorld;
using SupplyWatch.Core;
using Verse;
namespace SupplyWatch {
    public class ReserveMapComponent : MapComponent {
        public ReserveData Data=new ReserveData();
        public int LastScanTick=-1;
        private int nextSample;
        private readonly Dictionary<string,int> counts=new Dictionary<string,int>();
        private readonly Dictionary<string,Thing> examples=new Dictionary<string,Thing>();
        private static List<ReserveDef> definitions;
        public static List<ReserveDef> Definitions { get { return definitions ?? (definitions=DefDatabase<ReserveDef>.AllDefsListForReading.OrderBy(d=>d.order).ThenBy(d=>d.defName,StringComparer.Ordinal).ToList()); } }
        public ReserveMapComponent(Map map) : base(map) { }
        public ReserveState State(ReserveDef def) {
            if(Data==null) Data=new ReserveData();
            if(Data.Rows==null) Data.Rows=new List<ReserveState>();
            ReserveState row=Data.Rows.FirstOrDefault(r=>r!=null && r.ResourceId==def.defName);
            if(row==null) { row=new ReserveState(def); Data.Rows.Add(row); }
            return row;
        }
        public int Count(ReserveDef def) { int count; return counts.TryGetValue(def.defName,out count) ? count : 0; }
        public Thing Example(ReserveDef def) { Thing thing; return examples.TryGetValue(def.defName,out thing) && !thing.Destroyed && thing.Spawned ? thing : null; }
        public void EnsureFresh() { if(LastScanTick<0 || Find.TickManager.TicksGame-LastScanTick>=2500) Refresh(false); }
        public override void MapComponentTick() {
            int now=Find.TickManager.TicksGame;
            if(now>=nextSample) { Refresh(true); nextSample=now+2500; }
        }
        public void Refresh(bool sample) {
            int now=Find.TickManager.TicksGame;
            counts.Clear(); examples.Clear();
            var index=new Dictionary<ThingDef,List<ReserveDef>>();
            foreach(var def in Definitions) {
                State(def); counts[def.defName]=0;
                foreach(var item in def.itemDefs.Distinct()) {
                    if(item==null) continue;
                    List<ReserveDef> buckets;
                    if(!index.TryGetValue(item,out buckets)) index[item]=buckets=new List<ReserveDef>();
                    buckets.Add(def);
                }
            }
            foreach(Thing thing in map.listerThings.ThingsInGroup(ThingRequestGroup.HaulableEver)) {
                if(thing.Destroyed || !thing.Spawned || thing.Position.Fogged(map) || (!Data.IncludeForbidden && thing.IsForbidden(Faction.OfPlayer))) continue;
                List<ReserveDef> buckets; if(!index.TryGetValue(thing.def,out buckets)) continue;
                foreach(var def in buckets) {
                    long sum=(long)counts[def.defName]+Math.Max(0,thing.stackCount);
                    counts[def.defName]=(int)Math.Min(int.MaxValue,sum);
                    if(!examples.ContainsKey(def.defName)) examples[def.defName]=thing;
                }
            }
            LastScanTick=now;
            if(sample) foreach(var def in Definitions) { var state=State(def); StockPolicy.AddSample(state.Ticks,state.Counts,now,Count(def)); }
        }
        public override void ExposeData() {
            base.ExposeData(); Scribe_Deep.Look(ref Data,"supplyWatch");
            if(Scribe.mode==LoadSaveMode.PostLoadInit) { if(Data==null) Data=new ReserveData(); LastScanTick=-1; nextSample=0; }
        }
        public IEnumerable<ReserveDef> Shortages { get { EnsureFresh(); return Definitions.Where(d=>State(d).Alert && StockPolicy.Status(Count(d),State(d).Target)==ReserveStatus.Low); } }
    }
    public class Alert_SupplyWatch : Alert {
        public override AlertPriority Priority { get { return AlertPriority.Medium; } }
        public override string GetLabel() { return "SW.Alert.Title".Translate(); }
        public override TaggedString GetExplanation() {
            var lines=new List<string>();
            foreach(var map in Find.Maps.Where(m=>m.IsPlayerHome)) {
                var component=map.GetComponent<ReserveMapComponent>();
                if(!component.Data.AlertsEnabled) continue;
                foreach(var def in component.Shortages.Take(8)) lines.Add("SW.Alert.Row".Translate(map.Parent.LabelCap,def.DisplayLabel,component.Count(def),component.State(def).Target));
            }
            return "SW.Alert.Body".Translate()+"\n\n"+string.Join("\n",lines);
        }
        public override AlertReport GetReport() {
            return Find.Maps.Any(m=>m.IsPlayerHome && m.GetComponent<ReserveMapComponent>().Data.AlertsEnabled && m.GetComponent<ReserveMapComponent>().Shortages.Any());
        }
    }
}
