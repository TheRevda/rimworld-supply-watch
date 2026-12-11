using System;
using System.Collections.Generic;
using SupplyWatch.Core;
class Program {
    static int assertions;
    static void Check(bool value,string name) { if(!value) throw new Exception(name); assertions++; }
    static int Main() {
        try {
            Check(StockPolicy.Status(9,10)==ReserveStatus.Low,"below target");
            Check(StockPolicy.Status(10,10)==ReserveStatus.Ready,"exact target is ready");
            Check(StockPolicy.Status(20,10)==ReserveStatus.Ready,"over target is ready");
            Check(StockPolicy.Status(0,0)==ReserveStatus.Disabled,"zero target disables tracking");
            Check(StockPolicy.Deficit(-10,20)==20,"negative stock is clamped");
            Check(StockPolicy.ClampTarget(int.MaxValue)==100000,"bounded target");
            Check(StockPolicy.Coverage(30,10)==1,"coverage cap");
            Check(StockPolicy.Coverage(1,0)==0,"no divide by zero");
            var ticks=new List<int>(); var counts=new List<int>();
            Check(!StockPolicy.NetPerDay(ticks,counts).HasValue,"empty history has no rate");
            StockPolicy.AddSample(ticks,counts,0,100);
            Check(!StockPolicy.NetPerDay(ticks,counts).HasValue,"single sample has no rate");
            StockPolicy.AddSample(ticks,counts,0,90);
            Check(ticks.Count==1 && counts[0]==90,"same tick replaces rather than duplicates");
            StockPolicy.AddSample(ticks,counts,60000,30);
            Check(StockPolicy.NetPerDay(ticks,counts)==-60,"net loss per game day");
            StockPolicy.AddSample(ticks,counts,120000,150);
            Check(StockPolicy.NetPerDay(ticks,counts)==30,"net deliveries affect endpoint rate");
            StockPolicy.AddSample(ticks,counts,10,7);
            Check(ticks.Count==1 && counts[0]==7,"clock regression clears stale history");
            for(int i=1;i<=60;i++) StockPolicy.AddSample(ticks,counts,10+i*2500,i);
            Check(ticks.Count==48 && counts[0]==13 && counts[47]==60,"bounded chronological history");
            Check(!StockPolicy.NetPerDay(new List<int>{1},new List<int>{1,2}).HasValue,"mismatched history rejected");
            Check(StockPolicy.NetPerDay(new List<int>{int.MinValue,int.MaxValue},new List<int>{0,int.MaxValue})>0,"rate arithmetic does not overflow");
            Console.WriteLine($"PASS: {assertions} reserve and history assertions"); return 0;
        } catch(Exception error) { Console.Error.WriteLine(error); return 1; }
    }
}
