using System;
using System.Collections.Generic;

namespace SupplyWatch.Core {
    public enum ReserveStatus { Disabled, Low, Ready }
    public static class StockPolicy {
        public static int ClampTarget(int value) { return Math.Max(0,Math.Min(100000,value)); }
        public static int Deficit(int count,int target) { return Math.Max(0,ClampTarget(target)-Math.Max(0,count)); }
        public static ReserveStatus Status(int count,int target) {
            return target<=0 ? ReserveStatus.Disabled : Deficit(count,target)>0 ? ReserveStatus.Low : ReserveStatus.Ready;
        }
        public static float Coverage(int count,int target) { return target<=0 ? 0 : Math.Min(1f,Math.Max(0,count)/(float)ClampTarget(target)); }
        // Endpoint net change, not gross consumption or a depletion forecast.
        public static double? NetPerDay(IList<int> ticks,IList<int> counts) {
            if(ticks==null || counts==null || ticks.Count!=counts.Count || ticks.Count<2) return null;
            long elapsed=(long)ticks[ticks.Count-1]-ticks[0];
            if(elapsed<=0) return null;
            return ((long)counts[counts.Count-1]-counts[0])*60000d/elapsed;
        }
        public static void AddSample(List<int> ticks,List<int> counts,int tick,int count,int capacity=48) {
            if(ticks==null || counts==null || ticks.Count!=counts.Count || capacity<1) throw new ArgumentException("Invalid history buffers");
            count=Math.Max(0,count);
            if(ticks.Count>0 && tick<ticks[ticks.Count-1]) { ticks.Clear(); counts.Clear(); }
            if(ticks.Count>0 && tick==ticks[ticks.Count-1]) counts[counts.Count-1]=count;
            else { ticks.Add(tick); counts.Add(count); }
            while(ticks.Count>capacity) { ticks.RemoveAt(0); counts.RemoveAt(0); }
        }
    }
}
