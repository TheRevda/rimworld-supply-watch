using System.Collections.Generic;
using Verse;
namespace SupplyWatch {
    public class ReserveDef : Def {
        public string labelKey;
        public int order;
        public int defaultTarget=100;
        public ThingDef iconDef;
        public List<ThingDef> itemDefs=new List<ThingDef>();
        public string DisplayLabel { get { return string.IsNullOrEmpty(labelKey) ? LabelCap.ToString() : labelKey.Translate().ToString(); } }
        public override IEnumerable<string> ConfigErrors() {
            foreach(string error in base.ConfigErrors()) yield return error;
            if(defaultTarget<0 || defaultTarget>100000) yield return "defaultTarget must be between 0 and 100000";
            if(itemDefs==null || itemDefs.Count==0) yield return "At least one itemDef is required";
            if(iconDef==null) yield return "iconDef is required";
        }
    }
}
