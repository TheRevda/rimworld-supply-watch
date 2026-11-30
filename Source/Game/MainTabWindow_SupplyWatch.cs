using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using RimWorld;
using RimWorld.Planet;
using SupplyWatch.Core;
using UnityEngine;
using Verse;

namespace SupplyWatch {
    public class MainTabWindow_SupplyWatch : MainTabWindow {
        private static readonly Color Teal=new Color(.36f,.81f,.70f),Gold=new Color(.94f,.73f,.36f),Muted=new Color(.60f,.67f,.72f);
        private readonly Dictionary<string,string> buffers=new Dictionary<string,string>();
        private Vector2 scroll;
        private string search="";
        private bool shortagesOnly;
        public override Vector2 RequestedTabSize { get { return new Vector2(1040,670); } }
        public override void PostOpen() { base.PostOpen(); buffers.Clear(); Find.CurrentMap?.GetComponent<ReserveMapComponent>().EnsureFresh(); }
        private static string T(string key) { return key.Translate().ToString(); }
        private static void Label(Rect rect,string text,Color color,TextAnchor anchor=TextAnchor.MiddleLeft) {
            Color oldColor=GUI.color; TextAnchor oldAnchor=Text.Anchor;
            GUI.color=color; Text.Anchor=anchor; Widgets.Label(rect,text); GUI.color=oldColor; Text.Anchor=oldAnchor;
        }
        private static void Card(Rect rect,string title,string value,Color accent) {
            Widgets.DrawBoxSolid(rect,new Color(.10f,.13f,.15f,.94f));
            Widgets.DrawBoxSolid(new Rect(rect.x,rect.y,3,rect.height),accent);
            Label(new Rect(rect.x+15,rect.y+8,rect.width-22,22),title,Muted);
            GameFont before=Text.Font; Text.Font=GameFont.Medium;
            Label(new Rect(rect.x+15,rect.y+31,rect.width-22,31),value,accent); Text.Font=before;
        }
        public override void DoWindowContents(Rect inRect) {
            Map map=Find.CurrentMap;
            if(map==null) { Widgets.Label(inRect,T("SW.NoMap")); return; }
            var component=map.GetComponent<ReserveMapComponent>(); component.EnsureFresh();
            float width=inRect.width;
            Text.Font=GameFont.Medium;
            Label(new Rect(0,0,width-165,36),T("SW.Title"),Gold);
            Text.Font=GameFont.Small;
            Label(new Rect(0,38,width-160,32),T("SW.Subtitle"),Muted);
            if(Widgets.ButtonText(new Rect(width-144,3,144,34),T("SW.Refresh"))) component.Refresh(false);
            TooltipHandler.TipRegion(new Rect(0,38,width-160,32),T("SW.ScopeTip"));
            int watched=ReserveMapComponent.Definitions.Count(d=>component.State(d).Target>0);
            int low=ReserveMapComponent.Definitions.Count(d=>StockPolicy.Status(component.Count(d),component.State(d).Target)==ReserveStatus.Low);
            float cardWidth=(width-24)/3;
            Card(new Rect(0,82,cardWidth,72),T("SW.TargetsActive"),watched.ToString(CultureInfo.CurrentCulture),Teal);
            Card(new Rect(cardWidth+12,82,cardWidth,72),T("SW.BelowTarget"),low.ToString(CultureInfo.CurrentCulture),low>0 ? Gold : Teal);
            float age=Math.Max(0,Find.TickManager.TicksGame-component.LastScanTick)/2500f;
            Card(new Rect((cardWidth+12)*2,82,cardWidth,72),T("SW.LastScan"),"SW.HoursAgo".Translate(age.ToString("0.0",CultureInfo.CurrentCulture)),Muted);

            Label(new Rect(0,174,58,28),T("SW.Search"),Muted);
            search=Widgets.TextField(new Rect(60,174,235,28),search);
            Widgets.CheckboxLabeled(new Rect(315,174,180,28),T("SW.ShortagesOnly"),ref shortagesOnly);
            bool forbidden=component.Data.IncludeForbidden;
            Widgets.CheckboxLabeled(new Rect(511,174,218,28),T("SW.IncludeForbidden"),ref forbidden);
            if(forbidden!=component.Data.IncludeForbidden) { component.Data.IncludeForbidden=forbidden; component.Refresh(false); }
            Widgets.CheckboxLabeled(new Rect(753,174,width-753,28),T("SW.MapAlerts"),ref component.Data.AlertsEnabled);
            TooltipHandler.TipRegion(new Rect(511,174,218,28),T("SW.ForbiddenTip"));
            TooltipHandler.TipRegion(new Rect(753,174,width-753,28),T("SW.MapAlertsTip"));

            float headerY=218; Text.Font=GameFont.Tiny;
            foreach(var header in new[]{new {X=36f,W=172f,K="SW.Resource"},new {X=215f,W=78f,K="SW.Stock"},new {X=310f,W=95f,K="SW.Target"},new {X=424f,W=78f,K="SW.Shortfall"},new {X=515f,W=118f,K="SW.Status"},new {X=649f,W=150f,K="SW.History"},new {X=815f,W=68f,K="SW.Alert"}})
                Label(new Rect(header.X,headerY,header.W,26),T(header.K),Muted);
            Text.Font=GameFont.Small;
            var rows=ReserveMapComponent.Definitions.Where(d=>(search.Length==0 || d.DisplayLabel.IndexOf(search,StringComparison.CurrentCultureIgnoreCase)>=0) && (!shortagesOnly || StockPolicy.Status(component.Count(d),component.State(d).Target)==ReserveStatus.Low)).OrderBy(d=>StockPolicy.Status(component.Count(d),component.State(d).Target)==ReserveStatus.Low ? 0 : 1).ThenBy(d=>d.order).ToList();
            Rect viewport=new Rect(0,250,width,Math.Max(40,inRect.height-287));
            Rect content=new Rect(0,0,width-18,Math.Max(viewport.height,rows.Count*57));
            Widgets.BeginScrollView(viewport,ref scroll,content);
            for(int index=0;index<rows.Count;index++) DrawRow(new Rect(0,index*57,content.width,53),rows[index],component);
            if(rows.Count==0) Label(new Rect(12,12,content.width-24,50),T("SW.NoRows"),Muted);
            Widgets.EndScrollView();
            Text.Font=GameFont.Tiny;
            Label(new Rect(0,inRect.height-29,width,25),T("SW.Footer"),Muted);
            Text.Font=GameFont.Small;
        }
        private void DrawRow(Rect rect,ReserveDef def,ReserveMapComponent component) {
            var state=component.State(def); int count=component.Count(def);
            var status=StockPolicy.Status(count,state.Target);
            Color accent=status==ReserveStatus.Low ? Gold : status==ReserveStatus.Ready ? Teal : Muted;
            Widgets.DrawBoxSolid(rect,new Color(.105f,.13f,.15f)); Widgets.DrawHighlightIfMouseover(rect);
            if(def.iconDef!=null) Widgets.ThingIcon(new Rect(4,rect.y+9,30,30),def.iconDef);
            Label(new Rect(40,rect.y+3,165,29),def.DisplayLabel,Color.white);
            Widgets.DrawBoxSolid(new Rect(40,rect.y+36,160,3),new Color(.22f,.27f,.29f));
            Widgets.DrawBoxSolid(new Rect(40,rect.y+36,160*StockPolicy.Coverage(count,state.Target),3),accent);
            Label(new Rect(215,rect.y+6,78,33),count.ToString("N0",CultureInfo.CurrentCulture),Color.white,TextAnchor.MiddleRight);
            int target=state.Target; string buffer;
            if(!buffers.TryGetValue(def.defName,out buffer)) buffer=target.ToString(CultureInfo.InvariantCulture);
            Widgets.TextFieldNumeric(new Rect(310,rect.y+10,88,30),ref target,ref buffer,0,100000);
            buffers[def.defName]=buffer; state.Target=StockPolicy.ClampTarget(target);
            TooltipHandler.TipRegion(new Rect(310,rect.y+10,88,30),T("SW.TargetTip"));
            Label(new Rect(424,rect.y+6,78,33),state.Target<=0 ? "—" : StockPolicy.Deficit(count,state.Target).ToString("N0",CultureInfo.CurrentCulture),accent,TextAnchor.MiddleRight);
            Label(new Rect(522,rect.y+6,112,33),T(status==ReserveStatus.Low ? "SW.Low" : status==ReserveStatus.Ready ? "SW.Ready" : "SW.Off"),accent);
            DrawHistory(new Rect(649,rect.y+8,145,32),state,accent);
            Widgets.CheckboxLabeled(new Rect(826,rect.y+11,34,26),"",ref state.Alert);
            TooltipHandler.TipRegion(new Rect(815,rect.y+7,60,36),T("SW.RowAlertTip"));
            Thing example=component.Example(def); bool enabled=GUI.enabled; GUI.enabled=example!=null;
            if(Widgets.ButtonText(new Rect(rect.width-102,rect.y+10,97,30),T("SW.Inspect"))) CameraJumper.TryJumpAndSelect(new GlobalTargetInfo(example));
            GUI.enabled=enabled;
        }
        private static void DrawHistory(Rect rect,ReserveState state,Color color) {
            Widgets.DrawBoxSolid(rect,new Color(.055f,.075f,.09f));
            if(state.Counts.Count<2) { Label(rect,T("SW.Collecting"),Muted,TextAnchor.MiddleCenter); }
            else {
                int minTick=state.Ticks[0]; double span=Math.Max(1,(long)state.Ticks[state.Ticks.Count-1]-minTick);
                float max=Math.Max(1,Math.Max(state.Target,state.Counts.Max()));
                float targetY=rect.yMax-3-(rect.height-6)*state.Target/max;
                if(state.Target>0) Widgets.DrawLine(new Vector2(rect.x+3,targetY),new Vector2(rect.xMax-3,targetY),new Color(.36f,.39f,.4f),1);
                for(int i=1;i<state.Counts.Count;i++) {
                    Vector2 a=new Vector2(rect.x+3+(float)(((long)state.Ticks[i-1]-minTick)/span)*(rect.width-6),rect.yMax-3-state.Counts[i-1]/max*(rect.height-6));
                    Vector2 b=new Vector2(rect.x+3+(float)(((long)state.Ticks[i]-minTick)/span)*(rect.width-6),rect.yMax-3-state.Counts[i]/max*(rect.height-6));
                    Widgets.DrawLine(a,b,color,1.7f);
                }
            }
            double? rate=StockPolicy.NetPerDay(state.Ticks,state.Counts);
            string formatted=rate.HasValue ? rate.Value.ToString("+0.0;-0.0;0.0",CultureInfo.CurrentCulture) : "—";
            TooltipHandler.TipRegion(rect,"SW.HistoryTip".Translate(state.Counts.Count,formatted));
        }
    }
}
